"""Test how type-specific thresholds and averaging affect Table 4 on archived v3.2 scores."""

import numpy as np

from check_r4_score_heads import max_test_f1
from check_v20_triplet_type_thresholds import counts, cut_counts, pooled_oracle
from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import SCALAR_FULL_COUNTS, checked_selection
from check_v32_native_triplet import OUT, inputs, prep
from research_score import binary, mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS


TYPES = prep.SOURCE_TYPES


def cutoffs(truth, scores, codes):
    groups, levels, independent = [], [], []
    for k in range(len(TYPES)):
        keep = codes == k
        tp, called = cut_counts(truth[keep], scores[keep])
        groups.append((tp, called))
        levels.append(np.r_[np.inf, np.unique(scores[keep])[::-1]])
        independent.append(np.argmax(2 * tp / (tp[-1] + called)))
    tp, calls, chosen = pooled_oracle(groups, truth.sum())
    pooled = np.array([level[i] for level, i in zip(levels, chosen, strict=True)])
    separate = np.array([level[i] for level, i in zip(levels, independent, strict=True)])
    assert counts(truth, scores >= pooled[codes]) == 2 * tp / (truth.sum() + calls)
    return pooled, separate


def evaluate_draw(truth, scores, codes, pair_state, shared, validation):
    oracle_pool, oracle_separate = cutoffs(truth, scores, codes)
    metrics = binary(truth, scores)
    row = dict(pooled_auc=metrics["auc"], pooled_aupr=metrics["aupr"],
               shared_validation=counts(truth, scores >= shared),
               shared_ceiling=max_test_f1(scores[truth], scores[~truth]),
               pooled_validation=counts(truth, scores >= validation[0][codes]),
               pooled_ceiling=counts(truth, scores >= oracle_pool[codes]))
    by_type, support = [], []
    for k in range(len(TYPES)):
        mask = codes == k
        y, s = truth[mask], scores[mask]
        metrics = binary(y, s)
        support.append(int(y.sum()))
        calls = s >= validation[0][k]
        item = dict(auc=metrics["auc"], aupr=metrics["aupr"],
                    validation=counts(y, s >= validation[1][k]), ceiling=counts(y, s >= oracle_separate[k]),
                    pooled_validation_fp=int((calls & ~y).sum()), pooled_validation_fn=int((~calls & y).sum()))
        states = ("unrecorded_pair", "held_out_pair", "fit_pair")
        for state, name in enumerate(states):
            take = pair_state[mask] == state
            item[name + "_negative_queries"] = int((take & ~y).sum())
            item[name + "_fp"] = int((take & ~y & calls).sum())
        assert sum(item[name + "_fp"] for name in states) == item["pooled_validation_fp"]
        assert sum(item[name + "_negative_queries"] for name in states) == (~y).sum()
        np.testing.assert_allclose(item["ceiling"], max_test_f1(s[y], s[~y]), rtol=0, atol=1e-14)
        by_type.append(item)
    fp = sum(item["pooled_validation_fp"] for item in by_type)
    fn = sum(item["pooled_validation_fn"] for item in by_type)
    tp = truth.sum() - fn
    assert row["pooled_validation"] == 2 * tp / (2 * tp + fp + fn)
    for metric in ("auc", "aupr", "validation", "ceiling"):
        values = [item[metric] for item in by_type]
        row["macro_" + metric] = float(np.mean(values))
        row["weighted_" + metric] = float(np.average(values, weights=support))
    assert row["shared_ceiling"] <= row["pooled_ceiling"] + 1e-14
    for mode in ("shared", "pooled", "macro", "weighted"):
        assert row[mode + "_validation"] <= row[mode + "_ceiling"] + 1e-14
    return row, by_type


def fold_results(index, split_seed, fit_only):
    _, labels, fold, _, _, native, pairs, lookup, contract = inputs(index, split_seed)
    stem = f"{SCALAR_FULL_COUNTS}-fold{index}"
    if split_seed is not None:
        stem += f"-split{split_seed}"
    stem += "-selected" + ("-fit-only-negatives" if fit_only else "")
    meta, archive = load_run(stem)
    epoch, _, _ = checked_selection(meta)
    assert meta["split_sha256"] == contract["split_sha256"]
    np.testing.assert_array_equal(archive["pairs"], pairs)
    heads = archive["selected"]
    channels = np.array([1 + prep.RELEASE_TYPES.index(k) for k in TYPES])
    # A held-out positive of another type can share a pair with a negative triplet.
    pair_state = labels.any(axis=2).astype(np.uint8)
    pair_state[tuple(fold["train"][:, :2].T)] = 2

    def sample(positives, negatives):
        ids = np.vstack((positives, negatives))
        rows = lookup[tuple(ids[:, :2].T)]
        truth = np.arange(len(ids)) < len(positives)
        assert np.all(rows >= 0) and np.array_equal(labels[tuple(ids.T)], truth)
        return truth, heads[rows, 0] * heads[rows, channels[ids[:, 2]]], ids[:, 2]

    y, s, k = sample(fold["val"], fold["val_neg"])
    shared = binary(y, s, drop_intermediate=False)["threshold"]
    ref = meta["metrics"]["selected"]
    assert shared == ref["validation"]["threshold"]
    validation = cutoffs(y, s, k)
    pools = {}
    for pool, draws in (("native_draws", native), ("r4_draws", fold["test_negs"])):
        assert draws.shape == (10, *fold["test"].shape)
        results = []
        for neg in draws:
            pairs_to_score = np.vstack((fold["test"][:, :2], neg[:, :2]))
            results.append(evaluate_draw(*sample(fold["test"], neg), pair_state[tuple(pairs_to_score.T)], shared, validation))
        rows = [r for r, _ in results]
        avg = mean(rows)
        np.testing.assert_allclose([avg[m] for m in ("pooled_auc", "pooled_aupr", "shared_validation")],
                                   [ref[pool][m] for m in PAPER], rtol=0, atol=1e-12)
        pools[pool] = dict(mean=avg, draws=rows,
                           types={name: mean([stats[k] for _, stats in results]) for k, name in enumerate(TYPES)})

    def serialize(cuts):
        return [float(t) if np.isfinite(t) else None for t in cuts]

    return dict(fold=index, epoch=epoch, split_sha256=meta["split_sha256"], scores_sha256=meta["scores_sha256"],
                test_type_support=np.bincount(fold["test"][:, 2], minlength=len(TYPES)).tolist(),
                shared_threshold=shared, pooled_thresholds=serialize(validation[0]), separate_thresholds=serialize(validation[1]),
                pools=pools)


def main():
    prior = read_json(OUT / "native-fit-only-negatives-split42.json")
    runs = {}
    for name, seed, fit_only in (("fit_only_42", 42, True), ("masked_42", 42, False), ("masked_1234", None, False)):
        folds = [fold_results(i, seed, fit_only) for i in range(5)]
        assert sum(sum(f["test_type_support"]) for f in folds) == prior["coverage"]["test_positive_triplets"]
        summary = {pool: mean([f["pools"][pool]["mean"] for f in folds]) for pool in POOLS}
        if seed == 42:
            arm = "fit_only" if fit_only else "masked"
            for pool, result in summary.items():
                expected = prior["summary"]["selected"][pool]["f1_single_threshold_ceiling"][arm]
                np.testing.assert_allclose(result["shared_ceiling"], expected, rtol=0, atol=1e-12)
        best_draw_per_fold = {metric: float(np.mean([
            max(row[metric] for pool in POOLS for row in f["pools"][pool]["draws"]) for f in folds
        ])) for metric in ("pooled_ceiling", "macro_ceiling", "weighted_ceiling")}
        runs[name] = dict(summary=summary, best_of_twenty_per_fold=best_draw_per_fold, folds=folds)
    write_json(OUT / "native-type-threshold-bounds.json", dict(paper=PAPER, types=TYPES, runs=runs))


if __name__ == "__main__":
    main()
