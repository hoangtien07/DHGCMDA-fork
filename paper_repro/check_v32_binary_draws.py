"""Can uniform 1:1 negative draws reproduce the Table 3 F1 with the existence head?"""
from fractions import Fraction
from math import comb

import numpy as np
from scipy.stats import hypergeom

from research_score import BUNDLE, HERE, HISTORY, digest, read_json, write_json

# Smallest F1 that could round to the printed 0.8600.
TARGET = Fraction(17199, 20000)


def tail_count_bound(N, K, n, b, denominator):
    """Integer upper bound on #subsets of n with at most b successes among K."""
    low, high = max(0, n + K - N), min(K, n)
    if b < low:
        return 0
    if b >= high:
        return denominator
    last = comb(K, b) * comb(N - K, n - b)
    # P(b-1)/P(b); this ratio decreases when walking farther left.
    num = b * (N - K - n + b)
    den = (K - b + 1) * (n - b + 1)
    if num >= den:
        return denominator
    return min(denominator, (last * den + den - num - 1) // (den - num))


def fold_audit(z):
    pos = z["score_pos"][:, 0]
    eligible = z["truth_neg"].ravel() == 0
    neg = z["score_neg"][eligible, 0]
    n, N = len(pos), len(neg)
    assert n == 1571 and N >= n and (z["truth_pos"] > 0).all()
    assert len(np.unique(z["test_neg"][eligible], axis=0)) == N
    assert np.isfinite(pos).all() and np.isfinite(neg).all()
    # Raising any threshold to the next positive score preserves TP and can only remove FP.
    thresholds = np.unique(pos)
    tp = n - np.searchsorted(np.sort(pos), thresholds)
    K = N - np.searchsorted(np.sort(neg), thresholds)
    b = 2 * tp * TARGET.denominator // TARGET.numerator - n - tp
    probability = float(hypergeom.cdf(b, N, K, n).sum())
    denominator = comb(N, n)
    total = sum(tail_count_bound(N, int(k), n, int(limit), denominator) for k, limit in zip(K, b))
    bound = min(Fraction(total, denominator), Fraction(1))
    assert 0 < probability <= float(bound) * (1 + 1e-10)
    draw_metrics, maxima = [], []
    for seed in range(5):
        sample = neg[np.random.RandomState(seed).permutation(N)[:n]]
        fp = n - np.searchsorted(np.sort(sample), thresholds)
        maxima.append(float(np.max(2*tp/(n+tp+fp))))
        hit, false = np.count_nonzero(pos >= 0.3), np.count_nonzero(sample >= 0.3)
        draw_metrics.append([hit/(hit+false), hit/n, 2*hit/(n+hit+false)])
    upper_selective = np.max(2*tp/(n+tp+np.maximum(0, n+K-N)))
    selective = np.sort(neg)[:n]
    np.testing.assert_equal(upper_selective, np.max(2*tp/(2*n+tp-np.searchsorted(selective,thresholds))))
    return bound, dict(positives=n, eligible_negatives=N, positive_thresholds=len(thresholds),
                       max_f1_original_draws=maxima, mean_prf_at_0_3=np.mean(draw_metrics, axis=0).tolist(),
                       selective_negative_max_f1=float(upper_selective),
                       union_bound_scipy=probability, union_bound_integer_arithmetic=float(bound))


def selective_witness(folder, counts):
    # Counterexample chosen retrospectively. These FP counts were found by varying
    # per-fold counts around TP*(1/.7915-1), then checking both macro means.
    positive = []
    for fold in range(1, 6):
        with np.load(folder / f"fold_{fold}.npz") as z:
            positive.extend(z["score_pos"][:, 0])
    threshold = np.sort(positive)[-round(len(positive)*0.9421)]
    rows = []
    for fold, requested in enumerate(counts, 1):
        with np.load(folder / f"fold_{fold}.npz") as z:
            eligible = z["truth_neg"].ravel() == 0
            high = np.flatnonzero(eligible & (z["score_neg"][:,0] >= threshold))
            low = np.flatnonzero(eligible & (z["score_neg"][:,0] < threshold))
            n = len(z["test_pos"])
            tp = int((z["score_pos"][:,0] >= threshold).sum())
            draws = []
            for offset in range(5):
                take = np.r_[high[offset:offset+requested], low[offset:offset+n-requested]]
                assert len(np.unique(z["test_neg"][take], axis=0)) == n and eligible[take].all()
                fp = int((z["score_neg"][take, 0] >= threshold).sum())
                assert fp == requested
                draws.append([tp/(tp+fp), tp/n, 2*tp/(n+tp+fp)])
            rows.append(dict(fold=fold, tp=tp, fp=requested, prf=np.mean(draws,axis=0).tolist()))
    means = np.mean([row["prf"] for row in rows], axis=0)
    assert [f"{v:.4f}" for v in means] == ["0.7915","0.9421","0.8600"]
    return dict(threshold=float(threshold), folds=rows, mean_prf=means.tolist())


def run():
    profiles = {}
    hashes = read_json(BUNDLE / "manifest.json")["files"]
    for arm in ("K","T"):
        folder = HISTORY / f"v32-{arm}_star-1234-cpu"
        folds, total = [], Fraction(0)
        for fold in range(1, 6):
            p = folder / f"fold_{fold}.npz"
            assert digest(p) == hashes[p.relative_to(HERE.parent).as_posix()]
            with np.load(p) as z:
                bound, row = fold_audit(z)
            folds.append(row)
            total += 5 * bound
        measured = float(np.mean([r["max_f1_original_draws"] for r in folds]))
        np.testing.assert_allclose(measured, read_json(folder/"completion.json")["binary"]["f1"], atol=2e-7, rtol=0)
        counts = [493,292,392,391,392] if arm == "K" else [503,286,387,389,396]
        profiles[arm] = dict(folds=folds, mean_native_max_f1=measured,
                             selective_witness=selective_witness(folder, counts),
                             uniform_25_draws_probability_upper=float(min(total, 1)),
                             mean_prf_at_0_3=np.mean([r["mean_prf_at_0_3"] for r in folds],axis=0).tolist(),
                             selective_negative_max_mean_f1=float(np.mean([r["selective_negative_max_f1"] for r in folds])))
    write_json(HERE / "evidence/table3-v32/binary-draw-bounds.json",
               dict(target_lower=str(TARGET), fixed_threshold=0.3, profiles=profiles))


if __name__ == "__main__":
    run()
