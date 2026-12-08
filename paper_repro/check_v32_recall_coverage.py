"""Minimum test-pair deletions for a scalar five-type Top-1 recall lower bound."""
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "paper_repro/evidence/table3-v32"
SCALE = 10**12
TARGET = np.array([0.7915, 0.9421, 0.8600])
TOL = 0.10005


def deletion_curve(hits, totals):
    """Maximum sum of recall terms at each deletion count, rounding each term down."""
    best = np.array([0], dtype=np.int64)
    parents = []
    for h, n in zip(hits, totals):
        assert 0 < h <= n
        deletions = np.arange(n-h+1)
        terms = (int(h)*SCALE) // (n-deletions)
        updated = np.full(len(best)+n-h, -1, dtype=np.int64)
        take = np.zeros_like(updated)
        for d, term in enumerate(terms):
            section = slice(d, d+len(best))
            gain = best + term
            better = gain > updated[section]
            take[section][better] = d
            np.maximum(updated[section], gain, out=updated[section])
        parents.append(take)
        best = updated
    assert np.all(np.diff(best) >= 0)
    return best, parents


def decode(parents, count):
    chosen = []
    for row in reversed(parents):
        d = int(row[count])
        chosen.append(d)
        count -= d
    assert count == 0
    return np.array(chosen[::-1])


def crossing(hits, totals, missing_terms, target, curve):
    best, parents = curve
    h, n = hits.ravel(), totals.ravel()
    terms = len(h) + missing_terms
    goal = Fraction(target) * terms
    scaled = (goal-missing_terms)*SCALE
    d = int(np.searchsorted(best, -(-scaled.numerator // scaled.denominator)))
    drops = decode(parents, d)
    value = (sum(Fraction(int(a), int(b)) for a, b in zip(h, n-drops)) + missing_terms)/terms
    # Lost precision < 1/SCALE per observed term. Certify D-1 is insufficient.
    previous_upper = None
    if d:
        previous_upper = Fraction(int(best[d-1])+len(h)+missing_terms*SCALE, terms*SCALE)
        assert previous_upper < Fraction(target)
    assert Fraction(target) <= value
    return {"minimum_dropped": d, "previous_count_upper": float(previous_upper) if d else None,
            "attained": float(value), "drop_counts": drops.reshape(hits.shape).tolist()}


def score(hits, kept):
    p = hits.sum(axis=1)/kept.sum(axis=1)
    r = (hits/kept).mean(axis=1)
    return np.array([p.mean(), r.mean(), np.mean(2*p*r/(p+r))])


def joint_example(hits, totals, candidates):
    # These selections use test truth. Minimize deletions over the tried witnesses only.
    best = None
    def consider(drops):
        nonlocal best
        prf = score(hits, totals-drops)
        count = int(drops.sum())
        if max(abs(prf-TARGET)) <= TOL and (best is None or count < best["dropped"]):
            best = {"dropped": count, "prf": prf.tolist(), "drop_counts": drops.tolist()}

    for initial in candidates:
        # Remove a fraction of the remaining errors equally within each fold and class.
        remaining = totals-hits-initial
        for permille in range(1001):
            consider(initial + (remaining*permille + 500)//1000)
    return best


def analyse(paths, labels):
    hits, totals, free_errors, ids = [], [], [], []
    multilabel_count = 0
    for path, digest in paths.items():
        file = ROOT/path
        assert hashlib.sha256(file.read_bytes()).hexdigest() == digest
        with np.load(file) as z:
            y, scores = z["truth_pos"], z["score_pos"]
            pairs = z["test_pos"]
            ids.extend(map(tuple, pairs.tolist()))
        assert scores.shape == (1571, 6) and np.isfinite(scores).all()
        assert np.array_equal(np.unique(y), np.arange(1, 6))
        y = y.astype(int)
        original = labels[tuple(pairs.T)]
        assert original[np.arange(len(y)), y-1].all()
        ambiguous = original.sum(axis=1) > 1
        multilabel_count += int(ambiguous.sum())
        right = y == scores[:, 1:].argmax(axis=1)+1
        totals.append(np.bincount(y, minlength=6)[1:])
        hits.append(np.bincount(y[right], minlength=6)[1:])
        free_errors.append(np.bincount(y[ambiguous & ~right], minlength=6)[1:])
    assert len(set(ids)) == len(ids)
    h, n = np.array(hits), np.array(totals)
    missing = 5-len(h)
    curve = deletion_curve(h.ravel(), n.ravel())
    r_bounds = {edge: crossing(h, n, 5*missing, edge, curve) for edge in ("0.84205", "0.94205")}
    per_fold_h, per_fold_n = h.sum(axis=1), n.sum(axis=1)
    p_bound = crossing(per_fold_h, per_fold_n, missing, "0.69145",
                       deletion_curve(per_fold_h, per_fold_n))
    result = {"sources": paths, "hits": h.tolist(), "support": n.tolist(),
              "recall_lower_edges": r_bounds, "precision_tolerance_lower_edge": p_bound}
    # When omissions of multilabel pairs are free, keep all hits and drop all multilabel errors.
    reduced = n - np.array(free_errors)
    reduced_curve = deletion_curve(h.ravel(), reduced.ravel())
    result["allow_free_multilabel_exclusions"] = {
        "multilabel_pairs": multilabel_count, "multilabel_errors_removed": np.array(free_errors).tolist(),
        "five_fold_recall_upper_retaining_all_singletons": ((h/reduced).sum()+5*missing)/25,
        "additional_singleton_deletions": {
            edge: crossing(h, reduced, 5*missing, edge, reduced_curve) for edge in r_bounds}}
    if missing == 0:
        # For the precision-optimal per-fold sizes, choose which errors to drop by recall.
        drops = np.array([decode(deletion_curve(a, b)[1], d)
                          for a, b, d in zip(h, n, p_bound["drop_counts"])])
        result["joint_tolerance_witness"] = joint_example(
            h, n, [np.zeros_like(n), np.array(r_bounds["0.84205"]["drop_counts"]), drops])
    return result


if __name__ == "__main__":
    sources = json.loads((EVIDENCE/"conditional-top1.json").read_text())["runs"]
    label_path = EVIDENCE.parent/"post-review/v32-labels.npz"
    digest = hashlib.sha256(label_path.read_bytes()).hexdigest()
    expected = json.loads((EVIDENCE/"scalar-joint.json").read_text())["sources"]
    assert digest == expected[label_path.relative_to(ROOT).as_posix()]
    with np.load(label_path) as data:
        labels = data["labels"]
    report = {name: analyse(run["sources"], labels) for name, run in sources.items()}
    (EVIDENCE/"recall-coverage.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())
