"""Hold the outer refit's ordered negative training pairs fixed while adding its positives."""
import argparse
from unittest.mock import patch

import numpy as np

import check_v32_native_triplet as port
from check_v32_knn_training import AugmentedKNN
from check_v32_negative_population import paths
from check_v32_triplet_outer_refit import stem as outer_stem
from research_score import digest, mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS, rank_metrics


def stem(index, arm):
    return port.OUT / f"native-triplet-matched-negatives-fold{index}-{arm}"


def run(index, arm):
    args, labels, fold, _, _, _, pairs, _, _ = port.inputs(index, 42)
    inner_path, _ = paths(index)
    inner = read_json(inner_path.with_suffix(".json"))
    outer = read_json(outer_stem(index).with_suffix(".json"))
    assert inner["scores_sha256"] == digest(inner_path) == outer["source_sha256"]
    assert outer["scores_sha256"] == digest(outer_stem(index).with_suffix(".npz"))
    full_fit = np.vstack((fold["train"], fold["val"]))
    allowed, negatives = port.sample_pairs({"train": full_fit}, labels.shape[:2], args, fit_only=True)
    assert port.array_hash(negatives) == outer["fit_negative_ids"]
    negatives = negatives[:inner["fit_negatives"]]
    assert not allowed[tuple(full_fit[:, :2].T)].any() and allowed[tuple(negatives.T)].all()

    def locked(splits, shape, config, fit_only):
        np.testing.assert_array_equal(splits["train"], fold["train"] if arm == "inner" else full_fit)
        assert set(splits) == {"train"} and fit_only and shape == labels.shape[:2] and config.seed == args.seed
        return allowed, negatives

    with patch.object(port, "sample_pairs", locked):
        used, heads, audit = port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                                      without_type_smoothing=True, direct_log=True, select_knn=True,
                                      recount_type_weights=True, split_seed=42, fit_only_negatives=True,
                                      readout_epoch=inner["best_epoch"], include_validation=arm == "outer")
    np.testing.assert_array_equal(used, pairs)
    assert np.isfinite(heads).all() and heads.shape == (len(pairs), 6)
    np.testing.assert_allclose(heads[:, 1:].sum(axis=1), 1, atol=2e-6, rtol=0)
    source = inner if arm == "inner" else outer
    for key in ("code_sha256", "seed", "split_sha256", "fit_target_sha256", "view_sha256", "type_loss_counts", "fit_pairs"):
        assert audit[key] == source[key], key
    assert audit["fit_triples_sha256"] == port.array_hash(fold["train"] if arm == "inner" else full_fit)
    assert audit["fit_negative_ids"] == port.array_hash(negatives) and audit["fit_negatives"] == inner["fit_negatives"]
    for key in ("epoch", "seed", "split_sha256"):
        assert audit[key] == outer[key], key
    path = stem(index, arm).with_suffix(".npz")
    np.savez_compressed(path, pairs=pairs, heads=heads)
    write_json(path.with_suffix(".json"), dict(**audit, scores_sha256=digest(path),
               inner_sha256=inner["scores_sha256"], outer_sha256=outer["scores_sha256"]))


def summarize():
    reference = read_json(port.OUT / "native-triplet-outer-refit-cv.json")
    folds, ids, counts = [], [], []
    for index, ref in enumerate(reference["folds"]):
        args, labels, split, _, _, native, pairs, lookup, contract = port.inputs(index, 42)
        samples, predictions = {}, {}
        for arm in ("inner", "outer"):
            path = stem(index, arm).with_suffix(".npz")
            meta = read_json(path.with_suffix(".json"))
            assert meta["scores_sha256"] == digest(path) and meta["split_sha256"] == contract["split_sha256"]
            assert meta["inner_sha256"] == digest(paths(index)[0])
            assert meta["outer_sha256"] == digest(outer_stem(index).with_suffix(".npz"))
            assert ref["fold"] == index and ref["epoch"] == meta["epoch"]
            samples[arm] = meta["fit_negative_ids"]
            with np.load(path) as saved:
                np.testing.assert_array_equal(saved["pairs"], pairs)
                predictions[arm] = saved["heads"]
        assert samples["inner"] == samples["outer"]
        full_fit = np.vstack((split["train"], split["val"]))
        allowed, extended = port.sample_pairs({"train": full_fit}, labels.shape[:2], args, fit_only=True)
        _, earlier = port.sample_pairs({"train": split["train"]}, labels.shape[:2], args, fit_only=True)
        shared = extended[:len(earlier)]
        assert port.array_hash(shared) == samples["inner"]
        retained = np.intersect1d(np.ravel_multi_index(earlier.T, labels.shape[:2]),
                                  np.ravel_multi_index(shared.T, labels.shape[:2])).size
        counts.append(dict(fold=index, shared_sample=len(shared), original_ids_retained=int(retained),
                           original_negative_pairs_later_positive=int((~allowed[tuple(earlier.T)]).sum()),
                           extra_negative_pairs=len(extended)-len(shared)))
        for name, path, key in (("base", paths(index)[0], "selected"),
                                ("full", outer_stem(index).with_suffix(".npz"), "heads")):
            with np.load(path) as saved:
                np.testing.assert_array_equal(saved["pairs"], pairs)
                predictions[name] = saved[key]
        channels = 1 + np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])

        def scores(heads, triples):
            m, d, k = np.moveaxis(triples, -1, 0)
            r = lookup[m, d]
            assert r.min() >= 0
            return heads[r, 0] * heads[r, channels[k]]

        test = split["test"]
        ids.extend(np.ravel_multi_index(split["test"].T, labels.shape))
        pools = {}
        for pool, draws in zip(POOLS, (native, split["test_negs"]), strict=True):
            assert draws.shape == (10, len(test), 3)
            mids = {}
            for arm, heads in predictions.items():
                pos = scores(heads, test)
                neg = scores(heads, draws)
                mids[arm] = mean([rank_metrics(pos, d, ref["threshold"]) for d in neg])
                if arm in ("inner", "outer"):
                    check = port.draw_metrics(pos, neg, ref["threshold"])
                    for metric in PAPER:
                        np.testing.assert_allclose(check[metric], mids[arm][metric], rtol=0, atol=1e-12)
            base = ref["inner"][pool]["all"]
            full = ref["outer"][pool]["all"]
            for k in PAPER:
                np.testing.assert_allclose([mids["base"][k], mids["full"][k]], [base[k], full[k]], rtol=0, atol=1e-12)
            pools[pool] = dict(matched_inner={k: mids["inner"][k] for k in PAPER},
                               matched_outer={k: mids["outer"][k] for k in PAPER},
                               change_negatives={k: mids["inner"][k] - base[k] for k in PAPER},
                               add_positives={k: mids["outer"][k] - mids["inner"][k] for k in PAPER},
                               add_negatives={k: full[k] - mids["outer"][k] for k in PAPER},
                               total={k: full[k] - base[k] for k in PAPER},
                               per_draw_f1_ceiling={arm: v["f1_test_ceiling"] for arm, v in mids.items()})
            for metric in PAPER:
                increments = [pools[pool][step][metric] for step in ("change_negatives", "add_positives", "add_negatives")]
                np.testing.assert_allclose(sum(increments), pools[pool]["total"][metric], rtol=0, atol=1e-12)
        folds.append(pools)
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    means = {p: {k: mean([row[p][k] for row in folds]) for k in folds[0][p]} for p in POOLS}
    write_json(port.OUT / "native-triplet-matched-negatives-cv.json",
               dict(positives=len(ids), means=means, folds=folds, training_negative_pairs=counts))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fold", choices=range(5), type=int)
    cli.add_argument("--arm", choices=("inner", "outer"))
    options = cli.parse_args()
    index = options.fold
    if (index is None) != (options.arm is None):
        cli.error("Supply both --fold and --arm for training, or neither to summarize")
    if index is None:
        summarize()
    else:
        run(index, options.arm)
