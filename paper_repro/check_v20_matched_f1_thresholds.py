"""Threshold sensitivity of masked C1 and triplet F1 on the same held-out IDs."""

import numpy as np
from scipy.stats import hypergeom

from compare_v20_c1_triplet_pairs import CV, balanced_cut, common_cells
from research_score import digest, read_json, write_json


ARMS = ("C", "triplet")
REPEATS = 4000
SEED = 1234


def weighted_thresholds(pos, neg, pos_weights, neg_weights):
    scores = np.r_[pos, neg]
    order = np.argsort(-scores, kind="stable")
    ends = np.r_[np.flatnonzero(np.diff(scores[order])), len(scores) - 1]
    weights = np.column_stack((pos_weights, neg_weights))[:, order]
    tpr = np.cumsum(weights * (order < len(pos)), axis=1)[:, ends] / pos_weights.sum(axis=1)[:, None]
    fpr = np.cumsum(weights * (order >= len(pos)), axis=1)[:, ends] / neg_weights.sum(axis=1)[:, None]
    best = np.argmax(2 * tpr / (1 + tpr + fpr), axis=1)
    return scores[order[ends[best]]]


def operating_points(pos, neg, cuts):
    n, size = len(pos), len(neg)
    tp = n - np.searchsorted(np.sort(pos), cuts)
    fp = size - np.searchsorted(np.sort(neg), cuts)
    k = np.arange(n + 1)
    mass = hypergeom.pmf(k, size, fp[:, None], n)
    np.testing.assert_allclose(mass.sum(axis=1), 1, rtol=0, atol=1e-10)
    expected = (mass * (2 * tp[:, None] / (n + tp[:, None] + k))).sum(axis=1)
    return expected, tp / n, fp / size


def summarize():
    base = CV / "c1-common-pair-comparison.json"
    reference = read_json(base)
    cells, coverage, hashes = common_cells()
    assert hashes == reference["c1_hashes"] and coverage["positives"] == reference["positives"]
    calibration_ids = np.unique(np.concatenate([ids for _, _, _, _, _, vp, vn in cells for ids in (vp, vn)]))
    weights = np.random.default_rng(SEED).exponential(size=(REPEATS, len(calibration_ids)))
    rows = []
    sums = {p: {a: np.zeros(REPEATS) for a in ARMS} for p in ("drawn", "broad")}
    for (row, scores, pos, drawn, broad, vp, vn), old in zip(cells, reference["cells"], strict=True):
        assert row["id_hashes"] == old["id_hashes"] and row["triplet_tensor_sha256"] == old["triplet_tensor_sha256"]
        out = dict(c1_fold=row["c1_fold"], triplet_fold=row["triplet_fold"], positives=len(pos), arms={})
        for name in ARMS:
            values = scores[name].astype(np.float64)
            pc, nc = values[vp], values[vn]
            cut = balanced_cut(pc, nc)
            assert cut == old["arms"][name]["threshold"]
            boot = weighted_thresholds(pc, nc, weights[:, np.searchsorted(calibration_ids, vp)],
                                       weights[:, np.searchsorted(calibration_ids, vn)])
            levels = np.unique(np.r_[pc, nc])
            below = levels[levels < cut]
            midpoint = (cut + (below[-1] if len(below) else 0.0)) / 2
            np.testing.assert_array_equal(levels >= cut, levels >= midpoint)
            # Between test-positive score levels, raising the cutoff can only remove false positives.
            test_levels = np.unique(values[pos])
            cuts = np.unique(np.r_[cut, midpoint, boot, test_levels])
            arm = dict(calibration_cut=cut, same_calls_midpoint=float(midpoint))
            for pool, neg in (("drawn", drawn), ("broad", broad)):
                f1, tpr, fpr = operating_points(values[pos], values[neg], cuts)
                original = np.searchsorted(cuts, cut)
                oracle_ids = np.searchsorted(cuts, test_levels)
                oracle = oracle_ids[np.argmax(f1[oracle_ids])]
                np.testing.assert_allclose(f1[original], old["arms"][name][pool]["expected_draw_f1"],
                                           rtol=0, atol=1e-12)
                assert f1[oracle] >= f1.max() - 1e-12
                arm[pool] = dict(calibrated=float(f1[original]), same_calls_midpoint=float(f1[np.searchsorted(cuts, midpoint)]),
                                 oracle=float(f1[oracle]), shortfall=float(f1[oracle] - f1[original]),
                                 recall=float(tpr[original]), false_positive_rate=float(fpr[original]))
                sums[pool][name] += len(pos) * f1[np.searchsorted(cuts, boot)]
            out["arms"][name] = arm
        rows.append(out)

    summary = {}
    for pool, trajectories in sums.items():
        averages = {a: {k: float(np.average([r["arms"][a][pool][k] for r in rows],
                                             weights=[r["positives"] for r in rows]))
                        for k in rows[0]["arms"][a][pool]} for a in ARMS}
        delta = {k: averages["C"][k] - averages["triplet"][k] for k in averages["C"]}
        np.testing.assert_allclose(delta["calibrated"], delta["oracle"] - delta["shortfall"], atol=1e-12, rtol=0)
        boot_delta = (trajectories["C"] - trajectories["triplet"]) / coverage["positives"]
        summary[pool] = dict(arms=averages, masked_c1_minus_triplet=delta,
                             calibration_weight_delta_quantiles=np.quantile(boot_delta, [.025, .5, .975]).tolist(),
                             calibration_weight_fraction_positive=float(np.mean(boot_delta > 0)))
    write_json(CV / "matched-f1-thresholds.json", dict(
        reference_sha256=digest(base), calibration_unique_ids=len(calibration_ids), repeats=REPEATS,
        seed=SEED, calibration_weights="One shared unit-exponential weight per pair ID in each replicate",
        summary=summary, cells=rows))


if __name__ == "__main__":
    summarize()
