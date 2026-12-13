"""Refit the five-type triplet port on the four outer folds at the inner validation epoch."""
import argparse

import numpy as np

import check_v32_native_triplet as port
from check_v32_knn_training import AugmentedKNN
from check_v32_negative_population import paths
from research_score import digest, mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS, rank_metrics


def stem(index):
    return port.OUT / f"native-triplet-outer-refit-fold{index}"


def run(index, control):
    archive, _ = paths(index)
    original = read_json(archive.with_suffix(".json"))
    assert digest(archive) == original["scores_sha256"]
    epoch = original["best_epoch"]
    pairs, heads, audit = port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                                   without_type_smoothing=True, direct_log=True, select_knn=True,
                                   recount_type_weights=True, split_seed=42, fit_only_negatives=True,
                                   readout_epoch=epoch, include_validation=not control)
    assert np.isfinite(heads).all() and heads.shape == (len(pairs), 6)
    np.testing.assert_allclose(heads[:, 1:].sum(1), 1, rtol=0, atol=2e-6)
    for field in ("seed", "split_sha256"):
        assert audit[field] == original[field]
    with np.load(archive) as old:
        np.testing.assert_array_equal(pairs, old["pairs"])
        if control:
            np.testing.assert_array_equal(heads, old["selected"])
            for field in ("fit_negative_ids", "fit_target_sha256", "view_sha256", "code_sha256", "type_loss_counts"):
                assert audit[field] == original[field]
            return
    path = stem(index).with_suffix(".npz")
    np.savez_compressed(path, pairs=pairs, heads=heads)
    write_json(path.with_suffix(".json"), dict(**audit, source_sha256=digest(archive), scores_sha256=digest(path)))


def summarize():
    rows, test_ids = [], []
    for index in range(5):
        archive, _ = paths(index)
        ref = read_json(archive.with_suffix(".json"))
        args, labels, fold, _, _, native, pairs, lookup, contract = port.inputs(index, 42)
        path = stem(index).with_suffix(".npz")
        audit = read_json(path.with_suffix(".json"))
        assert digest(archive) == audit["source_sha256"] == ref["scores_sha256"]
        assert digest(path) == audit["scores_sha256"]
        assert audit["epoch"] == ref["best_epoch"] and audit["split_sha256"] == contract["split_sha256"]
        outer = np.vstack((fold["train"], fold["val"]))
        assert audit["fit_triples_sha256"] == port.array_hash(outer)
        assert audit["fit_pairs"] == len(np.unique(outer[:, :2], axis=0))
        assert audit["fit_triplets"] == len(outer)
        order = np.array([port.prep.RELEASE_TYPES.index(t) for t in port.prep.SOURCE_TYPES])
        np.testing.assert_array_equal(np.bincount(order[outer[:, 2]], minlength=len(order)), audit["type_loss_counts"])
        _, sampled = port.sample_pairs({"train": outer}, labels.shape[:2], args, fit_only=True)
        assert port.array_hash(sampled) == audit["fit_negative_ids"] and len(sampled) == audit["fit_negatives"]
        _, earlier = port.sample_pairs({"train": fold["train"]}, labels.shape[:2], args, fit_only=True)
        assert port.array_hash(earlier) == ref["fit_negative_ids"]
        common_negatives = np.intersect1d(np.ravel_multi_index(earlier.T, labels.shape[:2]),
                                          np.ravel_multi_index(sampled.T, labels.shape[:2]))
        test = fold["test"]
        outer_ids = np.ravel_multi_index(outer.T, labels.shape)
        ids = np.ravel_multi_index(test.T, labels.shape)
        np.testing.assert_array_equal(np.sort(np.r_[outer_ids, ids]), np.flatnonzero(labels))
        test_ids.extend(ids)
        threshold = ref["metrics"]["selected"]["validation"]["threshold"]
        channels = 1 + order
        val_pairs = np.zeros(labels.shape[:2], dtype=bool)
        val_pairs[tuple(fold["val"][:, :2].T)] = True
        row = dict(fold=index, epoch=audit["epoch"], threshold=threshold,
                   fit_negative_pairs=dict(inner=len(earlier), outer=len(sampled), shared=len(common_negatives)))
        for arm, source, key in (("inner", archive, "selected"), ("outer", path, "heads")):
            with np.load(source) as saved:
                np.testing.assert_array_equal(saved["pairs"], pairs)
                h = saved[key]
            def points(triples):
                m, d, k = np.moveaxis(triples, -1, 0)
                r = lookup[m, d]
                assert r.min() >= 0
                return h[r, 0] * h[r, channels[k]]
            pools = {}
            for pool, draws in zip(POOLS, (native, fold["test_negs"]), strict=True):
                group_rows = {g: [] for g in ("all", "val_pair", "other_pair")}
                for neg in draws:
                    for group, out in group_rows.items():
                        p, n = test, neg
                        if group != "all":
                            p = p[val_pairs[tuple(p[:, :2].T)] == (group == "val_pair")]
                            n = n[val_pairs[tuple(n[:, :2].T)] == (group == "val_pair")]
                        m = rank_metrics(points(p), points(n), threshold)
                        out.append(dict(**{k: m[k] for k in PAPER}, positives=len(p), negatives=len(n)))
                pools[pool] = {g: mean(v) for g, v in group_rows.items()}
                if arm == "inner":
                    for metric in PAPER:
                        np.testing.assert_allclose(pools[pool]["all"][metric], ref["metrics"]["selected"][pool][metric],
                                                   rtol=0, atol=1e-12)
            row[arm] = pools
        rows.append(row)
    np.testing.assert_array_equal(np.sort(test_ids), np.flatnonzero(labels))
    means = {arm: {pool: {g: mean([r[arm][pool][g] for r in rows]) for g in rows[0][arm][pool]}
                   for pool in POOLS} for arm in ("inner", "outer")}
    write_json(port.OUT / "native-triplet-outer-refit-cv.json", dict(folds=rows, positives=len(test_ids), means=means))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fold", type=int, choices=range(5))
    cli.add_argument("--control", action="store_true")
    args = cli.parse_args()
    if args.fold is None:
        summarize()
    else:
        run(args.fold, args.control)
