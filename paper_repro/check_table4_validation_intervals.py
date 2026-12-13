"""Enumerate all real cutoffs that maximize balanced validation F1, with scores >= cutoff."""
import hashlib
from fractions import Fraction

import numpy as np
from sklearn.metrics import auc, f1_score, precision_recall_curve, roc_auc_score

from check_table4_pooled_folds import load_fold
from research_score import HERE, digest, read_json, write_json


def hit_counts(scores, thresholds):
    return len(scores) - np.searchsorted(np.sort(scores), thresholds, side="left")


def audit(validation, positive, draws, locked, expected):
    validation = np.asarray(validation, dtype=np.float64)
    positive = np.asarray(positive, dtype=np.float64)
    draws = np.asarray(draws, dtype=np.float64)
    assert len(validation) % 2 == 0 and draws.shape == (10, len(positive))
    assert all(np.isfinite(x).all() for x in (validation, positive, draws))
    n = len(validation) // 2
    levels = np.unique(validation)
    tp = hit_counts(validation[:n], levels)
    denominator = n + tp + hit_counts(validation[n:], levels)
    best = np.argmax(tp / denominator)
    opt = np.flatnonzero(tp * denominator[best] == tp[best] * denominator)
    assert (levels[opt] == locked).any()
    # Each set of validation calls defines a (previous level, current level] interval.
    lower_edges = np.r_[-np.inf, levels[:-1]][opt]
    most_permissive = np.nextafter(lower_edges[0], np.inf)
    strictest = levels[opt[-1]]
    truth = np.repeat([True, False], n)
    for cut in (most_permissive, locked, strictest):
        np.testing.assert_allclose(f1_score(truth, validation >= cut), 2*tp[best]/denominator[best],
                                   rtol=0, atol=1e-14)
    # A single cutoff per fold for all ten draws. A test call can change only at a score.
    candidates = np.unique(np.r_[levels[opt], positive, draws.ravel(), most_permissive, locked])
    index = np.searchsorted(levels, candidates, side="left")
    candidates = candidates[np.isin(index, opt)]
    test_tp = hit_counts(positive, candidates)
    fps = np.stack([hit_counts(neg, candidates) for neg in draws])
    test_f1 = (2*test_tp / (len(positive) + test_tp + fps)).mean(axis=0)
    locked_index = np.flatnonzero(candidates == locked).item()
    np.testing.assert_allclose(test_f1[locked_index], expected, rtol=0, atol=1e-12)
    assert test_tp[0] == (positive > lower_edges[0]).sum()
    # Independent evaluation at the test-optimal representative.
    t = candidates[test_f1.argmax()]
    y = np.repeat([True, False], len(positive))
    np.testing.assert_allclose(test_f1.max(), np.mean([f1_score(y, np.r_[positive, neg] >= t) for neg in draws]),
                               atol=1e-12, rtol=0)
    bounds = [(None if np.isneginf(lo) else float(lo), float(hi)) for lo, hi in zip(lower_edges, levels[opt])]
    max_tp = int(test_tp[0])
    return dict(validation_pairs_per_class=n, best_validation_f1=float(2*tp[best]/denominator[best]),
                validation_optimal_intervals_open_closed=bounds, stored_threshold=float(locked),
                test_positive=len(positive), tp_stored=int(test_tp[locked_index]), tp_max=max_tp,
                f1_stored=float(test_f1[locked_index]), f1_best_on_draws=float(test_f1.max()),
                f1_zero_fp_bound=2*max_tp/(len(positive)+max_tp))


def negative_choices(ids, types, scores, threshold, positive_scores):
    # Use the first draw's type quotas. Deduplicate within the ten-draw pool.
    unique, first, inverse = np.unique(ids.ravel(), return_index=True, return_inverse=True)
    calls = scores.ravel()[first] >= threshold
    assert np.array_equal(calls[inverse], scores.ravel() >= threshold)
    groups, lower, upper = [], 0, 0
    for k, count in enumerate(np.bincount(types[0])):
        mask = types.ravel()[first] == k
        fp, tn = unique[mask & calls], unique[mask & ~calls]
        minimum, maximum = max(0, count-len(tn)), min(count, len(fp))
        assert minimum <= maximum
        groups.append((fp, tn, count, minimum, maximum))
        lower += minimum
        upper += maximum
    return groups, int(lower), int(upper), unique, scores.ravel()[first], threshold, positive_scores


def witness(folds, choices, target):
    tp = np.array([r["tp_stored"] for r in folds])
    n = np.array([r["test_positive"] for r in folds])
    lo, hi = np.array([c[1:3] for c in choices]).T
    f1 = lambda fp: 2*tp/(n+tp+fp)
    extremes = [float(f1(hi).mean()), float(f1(lo).mean())]
    result = dict(attainable_extrema=extremes)
    if not extremes[0] - .00005 <= target <= extremes[1] + .00005:
        return result
    a, b = 0., 1.
    for _ in range(50):
        mid = (a+b)/2
        if f1(lo + mid*(hi-lo)).mean() > target:
            a = mid
        else:
            b = mid
    fp = np.rint(lo + mid*(hi-lo)).astype(int)
    for penultimate in range(lo[-2], hi[-2]+1):
        fp[-2] = penultimate
        needed = 5*target - f1(fp)[:-1].sum()
        if needed <= 0:
            continue
        fp[-1] = int(np.clip(round(2*tp[-1]/needed - n[-1] - tp[-1]), lo[-1], hi[-1]))
        if abs(f1(fp).mean()-target) >= .00005:
            continue
        hashes, metrics = [], []
        for index, (groups, lower, _, ids, scores, threshold, positive) in enumerate(choices):
            extra = fp[index] - lower
            selected, counted = [], 0
            for positives, negatives, count, minimum, maximum in groups:
                add = min(extra, maximum-minimum)
                take = minimum+add
                selected.extend(positives[:take])
                selected.extend(negatives[:count-take])
                counted += take
                extra -= add
            assert extra == 0 and counted == fp[index] and len(set(selected)) == len(selected) == n[index]
            hashes.append(hashlib.sha256(np.sort(selected).astype("<i8").tobytes()).hexdigest())
            positions = np.searchsorted(ids, selected)
            np.testing.assert_array_equal(ids[positions], selected)
            points = np.r_[positive, scores[positions]]
            truth = np.repeat([True, False], n[index])
            precision, recall, _ = precision_recall_curve(truth, points)
            metrics.append([roc_auc_score(truth, points), auc(recall, precision), f1_score(truth, points >= threshold)])
        roc, pr, achieved = np.mean(metrics, axis=0)
        np.testing.assert_allclose(achieved, f1(fp).mean(), rtol=0, atol=1e-12)
        result.update(fp=fp.tolist(), f1=float(achieved), auc=float(roc), aupr=float(pr), selected_ids_sha256=hashes)
        break
    return result


def analyze(version):
    directory = HERE / "evidence" / f"table4-{version}"
    rows = {"r4": [], "release_triplet": []}
    choices = {model: [] for model in rows}
    for i in range(5):
        path = directory / f"r4-fold{i}-seed1234.npz"
        meta = read_json(path.with_suffix(".json"))
        assert digest(path) == meta["scores_sha256"]
        with np.load(path) as z:
            points = z["test_scores"][1:]
            n = len(z["test"])
            np.testing.assert_array_equal(points[:, :n], np.tile(points[0, :n], (10, 1)))
            expected = np.mean([x["f1_val_threshold"] for x in meta["test_draws"][1:]])
            row = audit(z["best_val_scores"], points[0, :n], points[:, n:], meta["val_threshold"], expected)
            negative = z["test_negs"]
            shape = (495, 383, 4) if version == "v20" else (411, 271, 5)
            ids = np.ravel_multi_index(np.moveaxis(negative, -1, 0), shape)
            choices["r4"].append(negative_choices(ids, negative[:, :, 2], points[:, n:],
                                                  meta["val_threshold"], points[0, :n]))
            rows["r4"].append(dict(fold=i, sha256=meta["scores_sha256"], **row))
        release, _ = load_fold(version, i, include_validation=True)
        expected = release["reference"]["r4_draws"]["f1_validation"]
        row = audit(release["validation_scores"], release["pos"], release["draws"]["r4_draws"]["scores"],
                    release["threshold"], expected)
        draw = release["draws"]["r4_draws"]
        choices["release_triplet"].append(negative_choices(draw["ids"], draw["types"], draw["scores"],
                                                          release["threshold"], release["pos"]))
        rows["release_triplet"].append(dict(fold=i, sha256=release["source"], **row))
    result = {}
    for model, folds in rows.items():
        exact = sum(Fraction(2*r["tp_max"], r["test_positive"]+r["tp_max"]) for r in folds)/len(folds)
        result[model] = dict(folds=folds, exact_zero_fp_bound=str(exact),
                             stored_cutoff_witness=witness(folds, choices[model], .9278 if version=="v20" else .8674),
                             mean={k: float(np.mean([r[k] for r in folds]))
                                   for k in ("f1_stored", "f1_best_on_draws", "f1_zero_fp_bound")})
    return result


if __name__ == "__main__":
    write_json(HERE / "evidence/table4-validation-intervals.json", {v: analyze(v) for v in ("v20", "v32")})
