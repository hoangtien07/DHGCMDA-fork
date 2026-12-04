"""Locate Top-1 misses and bound recall using the archived score ordering."""

from pathlib import Path
from fractions import Fraction
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "paper_repro"))
from research_score import BUNDLE, SEEDS, digest, read_json, read_npz, write_json

manifest = read_json(BUNDLE / "manifest.json")["files"]
reference = read_json(HERE / "recall-decision.json")


def archived(name):
    path = BUNDLE / name
    assert digest(path) == manifest[path.relative_to(ROOT).as_posix()]
    return read_npz(path)


labels = archived("v32-labels.npz")
truth = labels["labels"].astype(bool)
channels = labels["channels"].tolist()
assert channels == reference["channels"]
width = len(channels)
expected_pairs = truth.any(axis=2)
miss_seeds = np.zeros(expected_pairs.shape, dtype=int)
loss_by_confusion = np.zeros((width, width))
rank_counts = np.zeros(width, dtype=int)
ceilings = []
folds = {}
ceiling_rows = {}
for seed in SEEDS:
    seen = np.zeros(expected_pairs.shape, dtype=int)
    for fold in range(1, 6):
        key = f"v32-{seed}-{fold}"
        data = archived(key + ".npz")
        pairs = data["test_pos"]
        assert np.issubdtype(pairs.dtype, np.integer) and pairs.ndim == 2 and pairs.shape[1] == 2
        assert (pairs >= 0).all() and (pairs < truth.shape[:2]).all()
        ids = tuple(pairs.T)
        y = truth[ids]
        score = data["graph_test"]
        assert score.shape == y.shape and np.isfinite(score).all()
        assert y.any(1).all() and y.any(0).all()
        np.add.at(seen, ids, 1)
        order = np.argsort(-score, axis=1, kind="stable")
        ranked_truth = np.take_along_axis(y, order, axis=1)
        rank = ranked_truth.argmax(1)
        missed = rank > 0
        np.add.at(miss_seeds, ids, missed)
        counts = np.bincount(rank, minlength=width)
        rank_counts += counts

        # Exactly one call per pair. With test labels, choose the most
        # valuable true label among the first k candidates, if any.
        credit = y / (width * y.sum(0))
        ranked_credit = np.take_along_axis(credit, order, axis=1)
        ceiling = np.maximum.accumulate(ranked_credit, axis=1).sum(0)
        ceilings.append(ceiling)
        # Label-only optimum: one correct call earns 1/(width * support[class]).
        support = y.sum(0)
        calls = np.where(y, support, len(y) + 1).argmin(axis=1)
        assert y[np.arange(len(y)), calls].all()
        tp = np.bincount(calls, minlength=width)
        optimum = sum(Fraction(int(n), int(s)) for n, s in zip(tp, support)) / width
        np.testing.assert_allclose(float(optimum), ceiling[-1], atol=1e-10, rtol=0)
        ceiling_rows[key] = dict(pairs=len(y), support=support.tolist(), oracle_tp=tp.tolist(),
                                 label_only=float(optimum), ranked=float(ceiling[-1]))
        best = credit.argmax(1)
        matrix = np.zeros((width, width))
        np.add.at(matrix, (best[missed], order[missed, 0]), credit.max(1)[missed])
        loss_by_confusion += matrix
        old = reference["folds"][key]
        np.testing.assert_allclose(ceiling[[0, -1]], [old["metrics"][rule]["recall"]
                                   for rule in ("argmax", "oracle")], rtol=0, atol=1e-12)
        np.testing.assert_allclose(matrix.sum(1), old["argmax"]["miss_by_oracle_class"],
                                   rtol=0, atol=1e-12)
        assert missed.sum() == old["argmax"]["lost_cases"]
        folds[key] = dict(first_true_rank_counts=counts.tolist(),
                          shortlist_oracle_recall=ceiling.tolist())
    np.testing.assert_array_equal(seen, expected_pairs)

persistence = np.bincount(miss_seeds[expected_pairs], minlength=len(SEEDS) + 1)
assert persistence @ np.arange(len(persistence)) == rank_counts[1:].sum()
if sys.argv[1:] == ["--verify-ceiling"]:
    report = dict(channels=channels, folds=ceiling_rows,
                  mean_recall=float(np.mean([r["label_only"] for r in ceiling_rows.values()])))
    assert report["mean_recall"] < .9421 - .1
    expected = read_json(HERE / "ceiling.json")
    assert report["channels"] == expected["channels"] and report["folds"].keys() == expected["folds"].keys()
    for key, row in ceiling_rows.items():
        for field in ("pairs", "support", "oracle_tp"):
            assert row[field] == expected["folds"][key][field]
        for field in ("label_only", "ranked"):
            np.testing.assert_allclose(row[field], expected["folds"][key][field], rtol=0, atol=1e-10)
    np.testing.assert_allclose(report["mean_recall"], expected["mean_recall"], rtol=0, atol=1e-10)
    print(json.dumps(report, indent=2))
    sys.exit(0)
write_json(HERE / "rank-errors.json", dict(
    channels=channels, folds=folds, first_true_rank_counts=rank_counts.tolist(),
    unique_pairs_by_number_of_seeds_missed=persistence.tolist(),
    shortlist_oracle_recall=np.mean(ceilings, axis=0).tolist(),
    miss_recall_loss_by_oracle_row_predicted_column=(loss_by_confusion / len(folds)).tolist(),
))
