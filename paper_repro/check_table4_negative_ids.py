"""Reselect distinct negative triplets within the frozen per-fold, per-type counts."""
import hashlib
from dataclasses import dataclass

import numpy as np
from sklearn.metrics import auc, f1_score, precision_recall_curve, roc_auc_score

from check_r4_negative_population import ROOT, auc_credit
from research_score import HERE, digest, read_json, write_json


@dataclass
class Pool:
    ids: np.ndarray
    original: np.ndarray
    degree: np.ndarray
    positive: np.ndarray
    negative: np.ndarray
    credit: np.ndarray
    threshold: np.ndarray


def load_pools(version):
    directory = HERE / "evidence" / f"table4-{version}"
    reference = read_json(directory / "tdrc-r4-fit.json")
    dataset = ROOT / "data" / ("v2.0.npz" if version == "v20" else "v3.2_ref_MDAv3.2-3.npz")
    assert digest(dataset) == reference["input_sha256"]
    with np.load(dataset) as data:
        labels = data["Y"].astype(bool)
    path = directory / "tdrc-r4-fit-scores.npz"
    assert digest(path) == reference["score_archive_sha256"]
    pools = []
    with np.load(path) as tdrc:
        for f, row in enumerate(reference["folds"]):
            archive = directory / f"r4-fold{f}-seed1234.npz"
            assert row["fold"] == f and digest(archive) == row["split_archive_sha256"]
            with np.load(archive) as z:
                test, train = z["test"], z["train"]
                draws, scores = z["test_negs"], z["test_scores"][1:]
            n = len(test)
            ids, first, inverse = np.unique(draws.reshape(-1, 3), axis=0, return_index=True, return_inverse=True)
            original = inverse.reshape(10, n)
            assert labels[tuple(test.T)].all() and not labels[tuple(ids.T)].any()
            assert all(len(np.unique(draw)) == n for draw in original)
            assert (scores[:, :n] == scores[0, :n]).all()
            positive = np.column_stack((scores[0, :n], tdrc[f"fold{f}_pos"]))
            negative = np.column_stack((scores[:, n:].ravel(), tdrc[f"fold{f}_neg"].ravel()))
            np.testing.assert_array_equal(negative[first][inverse], negative)
            negative = negative[first]
            credit = np.column_stack([auc_credit(positive[:, m], negative[:, m]) for m in range(2)])
            fit = np.zeros_like(labels)
            fit[tuple(train.T)] = True
            mi, disease, kind = ids.T
            degree = (1 + fit.sum(axis=1)[mi, kind]) * (1 + fit.sum(axis=0)[disease, kind])
            threshold = np.array([row["scores"][model]["threshold"] for model in ("r4", "tdrc")])
            pools.append(Pool(ids, original, degree, positive, negative, credit, threshold))
    return pools, reference


def degree_selection(pool, draw, ascending, rng):
    chosen = []
    tie = rng.random(len(pool.ids))
    for k, count in enumerate(np.bincount(pool.ids[pool.original[draw], 2])):
        candidates = np.flatnonzero(pool.ids[:, 2] == k)
        direction = 1 if ascending else -1
        order = np.lexsort((tie[candidates], direction * pool.degree[candidates]))
        chosen.extend(candidates[order[:count]])
    return np.array(chosen)


def match_auc(pools, draw, target, rng):
    # This constructive counterexample uses test positives and both models' scores.
    selected = [p.original[draw].copy() for p in pools]
    current = np.mean([p.credit[s].mean(axis=0) for p, s in zip(pools, selected)], axis=0)
    strata = []
    for f, (pool, indexes) in enumerate(zip(pools, selected)):
        for k in np.unique(pool.ids[:, 2]):
            slots = np.flatnonzero(pool.ids[indexes, 2] == k)
            outside = np.setdiff1d(np.flatnonzero(pool.ids[:, 2] == k), indexes[slots])
            strata.append((f, slots, outside))

    for _ in range(50000):
        if np.max(np.abs(current - target)) < 0.000045:
            break
        f, slots, outside = strata[rng.integers(len(strata))]
        pool, indexes = pools[f], selected[f]
        before = rng.choice(slots, size=64)
        after = rng.integers(len(outside), size=64)
        change = (pool.credit[outside[after]] - pool.credit[indexes[before]]) / (len(pools)*len(indexes))
        cost = np.sum((current - target + change)**2, axis=1)
        best = np.argmin(cost)
        if cost[best] < np.sum((current-target)**2):
            i, j = before[best], after[best]
            indexes[i], outside[j] = outside[j], indexes[i]
            current += change[best]
    assert np.max(np.abs(current - target)) < .00005
    return selected


def measure(pool, draw, indexes):
    original = pool.original[draw]
    n = len(original)
    assert len(indexes) == len(np.unique(indexes)) == n
    np.testing.assert_array_equal(np.bincount(pool.ids[indexes, 2]), np.bincount(pool.ids[original, 2]))
    y = np.repeat([True, False], n)
    result = []
    for m in range(2):
        score = np.r_[pool.positive[:, m], pool.negative[indexes, m]]
        precision, recall, _ = precision_recall_curve(y, score)
        best_f1 = np.max(2 * precision * recall / np.maximum(precision + recall, 1e-15))
        result.append([roc_auc_score(y, score), auc(recall, precision), f1_score(y, score >= pool.threshold[m]), best_f1])
    np.testing.assert_allclose(np.asarray(result)[:, 0], pool.credit[indexes].mean(axis=0), atol=1e-12, rtol=0)
    return np.array(result)


def analyze(version, target):
    pools, reference = load_pools(version)
    policies = ("original", "low_degree", "high_degree", "match_test_auc")
    output = {policy: [] for policy in policies}
    for draw in range(10):
        oracle = match_auc(pools, draw, target, np.random.default_rng(1234 + draw))
        for policy in policies:
            rows, changed = [], 0
            witness = hashlib.sha256()
            for f, pool in enumerate(pools):
                original = pool.original[draw]
                if policy == "match_test_auc":
                    chosen = oracle[f]
                elif policy == "original":
                    chosen = original
                else:
                    chosen = degree_selection(pool, draw, policy == "low_degree",
                                              np.random.default_rng(2025 + 10*f + draw))
                rows.append(measure(pool, draw, chosen))
                changed += len(original) - np.intersect1d(original, chosen).size
                witness.update(pool.ids[np.sort(chosen)].astype("<i8").tobytes())
            metrics = np.mean(rows, axis=0)
            if policy == "match_test_auc":
                np.testing.assert_array_equal(np.round(metrics[:, 0], 4), target)
            output[policy].append(dict(metrics=metrics.tolist(), exchanged=int(changed), id_sha256=witness.hexdigest()))
    means = {k: np.mean([r["metrics"] for r in v], axis=0).tolist() for k,v in output.items()}
    for m, model in enumerate(("r4", "tdrc")):
        previous = reference["means"][model]["balanced_draw_mean"]
        np.testing.assert_allclose(means["original"][m][:3], [previous[key] for key in ("auc","aupr","f1_val_threshold")],
                                   atol=1e-12, rtol=0)
    tp = np.array([(p.positive >= p.threshold).sum(axis=0) for p in pools])
    counts = np.array([len(p.positive) for p in pools])
    # With all positives fixed, even zero false positives cannot exceed this ceiling.
    f1_ceiling = 2 * tp / (counts[:, None] + tp)
    return dict(target_auc=target.tolist(), models=["R4","TDRC"],
                metrics=["AUC","AUPR","F1_validation_threshold","F1_best_test_threshold"],
                true_positives_by_fold=tp.tolist(), zero_fp_mean_f1=f1_ceiling.mean(axis=0).tolist(),
                pool_sizes=[len(p.ids) for p in pools], sample_sizes=[len(p.positive) for p in pools],
                means=means, draws=output)


if __name__ == "__main__":
    targets = {"v20": [.9669, .8973], "v32": [.9181, .8962]}
    write_json(HERE / "evidence/table4-negative-ids.json", {v: analyze(v, np.array(t)) for v,t in targets.items()})
