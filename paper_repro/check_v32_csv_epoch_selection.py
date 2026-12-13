"""Select the CSV-order epoch on validation, using the same stopping rule as HMDD."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir
from unittest.mock import patch

import numpy as np
from filelock import FileLock

import check_v32_native_triplet as port
from check_v32_knn_training import AugmentedKNN
from check_v32_negative_population import paths
from check_v32_order_nonlocal import binary_f1
from check_v32_split42_order_refit import archive_path, data
from research_score import binary, digest, mean, read_json, write_json
from summarize_v32_native_triplet import POOLS, rank_metrics


def selected_path(index):
    return port.OUT / f"split42-local-csv-selected-fold{index}.npz"


def run(index):
    batch, ref, _ = data(index)
    fixed = archive_path(index)
    baseline = read_json(fixed.with_suffix(".json"))
    assert digest(fixed) == baseline["scores_sha256"] and baseline["epoch"] == ref["best_epoch"]
    with np.load(fixed) as archive:
        np.testing.assert_array_equal(archive["pairs"], batch[6])
        anchor = baseline["epoch"], archive["heads"]
    with patch.object(port, "inputs", return_value=batch):
        pairs, heads, audit = port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                                       without_type_smoothing=True, direct_log=True, select_knn=True,
                                       recount_type_weights=True, split_seed=42, fit_only_negatives=True,
                                       selection_anchor=anchor)
    for key in ("seed", "split_sha256", "view_sha256", "code_sha256", "fit_negative_ids", "type_loss_counts",
                "fit_triples_sha256", "fit_target_sha256"):
        assert audit[key] == baseline[key], key
    np.testing.assert_array_equal(batch[6], pairs)
    path = selected_path(index)
    np.savez_compressed(path, pairs=pairs, heads=heads)
    write_json(path.with_suffix(".json"), dict(**audit, fixed_csv_sha256=baseline["scores_sha256"],
               hmdd_sha256=ref["scores_sha256"], scores_sha256=digest(path)))


def verify_selection(meta):
    curve = {int(epoch): value for epoch, value in meta["validation_aupr"].items()}
    best = max(curve, key=curve.get)
    assert best == meta["best_epoch"] and list(curve) == list(range(10, meta["stop_epoch"] + 1, 10))
    best_so_far = 10
    for epoch in curve:
        if curve[epoch] > curve[best_so_far]:
            best_so_far = epoch
        if epoch != meta["stop_epoch"]:
            assert epoch - best_so_far < 100
    assert meta["stop_epoch"] == min(best + 100, 650)
    return curve


def score_fold(index, prior):
    (_, labels, split, _, target, native, pairs, lookup, _), hmdd, _ = data(index)
    fixed = archive_path(index)
    path = selected_path(index)
    meta = read_json(path.with_suffix(".json"))
    assert digest(path) == meta["scores_sha256"] and digest(fixed) == meta["fixed_csv_sha256"]
    assert meta["hmdd_sha256"] == hmdd["scores_sha256"]
    assert meta["verified_epoch"] == hmdd["best_epoch"] and meta["fit_target_sha256"] == port.array_hash(target)
    curve = verify_selection(meta)
    verify_selection(hmdd)
    with np.load(fixed) as a, np.load(path) as b:
        np.testing.assert_array_equal(a["pairs"], pairs)
        np.testing.assert_array_equal(b["pairs"], pairs)
        fixed_heads, selected = a["heads"], b["heads"]
    assert port.array_hash(fixed_heads) == meta["verified_heads_sha256"]
    if meta["verified_epoch"] == meta["best_epoch"]:
        np.testing.assert_array_equal(selected, fixed_heads)

    channels = 1 + np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])

    def points(h, triples):
        m, d, k = np.moveaxis(triples, -1, 0)
        ix = lookup[m, d]
        assert ix.min() >= 0
        return h[ix, 0] * h[ix, channels[k]]

    val = np.vstack((split["val"], split["val_neg"]))
    truth = np.arange(len(val)) < len(split["val"])
    fixed_val = binary(truth, points(fixed_heads, val), drop_intermediate=False)
    selected_val = binary(truth, points(selected, val), drop_intermediate=False)
    assert fixed_val["aupr"] == curve[meta["verified_epoch"]] and selected_val["aupr"] == max(curve.values())
    test = split["test"]
    ids = np.ravel_multi_index(test.T, labels.shape)
    pools = {}
    for pool, neg in zip(POOLS, (native, split["test_negs"]), strict=True):
        assert neg.shape == (10, len(test), 3)
        p, negatives = points(selected, test), points(selected, neg)
        rows = [rank_metrics(p, n, selected_val["threshold"]) for n in negatives]
        check = port.draw_metrics(p, negatives, selected_val["threshold"])
        metrics = mean(rows)
        np.testing.assert_allclose([metrics[k] for k in check], list(check.values()), rtol=0, atol=1e-12)
        old = prior["folds"][index]["pools"][pool]
        assert prior["folds"][index]["epoch"] == meta["verified_epoch"]
        fixed_pos = points(fixed_heads, test)
        fixed_metrics = mean([rank_metrics(fixed_pos, n, fixed_val["threshold"]) for n in points(fixed_heads, neg)])
        for name, prior_key in (("auc", "new_auc"), ("aupr", "new_aupr"), ("f1_validation", "new_f1_own_cut")):
            np.testing.assert_allclose(fixed_metrics[name], old[prior_key], rtol=0, atol=1e-12)
        for name, prior_key in (("auc", "old_auc"), ("aupr", "old_aupr"), ("f1_validation", "old_f1")):
            np.testing.assert_allclose(hmdd["metrics"]["selected"][pool][name], old[prior_key], rtol=0, atol=1e-12)
        pools[pool] = dict(hmdd_auc=old["old_auc"], hmdd_aupr=old["old_aupr"], hmdd_f1=old["old_f1"],
                           fixed_csv_auc=old["new_auc"], fixed_csv_aupr=old["new_aupr"],
                           fixed_csv_f1=old["new_f1_own_cut"], selected_csv_auc=metrics["auc"],
                           selected_csv_aupr=metrics["aupr"], selected_csv_f1=metrics["f1_validation"],
                           selected_csv_test_ceiling=metrics["f1_test_ceiling"],
                           selected_csv_at_fixed_csv_cut=float(np.mean([
                               binary_f1(p, n, fixed_val["threshold"]) for n in negatives])))
    row = dict(fold=index, positives=len(test), fixed_epoch=meta["verified_epoch"],
               selected_epoch=meta["best_epoch"], stopped=meta["stop_epoch"], split=meta["split_sha256"],
               selected_scores=meta["scores_sha256"], fixed_validation=fixed_val,
               selected_validation=selected_val, pools=pools)
    return row, ids, np.flatnonzero(labels)


def summarize():
    prior = read_json(port.OUT / "split42-local-csv-refit-cv.json")
    folds, ids = [], []
    for index in range(5):
        row, test, expected = score_fold(index, prior)
        folds.append(row)
        ids.extend(test)
    np.testing.assert_array_equal(np.sort(ids), expected)
    write_json(port.OUT / "split42-local-csv-selected-cv.json",
               dict(positives=len(ids), folds=folds, means={p: mean([f["pools"][p] for f in folds]) for p in POOLS}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fold", type=int, choices=range(5), help="Train this fold; omit to rescore all five")
    index = cli.parse_args().fold
    if index is None:
        summarize()
    else:
        path = selected_path(index)
        lock_id = sha256(str(path.resolve()).encode()).hexdigest()
        with FileLock(Path(gettempdir()) / f"dhgcmda-{lock_id}.lock"):
            if path.is_file() and path.with_suffix(".json").is_file():
                meta = read_json(path.with_suffix(".json"))
                if (meta["scores_sha256"] == digest(path) and
                        meta["fixed_csv_sha256"] == digest(archive_path(index)) and
                        meta["hmdd_sha256"] == digest(paths(index)[0])):
                    verify_selection(meta)
                    print(f"Verified existing fold {index}")
                else:
                    run(index)
            else:
                run(index)
