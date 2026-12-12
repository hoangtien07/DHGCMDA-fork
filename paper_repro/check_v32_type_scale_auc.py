"""Bound the matched v3.2 AUC when each type keeps its internal score ordering."""

from fractions import Fraction
from itertools import combinations

import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import roc_auc_score

from check_r4_tdrc_v32_axes import OUT, SOURCE_TYPES
from research_score import digest, mean, read_json, write_json


def groups(scores, y):
    levels, ids = np.unique(scores, return_inverse=True)
    pos = np.bincount(ids[y], minlength=len(levels))[::-1]
    neg = np.bincount(ids[~y], minlength=len(levels))[::-1]
    return levels[::-1], pos, neg


def blocks(pos, neg):
    # Adjacent blocks in descending score order must have decreasing positive rates.
    stack = []
    for i, (p, n) in enumerate(zip(pos.tolist(), neg.tolist(), strict=True)):
        start = i
        while stack:
            lo, _, pp, nn = stack[-1]
            if pp * n >= p * nn:
                break
            stack.pop()
            start, p, n = lo, p + pp, n + nn
        stack.append((start, i + 1, p, n))
    return stack


def cross_bound(p, n, q, m):
    # Best cross-type wins after merging two ordered lists, counting ties within
    # a type separately. A block of equal scores within a type is indivisible.
    q_prefix = np.r_[0, np.cumsum(q)]
    m_prefix = np.r_[0, np.cumsum(m)]
    row = np.zeros(len(q) + 1, dtype=np.int64)
    for hits, misses in zip(np.cumsum(p), n, strict=True):
        append_first = row + misses * q_prefix
        gain = hits * m_prefix
        row = gain + np.maximum.accumulate(append_first - gain)
    return int(row[-1])


def within_plateau_bound(pos, neg):
    # All partitions into contiguous constant-score blocks, in doubled win units.
    p, n = np.r_[0, np.cumsum(pos)], np.r_[0, np.cumsum(neg)]
    optimum = np.zeros(len(p), dtype=np.int64)
    for end in range(1, len(p)):
        optimum[end] = np.max(optimum[:end] + (p[:end] + p[end]) * (n[end] - n[:end]))
    return int(optimum[-1])


def oracle(scores, y, types):
    chains, chunks = [], []
    for index, t in enumerate(np.unique(types)):
        _, pos, neg = groups(scores[types == t], y[types == t])
        chains.append((pos, neg))
        for start, stop, p, n in blocks(pos, neg):
            chunks.append((Fraction(p, p + n), index, start, stop))
    # A concrete merged ranking. Keep the original levels distinct within every block.
    chunks.sort(key=lambda b: -b[0])
    earlier, achieved, with_plateaus = 0, 0, 0
    for _, t, start, stop in chunks:
        p, n = (x[start:stop] for x in chains[t])
        achieved += int(np.sum((2 * (earlier + np.cumsum(p)) - p) * n))
        with_plateaus += int((2 * earlier + p.sum()) * n.sum())
        earlier += int(p.sum())
    within = sum(int(np.sum((2 * np.cumsum(p) - p) * n)) for p, n in chains)
    cross = 2 * sum(cross_bound(*a, *b) for a, b in combinations(chains, 2))
    upper = within + cross
    assert achieved == upper  # All ten two-type upper bounds are jointly attainable.
    assert with_plateaus == cross + sum(within_plateau_bound(p, n) for p, n in chains)
    denominator = 2 * y.sum() * (~y).sum()
    return upper / denominator, with_plateaus / denominator


def fit_scales(scores, truth, types):
    return [IsotonicRegression(out_of_bounds="clip").fit(scores[types == t], truth[types == t])
            for t in range(len(SOURCE_TYPES))]


def calibrated_auc(scales, scores, truth, types):
    calibrated = np.empty(len(scores))
    for t, scale in enumerate(scales):
        mask = types == t
        calibrated[mask] = scale.predict(scores[mask])
    # Break calibration plateaus by the original score; exact input ties stay tied.
    _, ranks = np.unique(np.column_stack((calibrated, scores)), axis=0, return_inverse=True)
    return float(roc_auc_score(truth, ranks))


def main():
    matched = read_json(OUT / "tdrc-r4-fit.json")
    archive = OUT / "tdrc-r4-fit-scores.npz"
    assert digest(archive) == matched["score_archive_sha256"]
    rows = []
    with np.load(archive) as tdrc:
        for i, ref in enumerate(matched["folds"]):
            split = OUT / f"r4-fold{i}-seed1234.npz"
            path = OUT / f"r4-fold{i}-population.npy"
            assert ref["fold"] == i and digest(split) == ref["split_archive_sha256"]
            meta = read_json(path.with_suffix(".json"))
            assert digest(path) == meta["tensor_sha256"] and digest(split) == meta["archived_sha256"]
            tensor = np.load(path, mmap_mode="r")
            with np.load(split) as z:
                val = np.vstack((z["val"], z["val_neg"]))
                val_y = np.arange(len(val)) < len(z["val"])
                test, draws = z["test"], z["test_negs"]
                np.testing.assert_array_equal(tensor[tuple(val.T)], z["best_val_scores"])
            r4_scale = fit_scales(tensor[tuple(val.T)], val_y, val[:, 2])
            tdrc_scale = fit_scales(tdrc[f"fold{i}_val"], val_y, val[:, 2])
            results = []
            for ids, tdrc_neg in zip(draws, tdrc[f"fold{i}_neg"], strict=True):
                positions = np.vstack((test, ids))
                types = positions[:, 2]
                y = np.arange(len(types)) < len(test)
                r4_scores = tensor[tuple(positions.T)]
                baseline = np.r_[tdrc[f"fold{i}_pos"], tdrc_neg]
                raw = float(roc_auc_score(y, r4_scores))
                adjusted = calibrated_auc(r4_scale, r4_scores, y, types)
                best, weak = oracle(r4_scores, y, types)
                assert best >= max(raw, adjusted) - 1e-12
                results.append(dict(r4_raw=raw, tdrc_raw=float(roc_auc_score(y, baseline)),
                                    r4_validation=adjusted, tdrc_validation=calibrated_auc(tdrc_scale, baseline, y, types),
                                    r4_oracle=best, r4_oracle_allow_new_ties=weak))
            avg = mean(results)
            for arm in ("r4", "tdrc"):
                np.testing.assert_allclose(avg[arm + "_raw"], ref["scores"][arm]["balanced_draw_mean"]["auc"],
                                           rtol=0, atol=1e-12)
            rows.append(dict(fold=i, positives=len(test), split_sha256=digest(split),
                             tensor_sha256=meta["tensor_sha256"], mean=avg, draws=results))
    best_draw = {}
    for key in ("r4_oracle", "r4_oracle_allow_new_ties"):
        best_draw[key] = dict(
            auc=float(np.mean([max(d[key] for d in row["draws"]) for row in rows])),
            gap_vs_raw_tdrc=float(np.mean([max(d[key] - d["tdrc_raw"] for d in row["draws"]) for row in rows])),
        )
    write_json(OUT / "type-scale-auc-bound.json", dict(types=list(SOURCE_TYPES), folds=rows,
               mean=mean([row["mean"] for row in rows]), best_draw_per_fold=best_draw, tdrc_sha256=digest(archive)))


if __name__ == "__main__":
    main()
