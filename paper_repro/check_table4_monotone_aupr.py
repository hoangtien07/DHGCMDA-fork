"""Maximal trapezoidal PR area from certified, attainable two-head ROC envelopes."""
from fractions import Fraction
from itertools import pairwise, product
from statistics import mean

import numpy as np
from sklearn.metrics import auc, precision_recall_curve

from check_table4_monotone_auc import optimum
from research_score import HERE, digest, read_json, write_json


def precision(point):
    fp, tp = point
    return Fraction(tp, fp + tp) if fp + tp else Fraction(1)


def pr_area(points):
    total = sum((b[1] - a[1]) * (precision(a) + precision(b))
                for a, b in pairwise(points))
    return total / (2 * points[-1][1])


def optimal_vertices(hull):
    # Keep the smallest FP at each TP. On a ROC segment FP = m TP + b,
    # b <= 0, so TP/(TP+FP) is convex between consecutive vertices.
    kept = []
    for i, point in enumerate(hull):
        if i and point[1] == hull[i - 1][1]:
            continue
        while len(kept) >= 2:
            a, b = (hull[j] for j in kept[-2:])
            if ((precision(b) - precision(a)) * (point[1] - b[1])
                    > (precision(point) - precision(b)) * (b[1] - a[1])):
                break
            kept.pop()
        kept.append(i)
    # Include trailing negatives to assign every observation a score.
    if kept[-1] != len(hull) - 1:
        kept.append(len(hull) - 1)
    return kept


def sklearn_area(points):
    neg, pos = np.diff(points, axis=0).T
    rank = -np.arange(len(pos))
    scores = np.r_[np.repeat(rank, pos), np.repeat(rank, neg)]
    p, r, _ = precision_recall_curve(np.arange(len(scores)) < pos.sum(), scores)
    return auc(r, p)


def check_small():
    ranks = np.array(list(product(range(5), repeat=5)))
    rng = np.random.default_rng(105)
    for _ in range(12):
        heads = rng.integers(0, 3, size=(5, 2))
        y = rng.permutation(5) < 2
        for strata in (np.zeros(5, int), rng.integers(0, 2, size=5)):
            i, j = np.where((heads[:, None] <= heads[None, :]).all(2)
                            & (strata[:, None] == strata[None, :]))
            feasible = ranks[(ranks[:, i] <= ranks[:, j]).all(1)]
            # Deduplicate the possible sequences of positive/negative block counts.
            patterns = set()
            for rank in feasible:
                patterns.add(tuple((int(np.sum((rank == v) & ~y)), int(np.sum((rank == v) & y)))
                                   for v in sorted(set(rank), reverse=True)))
            empirical = max(sklearn_area(np.vstack(([0, 0], np.cumsum(blocks, axis=0))))
                            for blocks in patterns)
            _, _, hull = optimum(heads, y, strata)
            bound = pr_area([hull[j] for j in optimal_vertices(hull)])
            np.testing.assert_allclose(float(bound), empirical, rtol=0, atol=1e-12)


def evaluate(version):
    source = HERE / f"evidence/table4-{version}/monotone-head-auc.json"
    ref = read_json(source)
    cases = ("shared", "by_type")
    pools = list(ref["folds"][0])
    assert len(ref["folds"]) == 5 and len(pools) == 2
    folds = []
    for fold in ref["folds"]:
        out = {}
        for pool in pools:
            assert len(fold[pool]) == 10
            out[pool] = []
            for draw in fold[pool]:
                result = {}
                for key in cases:
                    hull = [tuple(map(int, s.split(","))) for s in draw[key]["fp_tp"].split()]
                    kept = optimal_vertices(hull)
                    witness = [hull[j] for j in kept]
                    value = pr_area(witness)
                    assert value >= pr_area(hull)
                    np.testing.assert_allclose(float(value), sklearn_area(witness), rtol=0, atol=1e-12)
                    n, p = witness[-1]
                    area2 = sum((b[0] - a[0]) * (b[1] + a[1]) for a, b in pairwise(witness))
                    best_f1 = max(Fraction(2 * tp, p + fp + tp) for fp, tp in witness)
                    result[key] = dict(max_aupr=str(value), auc=str(Fraction(area2, 2 * n * p)),
                                       max_f1=str(best_f1), retained_roc_vertices=kept)
                assert Fraction(result["by_type"]["max_aupr"]) >= Fraction(result["shared"]["max_aupr"])
                out[pool].append(result)
        folds.append(out)
    summaries = {}
    associated = {}
    for key in cases:
        def values(fold, pool):
            return [Fraction(r[key]["max_aupr"]) for r in fold[pool]]

        summaries[key] = {pool: float(mean(mean(values(f, pool)) for f in folds)) for pool in pools}
        summaries[key]["best_draw_per_fold"] = float(mean(
            max(v for pool in pools for v in values(f, pool)) for f in folds))
        associated[key] = {pool: {metric: float(mean(Fraction(r[key][metric])
                                                 for f in folds for r in f[pool]))
                                  for metric in ("auc", "max_f1")} for pool in pools}
    return dict(version=version, source=source.name, source_sha256=digest(source),
                positives=ref["positives"], means=summaries, metrics_at_witness=associated, folds=folds)


if __name__ == "__main__":
    check_small()
    for dataset in ("v20", "v32"):
        result = evaluate(dataset)
        write_json(HERE / f"evidence/table4-{dataset}/monotone-head-aupr.json", result)
        print(dataset, result["means"])
