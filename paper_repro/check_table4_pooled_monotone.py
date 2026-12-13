"""Optimize pooled out-of-fold F1 over monotone head readouts and one draw per fold."""
from fractions import Fraction
from itertools import product

import numpy as np

from check_table4_monotone_heads import best_weighted_sum, events, min_error_cost
from check_table4_pooled_folds import POOLS, load_fold
from research_score import HERE, read_json, write_json


def solve(folds, target):
    # Each tuple is a fold's available draw with the same test-positive IDs.
    supports = [int(fold[0][2].sum()) for fold in folds]
    total = sum(supports)
    streams = []
    for support, fold in zip(supports, folds, strict=True):
        options = []
        for name, heads, truth, types in fold:
            assert len(heads) == len(truth) == 2 * support and truth.sum() == support
            options.append([events(heads[types == k], truth[types == k]) for k in np.unique(types)])
        streams.append(options)

    def fold_costs(options, num, den):
        return [min_error_cost(groups, 2 * den - num, num) for groups in options]

    def surplus(num, den):
        loss = sum(min(fold_costs(options, num, den)) for options in streams)
        return 2 * (den - num) * total - loss

    limit = 3 * total  # denominator is total positives plus all predicted positives
    grid = 1 << (2 * limit.bit_length() + 1)
    low, high = 0, grid + 1
    while high - low > 1:
        mid = (low + high) // 2
        if surplus(mid, grid) >= 0:
            low = mid
        else:
            high = mid
    ratio = Fraction(low, grid).limit_denominator(limit)
    num, den = ratio.numerator, ratio.denominator
    assert surplus(num, den) == 0
    choices = []
    for support, fold, options in zip(supports, folds, streams, strict=True):
        costs = fold_costs(options, num, den)
        selected = int(np.argmin(costs))
        for j, (name, heads, truth, types) in enumerate(fold):
            # On primary-objective ties maximize TP. Encoding is exact since TP <= support.
            scale = support + 1
            raw = best_weighted_sum(heads, truth, types, (2 * den - num) * scale + 1, num * scale)
            objective, tp = divmod(raw, scale)
            assert objective == (2 * den - num) * support - costs[j]
            calls, remainder = divmod(2 * den * tp - objective, num)
            assert remainder == 0 and 0 <= tp <= support and tp <= calls <= tp + support
            if j == selected:
                choices.append(dict(draw=name, tp=tp, fp=calls - tp, fn=support - tp))
    tp, fp, fn = (sum(c[k] for c in choices) for k in ("tp", "fp", "fn"))
    assert Fraction(2 * tp, 2 * tp + fp + fn) == ratio
    edge = target - Fraction(1, 20000)
    margin = surplus(edge.numerator, edge.denominator)
    assert (margin >= 0) == (ratio >= edge)
    return dict(f1=float(ratio), fraction=str(ratio), counts=dict(tp=tp, fp=fp, fn=fn),
                selected_draws=choices, lower_rounding_edge=str(edge), rounding_edge_surplus=margin)


def check_small():
    rng = np.random.default_rng(42)
    for separate in (False, True):
        for _ in range(6):
            folds, possibilities = [], []
            for n in (2, 3):
                options, counts = [], set()
                positive = rng.integers(0, 3, (n, 2))
                pos_types = rng.integers(0, 2, n)
                y = np.arange(2 * n) < n
                for j in range(2):
                    x = np.vstack((positive, rng.integers(0, 3, (n, 2))))
                    t = np.r_[pos_types, rng.integers(0, 2, n)] if separate else np.zeros(2 * n, int)
                    options.append((str(j), x, y, t))
                    forces = (x[:, None] <= x[None, :]).all(2) & (t[:, None] == t[None, :])
                    for bits in product((False, True), repeat=2 * n):
                        b = np.array(bits)
                        if not np.any(forces & b[:, None] & ~b[None, :]):
                            counts.add((int((y & b).sum()), int(b.sum())))
                folds.append(options)
                possibilities.append(counts)
            brute = max(Fraction(2 * (t + u), 5 + c + d) for (t, c), (u, d) in product(*possibilities))
            assert str(brute) == solve(folds, Fraction(9, 10))["fraction"]


def evaluate(version, target):
    previous = read_json(HERE / f"evidence/table4-{version}/monotone-head-f1.json")
    options = {"shared": [], "by_type": []}
    ids = []
    for index, source in enumerate(previous["sources"]):
        fold, expected = load_fold(version, index, include_heads=True)
        assert source == dict(scores=fold["source"], split=fold["split"], threshold=fold["threshold"])
        ids.extend(fold["ids"])
        current = {k: [] for k in options}
        for pool in POOLS:
            group = fold["draws"][pool]
            assert len(group["heads"]) == 10
            for j, neg in enumerate(group["heads"]):
                heads = np.vstack((fold["heads"], neg))
                types = np.r_[fold["types"], group["types"][j]]
                truth = np.arange(len(heads)) < len(fold["pos"])
                for key, strata in (("shared", np.zeros_like(types)), ("by_type", types)):
                    current[key].append((f"{pool}/{j}", heads, truth, strata))
        for key in options:
            options[key].append(current[key])
    np.testing.assert_array_equal(np.sort(ids), expected)
    result = {key: solve(folds, target) for key, folds in options.items()}
    assert result["shared"]["f1"] <= result["by_type"]["f1"]
    return dict(positives=len(ids), target=str(target), pooled=result,
                fold_mean=previous["best_draw_per_fold"], sources=previous["sources"])


if __name__ == "__main__":
    check_small()
    for version, target in (("v20", "0.9278"), ("v32", "0.8674")):
        write_json(HERE / f"evidence/table4-{version}/pooled-monotone-head-f1.json", evaluate(version, Fraction(target)))
        print(f"Verified {version}", flush=True)
