"""Standardize the positive type mix across triplet folds on frozen predictions."""
import numpy as np
from sklearn.metrics import auc, precision_recall_curve, roc_auc_score

from check_table4_single_coordinate_negatives import load_fold
from research_score import HERE, mean, write_json
from summarize_v32_native_triplet import rank_metrics


def weighted_metrics(positive, negative, cut, pos_weights):
    score = np.r_[positive, negative]
    truth = np.arange(len(score)) < len(positive)
    weights = np.r_[pos_weights, np.ones(len(negative))]
    prec, rec, _ = precision_recall_curve(truth, score, sample_weight=weights)
    tp = pos_weights[positive >= cut].sum()
    fp = (negative >= cut).sum()
    return dict(auc=float(roc_auc_score(truth, score, sample_weight=weights)), aupr=float(auc(rec, prec)),
                f1_validation=float(2 * tp / (pos_weights.sum() + tp + fp)))


def evaluate(version):
    folds, ids = [], []
    for index in range(5):
        labels, scores, test, pools, threshold, _, provenance = load_fold(version, index)
        ids.extend(np.ravel_multi_index(test.T, labels.shape))
        totals = labels.sum(axis=(0, 1))
        types = test[:, 2]
        counts = np.bincount(types, minlength=len(totals))
        assert counts.min() > 0
        desired = totals * (len(test) / totals.sum())
        weights = (desired / counts)[types]
        np.testing.assert_allclose(np.bincount(types, weights=weights), desired, rtol=0, atol=1e-9)
        assert abs(weights.sum() - len(test)) < 1e-9
        pos = scores[tuple(test.T)]
        results = {}
        for pool, draws in pools.items():
            original, standardized = [], []
            for ids_neg in draws:
                neg = scores[tuple(ids_neg.T)]
                ref = rank_metrics(pos, neg, threshold)
                base = weighted_metrics(pos, neg, threshold, np.ones(len(pos)))
                np.testing.assert_allclose(list(base.values()), [ref[k] for k in base], rtol=0, atol=1e-12)
                original.append(base)
                standardized.append(weighted_metrics(pos, neg, threshold, weights))
            results[pool] = dict(original=mean(original), standardized=mean(standardized))
        folds.append(dict(fold=index, positives=len(test), support=counts.tolist(), pools=results, **provenance))
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    counts = np.array([f["support"] for f in folds])
    np.testing.assert_array_equal(counts.sum(0), totals)
    summary = {p: {s: mean([f["pools"][p][s] for f in folds]) for s in ("original", "standardized")}
               for p in pools}
    return dict(positive_triplets=len(ids), type_totals=totals.tolist(), support_range=np.ptp(counts, axis=0).tolist(),
                summary=summary, folds=folds)


if __name__ == "__main__":
    for version in ("v20", "v32"):
        result = evaluate(version)
        write_json(HERE / f"evidence/table4-{version}/positive-fold-type-mix.json", result)
        print(version, result["support_range"], result["summary"], flush=True)
