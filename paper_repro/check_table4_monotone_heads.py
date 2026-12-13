"""Exact F1 ceilings for coordinatewise nondecreasing readouts of two frozen scores."""
from bisect import bisect_left, insort
from fractions import Fraction
from itertools import product

import numpy as np

from check_r4_score_heads import max_test_f1
from check_table4_pooled_folds import POOLS, load_fold
from research_score import HERE, read_json, write_json


def events(heads, truth):
    # Equal existence: insert every negative before querying any positive.
    order = np.lexsort((truth, -heads[:, 0]))
    return list(zip(truth[order].tolist(), heads[order, 1].tolist()))


def min_error_cost(groups, pos_cost, neg_cost):
    # Weighted minimum vertex cover of positive/negative dominance conflicts.
    # Match each positive to eligible negatives, consuming the least eligible y first.
    cost = 0
    for group in groups:
        available, capacity = [], []
        for positive, y in group:
            if not positive:
                insort(available, (y, len(capacity)))
                capacity.append(neg_cost)
                continue
            remaining = pos_cost
            j = bisect_left(available, (y, -1))
            while remaining and j < len(available):
                idx = available[j][1]
                used = min(remaining, capacity[idx])
                cost += used
                remaining -= used
                capacity[idx] -= used
                if capacity[idx] == 0:
                    available.pop(j)
    return cost


def ceiling(heads, truth, strata):
    positives = int(truth.sum())
    groups = [events(heads[strata == k], truth[strata == k]) for k in np.unique(strata)]

    def surplus(num, den):
        cost = min_error_cost(groups, 2 * den - num, num)
        return 2 * (den - num) * positives - cost

    # F1 is a rational with denominator <= positives + total observations.
    max_den = positives + len(truth)
    grid = 1 << (2 * max_den.bit_length() + 1)
    lo, hi = 0, grid + 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if surplus(mid, grid) >= 0:
            lo = mid
        else:
            hi = mid
    ratio = Fraction(lo, grid).limit_denominator(max_den)
    assert surplus(ratio.numerator, ratio.denominator) == 0
    return ratio


def best_weighted_sum(heads, truth, strata, positive_weight, negative_cost):
    # Independent dynamic program. As x increases, the called prefix of descending y can only grow.
    best = 0
    for k in np.unique(strata):
        data, y = heads[strata == k], truth[strata == k]
        order = np.argsort(data[:, 0], kind="stable")
        sorted_x = data[order, 0]
        ends = np.r_[np.flatnonzero(np.diff(sorted_x)) + 1, len(data)]
        levels, column = np.unique(-data[order, 1], return_inverse=True)
        weight = np.where(y[order], positive_weight, -negative_cost)
        dp = np.zeros(1 + len(levels), dtype=np.int64)
        start = 0
        for end in ends:
            np.maximum.accumulate(dp, out=dp)
            for i in range(start, end):
                dp[column[i] + 1:] += weight[i]
            start = end
        best += int(dp.max())
    return best


def verify_ratio(heads, truth, strata, ratio):
    num, den = ratio.numerator, ratio.denominator
    assert best_weighted_sum(heads, truth, strata, 2 * den - num, num) == num * int(truth.sum())


def check_small():
    rng = np.random.default_rng(42)
    for _ in range(20):
        heads = rng.integers(0, 4, size=(8, 2)).astype(float)
        truth = rng.permutation(np.arange(8)) < 4
        for strata in (np.zeros(8, int), rng.integers(0, 3, size=8)):
            forces = (heads[:, None] <= heads[None, :]).all(2) & (strata[:, None] == strata[None, :])
            best = Fraction(0)
            for bits in product((False, True), repeat=8):
                called = np.array(bits)
                if not np.any(forces & called[:, None] & ~called[None, :]):
                    best = max(best, Fraction(2 * int((truth & called).sum()), 4 + int(called.sum())))
            assert ceiling(heads, truth, strata) == best


def evaluate(version):
    baseline = read_json(HERE / "evidence/table4-pooled-folds.json")[version]
    folds, ids = [], []
    for i in range(5):
        f, expected = load_fold(version, i, include_heads=True)
        assert baseline["sources"][i] == dict(scores=f["source"], split=f["split"], threshold=f["threshold"])
        ids.extend(f["ids"])
        pools = {}
        for pool in POOLS:
            draws = []
            for j, negative in enumerate(f["draws"][pool]["heads"]):
                heads = np.vstack((f["heads"], negative))
                assert np.all(np.isfinite(heads)) and np.all((heads >= 0) & (heads <= 1))
                truth = np.arange(len(heads)) < len(f["pos"])
                types = np.r_[f["types"], f["draws"][pool]["types"][j]]
                joint = heads.prod(1)
                np.testing.assert_array_equal(joint, np.r_[f["pos"], f["draws"][pool]["scores"][j]])
                product_f1 = max_test_f1(joint[truth], joint[~truth])
                shared = ceiling(heads, truth, np.zeros_like(types))
                by_type = ceiling(heads, truth, types)
                verify_ratio(heads, truth, np.zeros_like(types), shared)
                verify_ratio(heads, truth, types, by_type)
                assert product_f1 <= float(shared) + 1e-14 and shared <= by_type
                draws.append(dict(product=product_f1, shared=str(shared), by_type=str(by_type)))
            pools[pool] = draws
        folds.append(pools)
        print(f"{version} fold {i} complete", flush=True)
    np.testing.assert_array_equal(np.sort(ids), expected)
    means, best = {}, {}
    for key in ("product", "shared", "by_type"):
        means[key] = {pool: float(np.mean([float(Fraction(d[key])) for f in folds for d in f[pool]])) for pool in POOLS}
        best[key] = float(np.mean([max(float(Fraction(d[key])) for pool in POOLS for d in f[pool]) for f in folds]))
    return dict(positives=len(ids), sources=baseline["sources"], means=means, best_draw_per_fold=best, folds=folds)


if __name__ == "__main__":
    check_small()
    for v in ("v20", "v32"):
        write_json(HERE / f"evidence/table4-{v}/monotone-head-f1.json", evaluate(v))
