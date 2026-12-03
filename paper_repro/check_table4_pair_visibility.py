"""Decompose archived R4 triplet predictions by pair presence in positive fit IDs."""
import json

import numpy as np
from sklearn.metrics import auc, precision_recall_curve

from r4_score_audit import verify_replay
from research_score import HERE, digest, mean, read_json


def wins(pos, neg):
    """Number of winning comparisons, with half credit for ties."""
    ordered = np.sort(neg)
    return (np.searchsorted(ordered, pos, "left").sum()
            + np.searchsorted(ordered, pos, "right").sum()) / 2


def unseen_metrics(pos, neg, threshold):
    # Each class receives the same total weight, as in the full 1:1 test draw.
    assert len(pos) and len(neg)
    y = np.repeat([True, False], [len(pos), len(neg)])
    score = np.r_[pos, neg]
    weights = np.where(y, 1., len(pos) / len(neg))
    precision, recall, _ = precision_recall_curve(y, score, sample_weight=weights)
    tpr = np.mean(pos >= threshold)
    fpr = np.mean(neg >= threshold)
    return dict(aupr=auc(recall, precision), auc=wins(pos, neg) / (len(pos) * len(neg)),
                f1_val_threshold=2 * tpr / (1 + tpr + fpr))


def audit(version, dataset):
    path = HERE.parent / "faithful_repro/data" / f"{dataset}.npz"
    input_hash = digest(path)
    with np.load(path) as source:
        labels = source["Y"].astype(bool)
    coverage = np.zeros(labels.shape, dtype=int)
    # Row = positive pair unseen/seen, column = sampled unknown pair unseen/seen.
    mass = np.zeros((2, 2))
    contribution = np.zeros((2, 2))
    full, unseen, folds = [], [], []
    for fold in range(5):
        points = HERE / f"evidence/table4-{version}/r4-fold{fold}-seed1234.npz"
        meta = read_json(points.with_suffix(".json"))
        assert input_hash == meta["input_sha256"] and digest(points) == meta["scores_sha256"]
        with np.load(points) as a:
            reference = verify_replay(fold, a, meta, labels)
            full.append({k: reference[k] for k in ("aupr", "auc", "f1_val_threshold")})
            fit_pairs = np.zeros(labels.shape[:2], dtype=bool)
            fit_pairs[tuple(a["train"][:, :2].T)] = True
            test = a["test"]
            np.add.at(coverage, tuple(test.T), 1)
            p_seen = fit_pairs[tuple(test[:, :2].T)]
            n = len(test)
            scores = a["test_scores"][1:]
            assert scores.shape == (10, 2 * n)
            assert (scores[:, :n] == scores[0, :n]).all()
            pos_groups = [scores[0, :n][~p_seen], scores[0, :n][p_seen]]
            seen_counts = []
            for i, (row, neg_ids) in enumerate(zip(scores, a["test_negs"], strict=True), 1):
                n_seen = fit_pairs[tuple(neg_ids[:, :2].T)]
                seen_counts.append(int(n_seen.sum()))
                neg_groups = [row[n:][~n_seen], row[n:][n_seen]]
                unseen.append(unseen_metrics(pos_groups[0], neg_groups[0], meta["val_threshold"]))
                cell_mass = np.outer(list(map(len, pos_groups)), list(map(len, neg_groups))) / n**2
                cell_auc = np.array([[wins(p, q) for q in neg_groups] for p in pos_groups]) / n**2
                np.testing.assert_allclose(cell_auc.sum(), meta["test_draws"][i]["auc"], rtol=0, atol=1e-12)
                mass += cell_mass
                contribution += cell_auc
            folds.append(dict(fold=fold, test_positives=n, seen_positives=int(p_seen.sum()),
                              seen_unknown_counts=seen_counts))
    np.testing.assert_array_equal(coverage, labels)
    full = mean(full)
    mass /= len(unseen)
    contribution /= len(unseen)
    np.testing.assert_allclose([mass.sum(), contribution.sum()], [1, full["auc"]], rtol=0, atol=1e-12)
    return dict(full=full, unseen_1to1=mean(unseen), folds=folds,
                cell_weight=mass.tolist(), cell_auc_contribution=contribution.tolist(),
                conditional_auc=(contribution / mass).tolist())


if __name__ == "__main__":
    results = {v: audit(v, d) for v, d in (("v20", "v2.0"), ("v32", "v3.2_ref_MDAv3.2-3"))}
    print(json.dumps(results, indent=2, allow_nan=False))
