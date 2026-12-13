"""Separate within-class label allocation from changes in total class loss weights."""
import argparse

import numpy as np

import check_v32_native_triplet as port
from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import FULL_COUNTS, SCALAR_FULL_COUNTS, aupr_quarters
from check_v32_knn_training import AugmentedKNN
from check_v32_refit_miss_supervision import CHANNELS, original_misses
from research_score import binary, mean, read_json, write_json
from summarize_v32_native_triplet import POOLS, rank_metrics


ARMS = {"scalar": SCALAR_FULL_COUNTS, "preserved": "native-knn-preserve-scalar-mass", "full": FULL_COUNTS}
FOUR_ARMS = {**ARMS, "scalar_at_full_mass": "native-knn-preserve-full-mass"}


def compare_fold(index, cohort, previous, arms=ARMS):
    _, labels, split, _, target, native, pairs, lookup, contract = port.inputs(index)
    test = split["test"]
    flat = np.ravel_multi_index(test.T, labels.shape)
    missed = np.isin(flat, cohort)
    train = split["train"]
    scalar_counts = np.bincount(target.numpy().astype(int).ravel(), minlength=6)[1:]
    mask = np.zeros(labels.shape, bool)
    mask[train[:, 0], train[:, 1], np.asarray(CHANNELS)[train[:, 2]] - 1] = True
    full_counts = mask.sum((0, 1))
    metadata, points, early = {}, {}, {}
    for arm, name in arms.items():
        meta, archive = load_run(f"{name}-fold{index}")
        metadata[arm] = meta
        np.testing.assert_array_equal(archive["pairs"], pairs)
        np.testing.assert_array_equal(meta["fit_counts"], scalar_counts)
        np.testing.assert_array_equal(meta["type_loss_counts"], full_counts)
        assert meta["split_sha256"] == contract["split_sha256"] and meta["stop_epoch"] == 30
        h = archive["epoch30"]
        points[arm] = h[:, :1] * h[:, CHANNELS]
        if "scalar_at_full_mass" in arms:
            h10 = archive["epoch10"]
            early[arm] = h10[:, :1] * h10[:, CHANNELS]
    a, b, c = [metadata[k] for k in ARMS]
    for field in ("seed", "fit_target_sha256", "fit_negative_ids", "config_sha256", "view_sha256",
                  "knn_input_sha256", "graph_epochs", "fit_weights"):
        assert all(meta[field] == a[field] for meta in metadata.values()), field
    assert b["fit_type_mask_sha256"] == c["fit_type_mask_sha256"] == port.array_hash(mask)
    assert "fit_type_mask_sha256" not in a and b["code_sha256"] == c["code_sha256"]
    assert all(v["knn_refresh"]["initial_graphs"] == a["knn_refresh"]["initial_graphs"] for v in metadata.values())
    np.testing.assert_array_equal(a["type_loss_weights"], c["type_loss_weights"])
    mass = np.asarray(a["type_loss_weights"]) * scalar_counts
    np.testing.assert_allclose(np.asarray(b["type_loss_weights"]) * full_counts, mass, rtol=1e-7, atol=0)
    if "scalar_at_full_mass" in metadata:
        fourth = metadata["scalar_at_full_mass"]
        assert "fit_type_mask_sha256" not in fourth and fourth["code_sha256"] == a["code_sha256"]
        np.testing.assert_allclose(np.asarray(fourth["type_loss_weights"]) * scalar_counts,
                                   np.asarray(c["type_loss_weights"]) * full_counts, rtol=1e-7, atol=0)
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
    rows, quarters = {}, {}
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
        if arm in ("scalar", "full"):
            ref = previous["folds"][index]["types"]
            col = 2 if arm == "scalar" else 1
            np.testing.assert_array_equal(counts, [r["scalar_cut"][col] + r["scalar_cut"][3] for r in ref])
            assert wins == [r["scalar_wins2" if arm == "scalar" else "all_labels_wins2"] for r in ref]
        pools, false_calls = {}, {}
        quarters[arm] = {}
        for pool, draws in zip(POOLS, (native, split["test_negs"]), strict=True):
            nm, nd, nk = draws.transpose(2, 0, 1)
            assert lookup[nm, nd].min() >= 0 and not labels[nm, nd, nk].any()
            negative = scores[lookup[nm, nd], nk]
            false_calls[pool] = np.bincount(nk[negative >= common_cut], minlength=5).tolist()
            metrics = mean([rank_metrics(positive, neg, own_cut) for neg in negative])
            if early:
                areas = np.array([aupr_quarters(positive, neg) for neg in negative])
                np.testing.assert_allclose(areas.mean(0).sum(), metrics["aupr"], rtol=0, atol=1e-12)
                quarters[arm][pool] = areas.mean(0).tolist()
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
    fold_result = dict(fold=index, training_seed=a["seed"], split=contract["split_sha256"],
                       normalized_weight_to_added_targets=shift[np.asarray(CHANNELS) - 1].tolist(), arms=rows)
    if early:
        fold_result["aupr_by_recall_quarter"] = quarters
        early_metrics = {}
        vm, vd, vk = val.T
        for arm, scores in early.items():
            validation = binary(np.arange(len(val)) < len(split["val"]), scores[lookup[vm, vd], vk], drop_intermediate=False)
            ref = metadata[arm]["metrics"]["epoch10"]
            assert validation == ref["validation"]
            positive = scores[lookup[m, d], k]
            early_metrics[arm] = {}
            for pool, draws in zip(POOLS, (native, split["test_negs"]), strict=True):
                nm, nd, nk = draws.transpose(2, 0, 1)
                metrics = mean([rank_metrics(positive, neg, validation["threshold"])
                                for neg in scores[lookup[nm, nd], nk]])
                for metric, value in ref[pool].items():
                    np.testing.assert_allclose(metrics[metric], value, rtol=0, atol=1e-12)
                early_metrics[arm][pool] = ref[pool]
        fold_result["epoch10"] = early_metrics
    return fold_result, flat, labels


def contrasts(scores):
    """Effects of adding labels at fixed class mass and of moving mass at fixed labels."""
    first = scores["preserved"] - scores["scalar"]
    second = scores["full"] - scores["scalar_at_full_mass"]
    scalar_shift = scores["scalar_at_full_mass"] - scores["scalar"]
    full_shift = scores["full"] - scores["preserved"]
    interaction = second - first
    np.testing.assert_allclose(interaction, full_shift - scalar_shift, atol=1e-12, rtol=0)
    return dict(labels_at_scalar_mass=first, labels_at_full_mass=second, mass_at_scalar_labels=scalar_shift,
                mass_at_full_labels=full_shift, interaction=interaction)


def summarize(factorial=False):
    cohort = original_misses()
    previous = read_json(port.OUT / "refit-misses-label-supervision.json")
    ids, folds = [], []
    for i in range(5):
        row, flat, labels = compare_fold(i, cohort, previous, FOUR_ARMS if factorial else ARMS)
        folds.append(row)
        ids.extend(flat)
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    summary = {}
    for arm in folds[0]["arms"]:
        rows = [f["arms"][arm] for f in folds]
        summary[arm] = {k: np.sum([r[k] for r in rows], axis=0).tolist()
                        for k in ("hits_common", "all_hits_common", "wins2")}
        summary[arm]["pools"] = {p: mean([r["pools"][p] for r in rows]) for p in POOLS}
        summary[arm]["negative_passes_common"] = {
            p: np.sum([r["negative_passes_common"][p] for r in rows], axis=0).tolist() for p in POOLS}
    result = dict(epoch=30, types=port.prep.SOURCE_TYPES, cohort_support=[r["support"] for r in previous["cohort"]],
                  comparisons=[r["available_comparisons"] for r in previous["cohort"]], folds=folds, summary=summary)
    if factorial:
        baseline = read_json(port.OUT / "preserved-class-mass-cv.json")
        assert all(summary[k] == baseline["summary"][k] for k in ARMS)
        for fold, old in zip(folds, baseline["folds"], strict=True):
            assert all(fold["arms"][k] == old["arms"][k] for k in ARMS)
            fold["contrasts"] = {p: {m: contrasts({k: v["pools"][p][m] for k, v in fold["arms"].items()})
                                      for m in summary["scalar"]["pools"][p]} for p in POOLS}
        result["contrasts"] = {p: {m: mean([f["contrasts"][p][m] for f in folds])
                                    for m in folds[0]["contrasts"][p]} for p in POOLS}
        result["epoch10"] = {k: {p: mean([f["epoch10"][k][p] for f in folds]) for p in POOLS} for k in FOUR_ARMS}
        result["epoch10_contrasts"] = {
            p: {m: contrasts({k: v[p][m] for k, v in result["epoch10"].items()})
                for m in result["epoch10"]["scalar"][p]} for p in POOLS}
        result["aupr_by_recall_quarter"] = {
            p: {k: np.mean([f["aupr_by_recall_quarter"][k][p] for f in folds], axis=0).tolist()
                for k in FOUR_ARMS} for p in POOLS}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5), help="Train this fold. Omit to summarize saved fits.")
    parser.add_argument("--factorial", action="store_true",
                        help="Train the scalar-label arm with full-label mass or score all four arms.")
    opts = parser.parse_args()
    index = opts.fold
    if index is None:
        result = summarize(opts.factorial)
        filename = "class-mass-factorial-cv.json" if opts.factorial else "preserved-class-mass-cv.json"
        write_json(port.OUT / filename, result)
        print(result["summary"])
    else:
        port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
                 direct_log=True, all_fit_types=not opts.factorial, full_weight_denominator=not opts.factorial,
                 recount_type_weights=True, preserve_scalar_mass=not opts.factorial, preserve_full_mass=opts.factorial)
