"""Can shared negative-type weights recover the two published AUCs on fixed scores?"""
import numpy as np
from scipy.optimize import linprog
from sklearn.metrics import roc_auc_score

from check_r4_negative_population import ROOT, auc_credit
from research_score import HERE, digest, read_json, write_json


def fit_weights(cells, target):
    # cells[draw, type, model] contains conditional AUCs on the same negative IDs.
    draws, types, _ = cells.shape
    scores = cells.reshape(-1, 2).T / draws
    simplex = np.kron(np.eye(draws), np.ones(types))
    design = np.vstack((scores, -scores))
    lp = linprog(np.r_[np.zeros(draws * types), 1],
                 A_ub=np.column_stack((design, -np.ones(4))), b_ub=np.r_[target, -target],
                 A_eq=np.column_stack((simplex, np.zeros(draws))), b_eq=np.ones(draws),
                 bounds=(0, None), method="highs")
    assert lp.success
    weights = lp.x[:-1].reshape(draws, types)
    np.testing.assert_allclose(weights.sum(axis=1), 1, atol=1e-10)
    assert weights.min() >= -1e-10
    fitted = (cells * weights[:, :, None]).sum(axis=1).mean(axis=0)
    # For a direction with L1 norm <= 1, the target projection minus the
    # largest attainable projection lower-bounds the maximum absolute error.
    dual = lp.ineqlin.marginals
    direction = dual[:2] - dual[2:]
    assert np.abs(direction).sum() <= 1 + 1e-10
    lower = target @ direction - (cells @ direction).max(axis=1).mean()
    np.testing.assert_allclose([np.max(np.abs(fitted-target)), lower], lp.fun, rtol=0, atol=1e-9)
    gap = cells[:, :, 0] - cells[:, :, 1]
    return dict(closest_auc=fitted.tolist(), min_max_absolute_error=float(lp.fun),
                feasible_gap_range=[float(gap.min(axis=1).mean()), float(gap.max(axis=1).mean())],
                weights=weights.tolist(), separating_direction=direction.tolist(),
                verified_lower_bound=float(lower))


def analyze(version, target):
    directory = HERE / "evidence" / f"table4-{version}"
    reference = read_json(directory / "tdrc-r4-fit.json")
    baseline = directory / "tdrc-r4-fit-scores.npz"
    assert digest(baseline) == reference["score_archive_sha256"]
    data = ROOT / "data" / ("v2.0.npz" if version == "v20" else "v3.2_ref_MDAv3.2-3.npz")
    assert digest(data) == reference["input_sha256"]
    with np.load(data) as dataset:
        types = dataset["type_names"].tolist()
    cells, observed, hashes, observed_weights, balanced_by_positive_type = [], [], [], [], []
    with np.load(baseline) as tdrc:
        for fold, ref in enumerate(reference["folds"]):
            archive = directory / f"r4-fold{fold}-seed1234.npz"
            hashes.append(digest(archive))
            assert hashes[-1] == ref["split_archive_sha256"] and ref["fold"] == fold
            with np.load(archive) as z:
                ids, negative_ids, scores = z["test"], z["test_negs"], z["test_scores"][1:]
            n = len(ids)
            assert scores.shape == (10, 2*n) and negative_ids.shape == (10, n, 3)
            for draw, (negative, packed) in enumerate(zip(negative_ids, scores, strict=True)):
                positive_scores = (packed[:n], tdrc[f"fold{fold}_pos"])
                negative_scores = (packed[n:], tdrc[f"fold{fold}_neg"][draw])
                credit = np.column_stack([auc_credit(p, b) for p, b in zip(positive_scores, negative_scores)])
                counts = np.bincount(negative[:, 2], minlength=len(types))
                assert len(counts) == len(types) and (counts > 0).all()
                grouped = np.array([credit[negative[:, 2] == k].mean(axis=0) for k in range(len(counts))])
                empirical = counts @ grouped / n
                for m, (p, b) in enumerate(zip(positive_scores, negative_scores)):
                    np.testing.assert_allclose(empirical[m], roc_auc_score(np.repeat([1, 0], n), np.r_[p, b]),
                                               atol=1e-12, rtol=0)
                observed.append(empirical)
                observed_weights.append(counts / n)
                balanced_by_positive_type.append(np.bincount(ids[:, 2], minlength=len(types)) @ grouped / n)
                cells.append(grouped)
            expected = [ref["scores"][m]["balanced_draw_mean"]["auc"] for m in ("r4", "tdrc")]
            np.testing.assert_allclose(np.mean(observed[-10:], axis=0), expected, rtol=0, atol=1e-12)
    cells = np.array(cells)
    assert len(cells) == 50
    means = cells.mean(axis=0)
    gap = means[:, 0] - means[:, 1]
    # Minimum total weight on types favoring R4 that can give the printed AUC gap.
    mass = linprog((gap > 0).astype(float), A_eq=np.vstack((np.ones(len(gap)), gap)),
                   b_eq=[1, target[0] - target[1]], bounds=(0, None), method="highs")
    assert mass.success
    np.testing.assert_allclose(mass.x @ gap, target[0] - target[1], atol=1e-10, rtol=0)
    if np.any(gap <= 0):
        best_other = gap[gap <= 0].max()
        minimum = max(0., (target[0] - target[1] - best_other) / (gap.max() - best_other))
        np.testing.assert_allclose(minimum, mass.fun, atol=1e-10, rtol=0)
    return dict(target=target.tolist(), archived_auc=np.mean(observed, axis=0).tolist(),
                negative_type_order=types, archived_type_weights=np.mean(observed_weights, axis=0).tolist(),
                auc_matching_positive_type_mix=np.mean(balanced_by_positive_type, axis=0).tolist(),
                min_mass_on_types_favoring_r4_for_printed_gap=float(mass.fun), gap_witness=mass.x.tolist(),
                hashes=dict(r4_by_fold=hashes, tdrc=digest(baseline)),
                mean_auc_by_negative_type=cells.mean(axis=0).tolist(),
                shared_across_draws=fit_weights(cells.mean(axis=0, keepdims=True), target),
                separate_by_draw=fit_weights(cells, target))


if __name__ == "__main__":
    targets = {"v20": [.9669, .8973], "v32": [.9181, .8962]}
    write_json(HERE / "evidence/table4-paired-negative-types.json",
               {v: analyze(v, np.asarray(t)) for v, t in targets.items()})
