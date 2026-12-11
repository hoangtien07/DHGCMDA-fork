"""Locate the matched v3.2 AUC gap by test type and positive-pair exposure during fit."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_r4_negative_population import auc_credit
from check_r4_tdrc_v32_axes import DATA, OUT, SOURCE_TYPES
from research_score import digest, read_json, write_json


def summarize_fold(row, saved, labels, previous):
    fold = row["fold"]
    archive = OUT / f"r4-fold{fold}-seed1234.npz"
    path = OUT / f"r4-fold{fold}-population.npy"
    assert digest(archive) == row["split_archive_sha256"]
    assert digest(path) == read_json(path.with_suffix(".json"))["tensor_sha256"]
    tensor = np.load(path)
    with np.load(archive) as z:
        train, val, test, draws = (z[k] for k in ("train", "val", "test", "test_negs"))
    fit = np.zeros_like(labels)
    fit[tuple(train.T)] = True
    assert not fit[tuple(test.T)].any() and not fit[tuple(val.T)].any()
    assert labels[tuple(test.T)].all() and not labels[tuple(draws.reshape(-1, 3).T)].any()
    # Every seen test pair therefore has a different positive channel in fit.
    seen = fit.any(axis=2)
    test_seen = seen[tuple(test[:, :2].T)]
    negative_seen = np.array([seen[tuple(ids[:, :2].T)] for ids in draws])
    assert len(draws) == 10 and draws.shape[1] == len(test)
    shape = (len(SOURCE_TYPES), 2, 2)  # type, positive pair seen, negative pair seen
    mass, r4, tdrc = np.zeros((3, *shape))
    positive_counts = np.zeros(shape[:2], dtype=int)
    neg_r4 = tensor[tuple(draws.transpose(2, 0, 1))]
    neg_tdrc = saved[f"fold{fold}_neg"]
    positive = (tensor[tuple(test.T)], saved[f"fold{fold}_pos"])
    assert neg_r4.shape == neg_tdrc.shape == negative_seen.shape
    for kind, pos_seen in np.ndindex(shape[:2]):
        subset = (test[:, 2] == kind) & (test_seen == pos_seen)
        n = int(subset.sum())
        positive_counts[kind, pos_seen] = n
        if not n:
            continue
        for j, status in enumerate(negative_seen):
            # auc_credit returns one value per negative, averaged over subgroup positives.
            weight = n / (len(test) * len(status) * len(draws))
            mass[kind, pos_seen] += weight * np.bincount(status, minlength=2)
            for pos, neg, result in zip(positive, (neg_r4[j], neg_tdrc[j]), (r4, tdrc), strict=True):
                credit = auc_credit(pos[subset], neg)
                result[kind, pos_seen] += weight * np.bincount(status, weights=credit, minlength=2)
    np.testing.assert_allclose(mass.sum(), 1, atol=1e-12, rtol=0)
    truth = np.repeat([1, 0], len(test))
    for pos, neg, scores, name in zip(positive, (neg_r4, neg_tdrc), (r4, tdrc), ("r4","tdrc"), strict=True):
        direct = np.mean([roc_auc_score(truth, np.r_[pos, b]) for b in neg])
        np.testing.assert_allclose([direct, scores.sum()], row["scores"][name]["balanced_draw_mean"]["auc"],
                                   atol=1e-12, rtol=0)
    np.testing.assert_allclose((r4-tdrc).sum(axis=(1, 2)), np.sum(previous, axis=1), atol=1e-12, rtol=0)
    return dict(fold=fold, positive_counts=positive_counts.tolist(),
                negative_draw_counts=np.bincount(negative_seen.ravel(), minlength=2).tolist(),
                mass=mass.tolist(), r4=r4.tolist(), tdrc=tdrc.tolist())


def run():
    ref = read_json(OUT / "tdrc-r4-fit.json")
    by_type = read_json(OUT / "matched-auc-by-type.json")
    path = OUT / "tdrc-r4-fit-scores.npz"
    assert digest(DATA) == ref["input_sha256"] and digest(path) == ref["score_archive_sha256"]
    with np.load(DATA) as data:
        labels = data["Y"].astype(bool)
    with np.load(path) as saved:
        rows = [summarize_fold(row, saved, labels, previous)
                for row, previous in zip(ref["folds"], by_type["differences_by_fold"], strict=True)]
    counts = np.sum([r["positive_counts"] for r in rows], axis=0)
    np.testing.assert_array_equal(counts.sum(axis=1), labels.sum(axis=(0, 1)))
    means = {key: np.mean([r[key] for r in rows], axis=0).tolist() for key in ("mass", "r4", "tdrc")}
    return dict(types=list(SOURCE_TYPES), axes=["test positive type", "positive pair seen in fit (0/1)",
                                                "negative pair seen in fit (0/1)"],
                measure="mass and AUC contributions, weighted by number of comparisons within each draw; "
                        "equal weight per draw and fold. Conditional AUC = sum(contributions)/sum(mass).",
                score_archive_sha256=ref["score_archive_sha256"], test_positives=counts.tolist(),
                mean=means, folds=rows)


if __name__ == "__main__":
    write_json(OUT / "matched-auc-fit-pairs.json", run())
