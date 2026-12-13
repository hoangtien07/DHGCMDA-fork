"""Invert the Table 4 AUPR and F1 targets under common class reweighting."""
import numpy as np
from scipy.optimize import brentq

from check_table4_pooled_folds import POOLS, load_fold
from check_table4_unique_negatives import metrics
from check_v20_triplet_type_thresholds import cut_counts
from research_score import HERE, digest, mean, read_json, write_json


def curve(pos, neg, tp_call, fp_call):
    y = np.arange(len(pos) + len(neg)) < len(pos)
    tp, called = cut_counts(y, np.r_[pos, neg])
    tpr = tp / len(pos)
    fpr = (called - tp) / len(neg)
    # The trapezoidal PR area is a weighted sum of endpoint precisions.
    # The zero-call endpoint is assigned precision one, as in sklearn.
    dr = np.diff(tpr) / 2
    weights = np.r_[dr, 0.] + np.r_[0., dr]
    use = weights > 0
    auc = float(np.trapz(tpr, fpr))

    def measure(pi):
        ratio = (1 - pi) / pi
        denom = tpr[use] + ratio * fpr[use]
        precision = np.divide(tpr[use], denom, where=denom > 0, out=np.ones_like(denom))
        f1 = 2 * tp_call / (len(pos) + tp_call + ratio * len(pos) / len(neg) * fp_call)
        return dict(auc=auc, aupr=float(weights[use] @ precision), f1=float(f1))

    return measure


def solve(curves, target):
    def at(pi):
        return mean([c(pi) for c in curves])

    def invert(metric, level):
        # Both requested endpoints are strictly bracketed in each archived run.
        return brentq(lambda pi: at(pi)[metric] - level, 1e-9, 1 - 1e-9, xtol=1e-13)

    matched, intervals = {}, {}
    for metric in ("aupr", "f1"):
        pi = invert(metric, target[metric])
        scores = at(pi)
        np.testing.assert_allclose(scores[metric], target[metric], rtol=0, atol=1e-11)
        matched[metric] = dict(positive_fraction=pi, scores=scores)
        intervals[metric] = [invert(metric, target[metric] + margin) for margin in (-.00005, .00005)]
    overlap = max(i[0] for i in intervals.values()) <= min(i[1] for i in intervals.values())
    # Both residuals increase with pi. Between their two zeros the best
    # attainable worst absolute error occurs where the residuals cancel.
    def residual_sum(pi):
        scores = at(pi)
        return sum(scores[k] - target[k] for k in matched)

    pi = brentq(residual_sum, 1e-9, 1 - 1e-9, xtol=1e-13)
    best = at(pi)
    error = max(abs(best[k] - target[k]) for k in matched)
    return dict(target=target, balanced=at(.5), matched=matched, four_decimal_intervals=intervals,
                aupr_f1_intersect=overlap, auc_error=best["auc"] - target["auc"],
                minimax_positive_fraction=pi, minimax_scores=best, minimax_aupr_f1_error=error,
                minimax_three_metric_error=max(error, abs(best["auc"] - target["auc"])))


def audit(version, reference, targets):
    folds = []
    for i, src in enumerate(reference["sources"]):
        f, known_ids = load_fold(version, i)
        assert (src["scores"], src["split"], src["threshold"]) == (f["source"], f["split"], f["threshold"])
        folds.append(f)
    np.testing.assert_array_equal(np.sort(np.concatenate([f["ids"] for f in folds])), known_ids)
    all_pos = np.concatenate([f["pos"] for f in folds])
    total_tp = sum(int((f["pos"] >= f["threshold"]).sum()) for f in folds)
    results = {}
    for pool in POOLS:
        groups = dict(fold_mean=[], pooled_mean=[])
        for draw in range(10):
            negatives, calls = [], []
            for f in folds:
                neg = f["draws"][pool]["scores"][draw]
                tp = int((f["pos"] >= f["threshold"]).sum())
                called = neg >= f["threshold"]
                groups["fold_mean"].append(curve(f["pos"], neg, tp, int(called.sum())))
                negatives.append(neg)
                calls.append(called)
            neg, called = np.concatenate(negatives), np.concatenate(calls)
            measure = curve(all_pos, neg, total_tp, int(called.sum()))
            groups["pooled_mean"].append(measure)
            # An independent weighted scorer checks the curve away from 1:1.
            check = metrics(all_pos, total_tp, neg, called, len(all_pos) / 4)
            values = measure(.8)
            np.testing.assert_allclose([values[k] for k in ("auc", "aupr", "f1")],
                                       [check[k] for k in ("auc", "aupr", "f1_validation")], rtol=0, atol=1e-12)
        results[pool] = {}
        for mode, curves in groups.items():
            balanced = mean([c(.5) for c in curves])
            archived = reference["pools"][pool][mode]
            np.testing.assert_allclose([balanced[k] for k in ("auc", "aupr", "f1")],
                                       [archived[k] for k in ("auc", "aupr", "f1_validation")], rtol=0, atol=1e-12)
            results[pool][mode] = {label: solve(curves, t) for label, t in targets.items()}
    return results


if __name__ == "__main__":
    path = HERE / "evidence/table4-pooled-folds.json"
    baseline = read_json(path)
    targets = dict(v20=dict(table=dict(auc=.9669, aupr=.9738, f1=.9278),
                            swapped=dict(auc=.9738, aupr=.9669, f1=.9278)),
                   v32=dict(table=dict(auc=.9181, aupr=.9271, f1=.8674)))
    results = {v: audit(v, baseline[v], t) for v, t in targets.items()}
    write_json(HERE / "evidence/table4-class-ratio.json", dict(source_sha256=digest(path), versions=results))
