"""Bound Figure 4a v3.2 with SPLD precision and micro-recall on two fixed splits."""

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import numpy as np

from check_harmonic import LABELS, PANEL


EVIDENCE = Path(__file__).resolve().parents[1]
HALF_DIGIT = Fraction(1, 20000)


def fold_metrics(hits, pairs, totals):
    # The third coordinate is the fold harmonic F1 extension, not SPLD's third output.
    return tuple(sum(Fraction(m * h, d) for h, d in zip(hits, denoms)) / len(hits)
                 for m, denoms in ((1, pairs), (1, totals),
                                   (2, [n + t for n, t in zip(pairs, totals)])))


def denominators(strata):
    pairs = [sum(row) for row in strata]
    totals = [sum(k * n for k, n in enumerate(row, 1)) for row in strata]
    return pairs, totals


def upper_envelope(pairs, totals, forced):
    assert len(pairs) == 5 and len(set(pairs)) == 1
    hits = forced.copy()
    p, r, _ = fold_metrics(hits, pairs, totals)
    step = Fraction(1, sum(pairs))
    yield p, r, tuple(hits)
    # At fixed total hits, a hit earns most recall in the fold with fewest true labels.
    for i in sorted(range(5), key=totals.__getitem__):
        for _ in range(pairs[i] - hits[i]):
            hits[i] += 1
            p += step
            r += Fraction(1, 5 * totals[i])
            yield p, r, tuple(hits)


def run():
    path = EVIDENCE / "post-review/v32-labels.npz"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "dada337c617bcff16cf67b57034e1d5688c3b09591e7d6fb6b01e5c2c75d7a25")
    with np.load(path) as archive:
        truth = archive["labels"]
    assert truth.shape == (411, 271, 5) and np.isin(truth, [0, 1]).all()
    ids = np.argwhere(truth.any(2))
    np.random.RandomState(0).shuffle(ids)
    fold_ids = np.split(ids, 5)
    multiplicity = truth.sum(2, dtype=int)
    splits = {"SPLD seed 0": [np.bincount(multiplicity[tuple(a.T)], minlength=6)[1:].tolist()
                              for a in fold_ids]}
    saved = json.loads((EVIDENCE / "table3-v20-coverage/scorers.json").read_text())
    for model, folds in saved["archived_v32_counts"].items():
        strata = [[n for n, _ in f["pairs_hits_by_label_count"]] for f in folds]
        hits = [sum(h for _, h in f["pairs_hits_by_label_count"]) for f in folds]
        assert splits.setdefault("K*/T* seed 1234", strata) == strata
        metrics = fold_metrics(hits, *denominators(strata))
        print(model, "observed P/R/harmonic F1", *(f"{float(x):.6f}" for x in metrics))

    rows = [tuple(Fraction(x, 10000) for x in row) for row in PANEL["v3.2"]]
    ratios = [((p-HALF_DIGIT)/(r+HALF_DIGIT), (p+HALF_DIGIT)/(r-HALF_DIGIT))
              for p, r, _ in rows]
    # A single pooled mask requires one common T/N over every hit count.
    assert max(lo for lo, _ in ratios) > min(hi for _, hi in ratios)
    for name, (lo, hi) in zip(LABELS, ratios, strict=True):
        print(name, "pooled T/N interval", f"{float(lo):.8f}", f"{float(hi):.8f}")

    for split, strata in splits.items():
        pairs, totals = denominators(strata)
        # Only pairs with all five labels force a hit regardless of the predicted type.
        envelope = list(upper_envelope(pairs, totals, [row[-1] for row in strata]))
        print(split, "pairs", pairs, "labels", totals)
        for name, target in zip(LABELS, rows, strict=True):
            p, r, _ = target
            error, hits = min((max(abs(px-p), r-rmax), h) for px, rmax, h in envelope)
            witness = fold_metrics(hits, pairs, totals)
            # A lower bound for two metrics plus an attainable witness for all three
            # certifies the exact minimax error for this target and scoring convention.
            assert max(abs(a-b) for a, b in zip(witness, target)) == error
            assert HALF_DIGIT < error < Fraction(1, 10)
            print(name, "minimax", f"{float(error):.8f}", "hits", hits,
                  "P/R/F1", *(f"{float(x):.6f}" for x in witness))


if __name__ == "__main__":
    run()
