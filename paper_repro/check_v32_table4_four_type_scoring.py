"""Filter one evidence type at scoring time on the locked five-type triplet folds."""
import numpy as np

from check_v20_triplet_type_thresholds import cut_counts
from check_v32_native_triplet import OUT, inputs, prep
from check_v32_negative_population import paths
from research_score import digest, mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS


def curve(pos, neg, balanced):
    # Reweight the two observed classes to equal total weight without changing any ID.
    scores = np.r_[pos, neg]
    tp, called = cut_counts(np.arange(len(scores)) < len(pos), scores)
    fp = called - tp
    weight = len(pos) / len(neg) if balanced else 1.
    predicted = tp + weight * fp
    precision = np.divide(tp, predicted, out=np.ones(len(tp)), where=predicted > 0)
    recall = tp / len(pos)
    f1 = 2 * tp / (len(pos) + predicted)
    levels = np.r_[np.inf, np.unique(scores)[::-1]]
    assert len(levels) == len(f1)
    # Match the locked scorer's tie rule, including its denominator epsilon.
    best = np.argmax(2 * tp / (len(pos) + predicted + 1e-7))
    return levels[best], dict(auc=float(np.trapz(recall, fp / len(neg))),
                              aupr=float(np.trapz(precision, recall)), ceiling=float(f1.max()))


def evaluate(index):
    _, labels, fold, _, _, native, pairs, lookup, contract = inputs(index, split_seed=42)
    archive, _ = paths(index)
    meta = read_json(archive.with_suffix(".json"))
    assert digest(archive) == meta["scores_sha256"] and contract["split_sha256"] == meta["split_sha256"]
    with np.load(archive) as saved:
        np.testing.assert_array_equal(saved["pairs"], pairs)
        heads = saved["selected"]
    channels = np.array([1 + prep.RELEASE_TYPES.index(t) for t in prep.SOURCE_TYPES])
    stored = meta["metrics"]["selected"]
    results = {}
    for omit in (None, *range(len(channels))):
        retained = np.arange(len(channels)) != (-1 if omit is None else omit)
        name = "all" if omit is None else prep.SOURCE_TYPES[omit]
        results[name] = {}
        for scoring in (("raw",) if omit is None else ("raw", "renormalized")):
            types = heads[:, channels]
            if scoring == "renormalized":
                denom = types[:, retained].sum(axis=1, dtype=np.float64)
                assert np.all(denom > 0)
                types = types / denom[:, None]
                np.testing.assert_allclose(types[:, retained].sum(1), 1, atol=1e-12, rtol=0)
            joint = heads[:, :1] * types

            def points(ids):
                m, d, t = ids[retained[ids[:, 2]]].T
                rows = lookup[m, d]
                assert len(rows) and rows.min() >= 0
                return joint[rows, t]

            vp, vn, pos = map(points, (fold["val"], fold["val_neg"], fold["test"]))
            results[name][scoring] = {}
            for prevalence in ("filtered", "balanced"):
                balanced = prevalence == "balanced"
                threshold, _ = curve(vp, vn, balanced)
                if omit is None:
                    assert threshold == stored["validation"]["threshold"]
                pools = {}
                for pool, draws in zip(POOLS, (native, fold["test_negs"]), strict=True):
                    rows = []
                    for ids in draws:
                        neg = points(ids)
                        _, row = curve(pos, neg, balanced)
                        tp, fp = (pos >= threshold).sum(), (neg >= threshold).sum()
                        weight = len(pos) / len(neg) if balanced else 1.
                        row["f1_validation"] = float(2 * tp / (len(pos) + tp + weight * fp))
                        assert row["f1_validation"] <= row["ceiling"] + 1e-14
                        rows.append(dict(**row, negatives=len(neg)))
                    assert len(rows) == 10
                    pools[pool] = mean(rows)
                    pools[pool]["best_draw_ceiling"] = max(row["ceiling"] for row in rows)
                    if omit is None:
                        for metric in PAPER:
                            np.testing.assert_allclose(pools[pool][metric], stored[pool][metric], atol=1e-12, rtol=0)
                results[name][scoring][prevalence] = dict(validation_threshold=float(threshold),
                                                          test_positives=len(pos), pools=pools)
    return dict(fold=index, split_sha256=contract["split_sha256"], scores_sha256=meta["scores_sha256"],
                arms=results), np.ravel_multi_index(fold["test"].T, labels.shape), np.flatnonzero(labels)


def main():
    from sklearn.metrics import auc, f1_score, precision_recall_curve, roc_auc_score

    # Include ties shared between the classes and unequal retained supports.
    p, n = np.array([.2, .2, .7, .9]), np.array([.1, .2, .7, .8, .9, .9])
    values = np.r_[p, n]
    y = np.arange(len(values)) < len(p)
    for balanced in (False, True):
        w = np.where(y, 1., len(p) / len(n) if balanced else 1.)
        threshold, stats = curve(p, n, balanced)
        prec, rec, _ = precision_recall_curve(y, values, sample_weight=w)
        best = max(f1_score(y, values >= t, sample_weight=w) for t in np.unique(values))
        np.testing.assert_allclose([stats["auc"], stats["aupr"], stats["ceiling"],
                                    f1_score(y, values >= threshold, sample_weight=w)],
                                   [roc_auc_score(y, values, sample_weight=w), auc(rec, prec), best, best],
                                   rtol=0, atol=1e-12)
    folds, ids = [], []
    for i in range(5):
        fold, test, expected = evaluate(i)
        folds.append(fold)
        ids.append(test)
    np.testing.assert_array_equal(np.sort(np.concatenate(ids)), expected)
    summary = []
    for omitted, methods in folds[0]["arms"].items():
        for scoring, modes in methods.items():
            for prevalence in modes:
                runs = [f["arms"][omitted][scoring][prevalence] for f in folds]
                pools = {p: mean([r["pools"][p] for r in runs]) for p in POOLS}
                upper = float(np.mean([max(r["pools"][p]["best_draw_ceiling"] for p in POOLS) for r in runs]))
                summary.append(dict(omitted=omitted, scoring=scoring, prevalence=prevalence,
                                    positives=sum(r["test_positives"] for r in runs), pools=pools,
                                    best_pool_draw_threshold_f1=upper))
    write_json(OUT / "native-four-type-scoring.json", dict(target=PAPER, summary=summary, folds=folds))


if __name__ == "__main__":
    main()
