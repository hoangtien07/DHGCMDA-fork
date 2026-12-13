"""Certify maximal empirical ROC area for monotone functions of the two frozen heads."""
from fractions import Fraction
from itertools import product

import numpy as np
from sklearn.metrics import roc_auc_score

from check_table4_monotone_heads import events, min_error_cost
from check_table4_pooled_folds import POOLS, load_fold
from research_score import HERE, read_json, write_json


def best_upper_set(heads, weights):
    # For each increasing x, choose a nondecreasing prefix length of descending y.
    order = np.argsort(heads[:, 0], kind="stable")
    x = heads[order, 0]
    ends = np.r_[np.flatnonzero(np.diff(x)) + 1, len(x)]
    levels, cols = np.unique(-heads[order, 1], return_inverse=True)
    size = len(levels) + 1
    indices = np.arange(size, dtype=np.int32)
    parents = np.empty((len(ends), size), dtype=np.int32)
    values = np.zeros(size, dtype=np.int64)
    start = 0
    for row, end in enumerate(ends):
        best = np.maximum.accumulate(values)
        parents[row] = np.maximum.accumulate(np.where(values == best, indices, 0))
        values = best
        for i in range(start, end):
            values[cols[i] + 1:] += weights[order[i]]
        start = end
    prefix = int(np.argmax(values))
    selected = np.zeros(len(x), dtype=bool)
    for row in reversed(range(len(ends))):
        sl = slice(0 if row == 0 else ends[row - 1], ends[row])
        selected[order[sl]] = cols[sl] < prefix
        prefix = parents[row, prefix]
    assert weights[selected].sum() == values.max()
    return selected


def optimum(heads, truth, strata):
    def blocks(ids):
        y = truth[ids]
        p, n = int(y.sum()), int((~y).sum())
        if not p or not n:
            return [ids]
        weights = np.where(y, n, -p)
        take = np.zeros(len(ids), dtype=bool)
        for k in np.unique(strata[ids]):
            mask = strata[ids] == k
            take[mask] = best_upper_set(heads[ids[mask]], weights[mask])
        if weights[take].sum() == 0:
            return [ids]
        return blocks(ids[take]) + blocks(ids[~take])

    groups = [events(heads[strata == k], truth[strata == k]) for k in np.unique(strata)]
    p, n = int(truth.sum()), int((~truth).sum())
    tp = fp = area2 = 0
    max_f1 = Fraction(0)
    rank = np.empty(len(truth), dtype=int)
    hull = [[0, 0]]
    for j, ids in enumerate(blocks(np.arange(len(truth)))):
        rank[ids] = -j
        dy, dx = int(truth[ids].sum()), int((~truth[ids]).sum())
        # Every admissible threshold lies on or below this supporting line.
        if dx and dy:
            assert dx * tp - dy * fp == dx * p - min_error_cost(groups, dx, dy)
        elif dx == 0:
            assert fp == 0
        else:
            assert tp == p
        area2 += dx * (2 * tp + dy)
        tp += dy
        fp += dx
        hull.append([fp, tp])
        max_f1 = max(max_f1, Fraction(2 * tp, p + tp + fp))
    assert (tp, fp) == (p, n)
    for k in np.unique(strata):
        points, scores = heads[strata == k], rank[strata == k]
        order = np.lexsort((points[:, 1], points[:, 0]))
        points, scores = points[order], scores[order]
        identical = np.all(points[1:] == points[:-1], axis=1)
        assert np.all(np.diff(scores)[identical] == 0)
        for threshold in np.unique(scores):
            called = scores >= threshold
            lowest_y = np.minimum.accumulate(np.where(called, points[:, 1], np.inf))
            assert np.all(points[~called, 1] < lowest_y[~called])
    auc = Fraction(area2, 2 * p * n)
    np.testing.assert_allclose(float(auc), roc_auc_score(truth, rank), rtol=0, atol=1e-12)
    return auc, max_f1, hull


def check_small():
    # Enumerate every weak ranking, including ties, on five points.
    ranks = np.asarray(list(product(range(5), repeat=5)))
    rng = np.random.default_rng(83)
    for _ in range(12):
        heads = rng.integers(0, 3, size=(5, 2))
        truth = rng.permutation(5) < 2
        for strata in (np.zeros(5, int), rng.integers(0, 2, size=5)):
            dominates = (heads[:, None] <= heads[None, :]).all(2)
            i, j = np.where(dominates & (strata[:, None] == strata[None, :]))
            feasible = ranks[(ranks[:, i] <= ranks[:, j]).all(1)]
            diff = feasible[:, truth, None] - feasible[:, None, ~truth]
            wins2 = (2 * (diff > 0) + (diff == 0)).sum(axis=(1, 2))
            assert optimum(heads, truth, strata)[0] == Fraction(int(wins2.max()), 12)


def rounded_witness(draws, target):
    """Try tying the bottom-ranked blocks to attain a printed four-decimal AUC."""
    curves = []
    for row in draws:
        hull = [tuple(map(int, pair.split(","))) for pair in row["fp_tp"].split()]
        n, p = hull[-1]
        prefix_area2 = 0
        areas = []
        for i, (fp, tp) in enumerate(hull):
            if i:
                prev_fp, prev_tp = hull[i - 1]
                prefix_area2 += (fp - prev_fp) * (prev_tp + tp)
            areas.append(Fraction(prefix_area2 + (n - fp) * (tp + p), 2 * p * n))
        assert areas[-1] == Fraction(row["auc"]) and areas == sorted(areas)
        curves.append(areas)
    keep = [len(curve) - 1 for curve in curves]
    total = sum(curve[-1] for curve in curves)
    goal = target * len(curves)
    if total < goal - Fraction(len(curves), 20000):
        return dict(status="below_rounding_interval")
    # At each step remove as much area as possible while staying above target.
    while abs(total - goal) * 20000 >= len(curves):
        choices = ((curve[keep[i]] - curve[j], i, j)
                   for i, curve in enumerate(curves) for j in range(keep[i]))
        change, i, j = max((c for c in choices if 0 < c[0] <= total - goal),
                           default=(0, 0, 0))
        if not change:
            return dict(status="search_inconclusive")
        keep[i] = j
        total -= change
    actual = sum(curve[i] for curve, i in zip(curves, keep, strict=True)) / len(curves)
    assert actual == total / len(curves) and abs(actual - target) < Fraction(1, 20000)
    # Independently count positive/negative rank wins in the compressed blocks.
    win_areas = []
    for row, cut in zip(draws, keep, strict=True):
        hull = np.array([list(map(int, pair.split(","))) for pair in row["fp_tp"].split()])
        neg, pos = np.diff(np.vstack((hull[:cut + 1], hull[-1])), axis=0).T
        negatives_below = neg.sum() - neg.cumsum()
        wins2 = pos @ (2 * negatives_below + neg)
        win_areas.append(Fraction(int(wins2), 2 * int(pos.sum()) * int(neg.sum())))
    assert sum(win_areas) / len(draws) == actual
    return dict(status="attained", auc=str(actual), decimal=float(actual), retained_edges=keep)


def rounding_checks(result):
    targets = ["0.9669", "0.9738"] if result["version"] == "v20" else ["0.9181"]
    checks = {}
    for key in ("shared", "by_type"):
        groups = {p: [r[key] for f in result["folds"] for r in f[p]] for p in POOLS}
        groups["best_draw_per_fold"] = [
            max((r[key] for p in POOLS for r in fold[p]), key=lambda r: Fraction(r["auc"]))
            for fold in result["folds"]
        ]
        checks[key] = {pool: {t: rounded_witness(draws, Fraction(t)) for t in targets}
                       for pool, draws in groups.items()}
    result["rounding_checks"] = checks


def evaluate(version):
    ref = read_json(HERE / f"evidence/table4-{version}/monotone-head-f1.json")
    folds, ids = [], []
    for i in range(5):
        f, expected = load_fold(version, i, include_heads=True)
        assert ref["sources"][i] == dict(scores=f["source"], split=f["split"], threshold=f["threshold"])
        ids.extend(f["ids"])
        pools = {}
        for pool in POOLS:
            rows = []
            for j, neg in enumerate(f["draws"][pool]["heads"]):
                h = np.vstack((f["heads"], neg))
                y = np.arange(len(h)) < len(f["pos"])
                types = np.r_[f["types"], f["draws"][pool]["types"][j]]
                row = dict(product=float(roc_auc_score(y, h.prod(1))))
                for key, t in (("shared", np.zeros_like(types)), ("by_type", types)):
                    auc, f1, hull = optimum(h, y, t)
                    assert f1 == Fraction(ref["folds"][i][pool][j][key])
                    row[key] = dict(auc=str(auc), fp_tp=" ".join(f"{fp},{tp}" for fp, tp in hull))
                assert row["product"] <= float(Fraction(row["shared"]["auc"])) + 1e-12
                assert Fraction(row["shared"]["auc"]) <= Fraction(row["by_type"]["auc"])
                rows.append(row)
            pools[pool] = rows
            np.testing.assert_allclose(np.mean([r["product"] for r in rows]), f["reference"][pool]["auc"], atol=1e-12, rtol=0)
        folds.append(pools)
        print(version, i, flush=True)
    np.testing.assert_array_equal(np.sort(ids), expected)
    means, best = {}, {}
    def score(row, key):
        if key == "product":
            return row["product"]
        return float(Fraction(row[key]["auc"]))

    for key in ("product", "shared", "by_type"):
        means[key] = {
            pool: float(np.mean([score(row, key) for fold in folds for row in fold[pool]]))
            for pool in POOLS
        }
        best[key] = float(np.mean([
            max(score(row, key) for pool in POOLS for row in fold[pool]) for fold in folds
        ]))
    return dict(version=version, sources=ref["sources"], positives=len(ids), means=means,
                best_draw_per_fold=best, folds=folds)


if __name__ == "__main__":
    check_small()
    for version in ("v20", "v32"):
        result = evaluate(version)
        rounding_checks(result)
        write_json(HERE / f"evidence/table4-{version}/monotone-head-auc.json", result)
