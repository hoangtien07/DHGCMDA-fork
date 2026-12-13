"""Separate within-class label allocation from changes in total class loss weights."""
import argparse

import numpy as np

import check_v32_native_triplet as port
from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import FULL_COUNTS, SCALAR_FULL_COUNTS
from check_v32_knn_training import AugmentedKNN
from check_v32_refit_miss_supervision import CHANNELS, original_misses
from research_score import binary, mean, read_json, write_json
from summarize_v32_native_triplet import POOLS, rank_metrics


ARMS = {"scalar": SCALAR_FULL_COUNTS, "preserved": "native-knn-preserve-scalar-mass", "full": FULL_COUNTS}


def compare_fold(index, cohort, previous):
    _, labels, split, _, target, native, pairs, lookup, contract = port.inputs(index)
    test = split["test"]
    flat = np.ravel_multi_index(test.T, labels.shape)
    missed = np.isin(flat, cohort)
    train = split["train"]
    scalar_counts = np.bincount(target.numpy().astype(int).ravel(), minlength=6)[1:]
    mask = np.zeros(labels.shape, bool)
    mask[train[:, 0], train[:, 1], np.asarray(CHANNELS)[train[:, 2]] - 1] = True
    full_counts = mask.sum((0, 1))
    metadata, points = {}, {}
    for arm, name in ARMS.items():
        meta, archive = load_run(f"{name}-fold{index}")
        metadata[arm] = meta
        np.testing.assert_array_equal(archive["pairs"], pairs)
        np.testing.assert_array_equal(meta["fit_counts"], scalar_counts)
        np.testing.assert_array_equal(meta["type_loss_counts"], full_counts)
        assert meta["split_sha256"] == contract["split_sha256"] and meta["stop_epoch"] == 30
        h = archive["epoch30"]
        points[arm] = h[:, :1] * h[:, CHANNELS]
    a, b, c = [metadata[k] for k in ARMS]
    for field in ("seed", "fit_target_sha256", "fit_negative_ids", "config_sha256", "view_sha256",
                  "knn_input_sha256", "graph_epochs", "fit_weights"):
        assert a[field] == b[field] == c[field], field
    assert b["fit_type_mask_sha256"] == c["fit_type_mask_sha256"] == port.array_hash(mask)
    assert "fit_type_mask_sha256" not in a and b["code_sha256"] == c["code_sha256"]
    assert all(v["knn_refresh"]["initial_graphs"] == a["knn_refresh"]["initial_graphs"] for v in metadata.values())
    np.testing.assert_array_equal(a["type_loss_weights"], c["type_loss_weights"])
    mass = np.asarray(a["type_loss_weights"]) * scalar_counts
    np.testing.assert_allclose(np.asarray(b["type_loss_weights"]) * full_counts, mass, rtol=1e-7, atol=0)
    # The amount moved to formerly omitted targets is also the total variation
    # distance between the two normalized distributions over (fit pair, label).
    retained = target.numpy().astype(int)
    m, d, k = np.nonzero(mask)
    scalar_weight = (retained[m, d] == k + 1) * np.asarray(a["type_loss_weights"])[k]
    matched_weight = np.asarray(b["type_loss_weights"])[k]
    old_prob, new_prob = scalar_weight / scalar_weight.sum(), matched_weight / matched_weight.sum()
    shift = np.bincount(k[scalar_weight == 0], weights=new_prob[scalar_weight == 0], minlength=5)
    np.testing.assert_allclose(shift, mass / mass.sum() * (1 - scalar_counts / full_counts), rtol=1e-7, atol=0)
    np.testing.assert_allclose(shift.sum(), np.abs(new_prob - old_prob).sum() / 2, rtol=1e-7, atol=1e-8)
    val = np.vstack((split["val"], split["val_neg"]))
    m, d, k = test.T
    assert np.all(lookup[m, d] >= 0)
    rows = {}
    for arm, scores in points.items():
        vm, vd, vk = val.T
        validation = binary(np.arange(len(val)) < len(split["val"]), scores[lookup[vm, vd], vk], drop_intermediate=False)
        assert validation == metadata[arm]["metrics"]["epoch30"]["validation"]
        own_cut = validation["threshold"]
        common_cut = a["metrics"]["epoch30"]["validation"]["threshold"]
        positive = scores[lookup[m, d], k]
        called = positive >= common_cut
        counts = np.bincount(k[missed & called], minlength=5)
        all_counts = np.bincount(k[called], minlength=5)
        wins = []
        for j in range(5):
            keep = missed & (k == j)
            block = scores[lookup[m[keep], d[keep]]]
            unknown = ~labels[m[keep], d[keep]]
            wins.append(int(((2 * (block[:, j, None] > block) + (block[:, j, None] == block)) * unknown).sum()))
        if arm != "preserved":
            ref = previous["folds"][index]["types"]
            col = 2 if arm == "scalar" else 1
            np.testing.assert_array_equal(counts, [r["scalar_cut"][col] + r["scalar_cut"][3] for r in ref])
            assert wins == [r["scalar_wins2" if arm == "scalar" else "all_labels_wins2"] for r in ref]
        pools, false_calls = {}, {}
        for pool, draws in zip(POOLS, (native, split["test_negs"]), strict=True):
            nm, nd, nk = draws.transpose(2, 0, 1)
            assert lookup[nm, nd].min() >= 0 and not labels[nm, nd, nk].any()
            negative = scores[lookup[nm, nd], nk]
            false_calls[pool] = np.bincount(nk[negative >= common_cut], minlength=5).tolist()
            metrics = mean([rank_metrics(positive, neg, own_cut) for neg in negative])
            for metric in ("auc", "aupr", "f1_validation"):
                np.testing.assert_allclose(metrics[metric], metadata[arm]["metrics"]["epoch30"][pool][metric],
                                           rtol=0, atol=1e-12)
            fp = (negative >= common_cut).sum(1)
            metrics["f1_common_cut"] = float(np.mean(2 * called.sum() / (len(test) + called.sum() + fp)))
            if arm == "scalar":
                np.testing.assert_allclose(metrics["f1_common_cut"], metrics["f1_validation"], rtol=0, atol=1e-12)
            pools[pool] = metrics
        rows[arm] = dict(source=metadata[arm]["scores_sha256"], weights=metadata[arm]["type_loss_weights"],
                         own_cut=own_cut, hits_common=counts.tolist(), all_hits_common=all_counts.tolist(),
                         wins2=wins, pools=pools, negative_passes_common=false_calls)
    return dict(fold=index, training_seed=a["seed"], split=contract["split_sha256"],
                normalized_weight_to_added_targets=shift[np.asarray(CHANNELS) - 1].tolist(), arms=rows), flat, labels


def summarize():
    cohort = original_misses()
    previous = read_json(port.OUT / "refit-misses-label-supervision.json")
    ids, folds = [], []
    for i in range(5):
        row, flat, labels = compare_fold(i, cohort, previous)
        folds.append(row)
        ids.extend(flat)
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    summary = {}
    for arm in ARMS:
        rows = [f["arms"][arm] for f in folds]
        summary[arm] = {k: np.sum([r[k] for r in rows], axis=0).tolist()
                        for k in ("hits_common", "all_hits_common", "wins2")}
        summary[arm]["pools"] = {p: mean([r["pools"][p] for r in rows]) for p in POOLS}
        summary[arm]["negative_passes_common"] = {
            p: np.sum([r["negative_passes_common"][p] for r in rows], axis=0).tolist() for p in POOLS}
    return dict(epoch=30, types=port.prep.SOURCE_TYPES, cohort_support=[r["support"] for r in previous["cohort"]],
                comparisons=[r["available_comparisons"] for r in previous["cohort"]], folds=folds, summary=summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5), help="Train this fold. Omit to summarize saved fits.")
    index = parser.parse_args().fold
    if index is None:
        result = summarize()
        write_json(port.OUT / "preserved-class-mass-cv.json", result)
        print(result["summary"])
    else:
        port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
                 direct_log=True, all_fit_types=True, full_weight_denominator=True,
                 recount_type_weights=True, preserve_scalar_mass=True)
