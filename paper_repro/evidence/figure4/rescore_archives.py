"""Compare archived v3.2 full-coverage Top-1 predictions to the full Figure 4a row."""

from collections import defaultdict
import sys
from pathlib import Path

import numpy as np

from check_harmonic import PANEL

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "paper_repro"))
from research_score import BUNDLE, REF_FOLDS, SEEDS, digest, read_json, read_npz, spld_metrics

sys.path.insert(0, str(REF_FOLDS.parent))
from prior import fit_counts, predict_counts

PUBLISHED = np.array(PANEL["v3.2"]) / 10000


def measure(truth, scores):
    assert scores.shape == truth.shape and np.isfinite(scores).all()
    result = spld_metrics(truth, scores)
    # Verify with integer counts from a single predicted type for each pair.
    order = np.argsort(scores, axis=1)
    hits = truth[np.arange(len(truth)), order[:, -1]].sum()
    n, t = len(truth), truth.sum()
    values = np.array([hits / n, hits / t, 2 * hits / (n + t)])
    np.testing.assert_allclose(values, [result[k] for k in ("precision", "micro_recall", "harmonic")])
    ties = np.count_nonzero((scores == scores.max(axis=1, keepdims=True)).sum(1) > 1)
    return values, ties


def audit():
    manifest = read_json(BUNDLE / "manifest.json")["files"]

    def load_bundle(name):
        path = BUNDLE / name
        assert digest(path) == manifest[path.relative_to(ROOT).as_posix()]
        return read_npz(path)

    meta = load_bundle("v32-labels.npz")
    labels = meta["labels"]
    assert labels.shape == (411, 271, 5) and np.isin(labels, [0, 1]).all()
    all_pairs = np.argwhere(labels.any(2))
    assert len(all_pairs) == 8735 and labels.sum() == 11748
    reference_ids = np.ravel_multi_index(all_pairs.T, labels.shape[:2])
    results = defaultdict(list)

    def check_coverage(parts):
        flat = np.ravel_multi_index(np.concatenate(parts).T, labels.shape[:2])
        np.testing.assert_array_equal(np.sort(flat), reference_ids)

    for seed in SEEDS:
        parts = []
        for fold in range(1, 6):
            data = load_bundle(f"v32-{seed}-{fold}.npz")
            pairs = data["test_pos"]
            assert len(pairs) == 1747
            truth = labels[tuple(pairs.T)]
            parts.append(pairs)
            for method in ("graph", "clean", "simplified", "logistic", "prior", "global", "spld"):
                results["post-review", method, seed].append(measure(truth, data[method + "_test"]))
        check_coverage(parts)

    original = read_json(REF_FOLDS / "results.json")
    assert digest(REF_FOLDS / "results.json") == read_json(REF_FOLDS / "verification.json")["results_sha256"]
    rows = {(r["fold"], r["seed"], r["arm"]): r for r in original["rows"]}
    assert len(rows) == len(original["rows"]) == 30
    model_channels = ("genetics", "epigenetics", "circulation", "target", "tissue")
    labels = labels[..., [meta["channels"].tolist().index(c) for c in model_channels]]
    parts = []
    for fold in range(5):
        pairs = None
        for seed in SEEDS:
            for arm in ("dynamic", "static"):
                path = REF_FOLDS / f"fold{fold}_seed{seed}_{arm}.npz"
                assert digest(path) == rows[fold, seed, arm]["prediction_sha256"]
                data = read_npz(path)
                if pairs is None:
                    pairs = data["pairs"]
                np.testing.assert_array_equal(data["pairs"], pairs)
                truth = labels[tuple(pairs.T)]
                np.testing.assert_array_equal(data["y"], truth)
                assert len(pairs) == 1747
                values, ties = measure(truth, data["logits"])
                original_metrics = rows[fold, seed, arm]["metrics"]
                assert ties == 0
                np.testing.assert_allclose(values[[0, 2]], [original_metrics["any_hit"],
                                                            original_metrics["micro_f1"]], atol=1e-12, rtol=0)
                results["outer-refit", arm, seed].append((values, ties))
        parts.append(pairs)
        # Rebuild every historical frequency control from the outer train complement.
        train = labels.any(2)
        train[tuple(pairs.T)] = False
        counts = fit_counts(np.argwhere(train), labels[train], *train.shape)
        saved = read_npz(REF_FOLDS.parent / "priors" / f"fold{fold}_counts.npz")
        for name in counts:
            np.testing.assert_array_equal(counts[name], saved[name])
        for method, scores in predict_counts(counts, pairs).items():
            results["outer-refit", method, "fixed"].append(measure(truth, scores))
    check_coverage(parts)

    print("archive method seed precision micro_recall fold_F1 max_abs_gap within_0.1 tied_pairs")
    for (archive, method, seed), folds in results.items():
        assert len(folds) == 5
        values, ties = zip(*folds)
        avg = np.mean(values, axis=0)
        gap = np.max(np.abs(avg - PUBLISHED[0]))
        print(archive, method, seed, *(f"{x:.6f}" for x in (*avg, gap)), gap <= .1, sum(ties))
    # Keep this same frequency predictor fixed for every published ablation.
    fixed, _ = zip(*results["outer-refit", "product_laplace1", "fixed"])
    gaps = np.max(np.abs(PUBLISHED - np.mean(fixed, axis=0)), axis=1)
    assert np.all(gaps <= .1)
    print("fixed product prior: six row-wise maximum gaps", *(f"{x:.6f}" for x in gaps))


if __name__ == "__main__":
    audit()
