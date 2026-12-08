"""Audit an existence-score cutoff before five-type Top-1 on saved HMDD v3.2 folds."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "paper_repro/evidence"
TARGET = np.array([0.7915, 0.9421, 0.8600])
TOL = 0.10005  # 0.1 absolute tolerance and half a unit of the printed fourth decimal


class Fold:
    def __init__(self, path, expected_hash):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash
        with np.load(path) as data:
            self.ids = data["test_pos"]
            self.truth = data["truth_pos"]
            scores = data["score_pos"]
        assert scores.shape == (1571, 6) and np.isfinite(scores).all()
        assert np.array_equal(np.unique(self.truth), np.arange(1, 6))
        self.gate = scores[:, 0].astype(float)
        self.correct = scores[:, 1:].argmax(axis=1) + 1 == self.truth
        order = np.argsort(-self.gate, kind="stable")
        self.sorted_gate = self.gate[order]
        # Index zero is the empty prefix. Never use a prefix that splits a tied score.
        self.ends = np.flatnonzero(np.r_[np.diff(self.sorted_gate) != 0, True]) + 1
        present = self.truth[order, None] == np.arange(1, 6)
        self.support = np.vstack([np.zeros(5, int), present.cumsum(axis=0)])
        hits = np.vstack([np.zeros(5, int), (present * self.correct[order, None]).cumsum(axis=0)])
        with np.errstate(invalid="ignore"):
            p = hits.sum(axis=1) / self.support.sum(axis=1)
            r = np.nansum(hits / self.support, axis=1) / (self.support > 0).sum(axis=1)
            f = np.divide(2*p*r, p+r, out=np.zeros_like(r), where=p+r != 0)
        self.metrics = np.column_stack([p, r, f])

    def counts(self, thresholds):
        return np.searchsorted(-self.sorted_gate, -thresholds, side="right")

    def check(self, k):
        mask = self.gate >= self.sorted_gate[k-1]
        assert k > 0 and mask.sum() == k
        y, hit = self.truth[mask], self.correct[mask]
        p = hit.mean()
        r = np.mean([hit[y == label].mean() for label in np.unique(y)])
        np.testing.assert_allclose(self.metrics[k], [p, r, 2*p*r/(p+r) if p+r else 0],
                                   rtol=0, atol=1e-14)


def snapshot(folds, counts):
    for fold, k in zip(folds, counts):
        fold.check(k)
    return {"retained": counts.tolist(),
            "class_support": [f.support[k].tolist() for f, k in zip(folds, counts)],
            "mean_prf": np.mean([f.metrics[k] for f, k in zip(folds, counts)], axis=0).tolist()}


def joint_witness(folds, choices, tolerance):
    """Look for one threshold per fold. Prune only by necessary marginal upper bounds."""
    upper = np.array([f.metrics[c].max(axis=0) for f, c in zip(folds, choices)])
    lower_sum = (TARGET - tolerance) * len(folds)
    choices = [c[np.all(f.metrics[c] + upper.sum(axis=0) - hi >= lower_sum - 1e-12, axis=1)]
               for f, c, hi in zip(folds, choices, upper)]
    if any(len(c) == 0 for c in choices):
        return {"feasible": False, "reason": "marginal upper bound"}
    groups = np.repeat(np.arange(len(folds)), [len(c) for c in choices])
    scores = np.vstack([f.metrics[c] for f, c in zip(folds, choices)])
    a = np.vstack([np.eye(len(folds))[groups].T, scores.T])
    constraints = LinearConstraint(a, np.r_[np.ones(len(folds)), lower_sum],
                                   np.r_[np.ones(len(folds)), (TARGET+tolerance)*len(folds)])
    # Prefer a witness retaining as many pairs as possible.
    cost = -np.concatenate(choices).astype(float)
    result = milp(cost, integrality=np.ones(len(cost)), bounds=Bounds(0, 1), constraints=constraints)
    if result.status == 2:
        return {"feasible": False, "reason": "integer feasibility"}
    assert result.success, result.message
    counts = np.array([c[result.x[groups == i].argmax()] for i, c in enumerate(choices)])
    observed = snapshot(folds, counts)
    assert np.all(np.abs(observed["mean_prf"] - TARGET) <= tolerance + 1e-12)
    return {"feasible": True, **observed}


def analyse(folds, require_all):
    thresholds = np.unique(np.concatenate([f.gate for f in folds]))
    counts = np.array([f.counts(thresholds) for f in folds])
    eligible = np.all(counts > 0, axis=0)
    choices = []
    for fold, k in zip(folds, counts):
        ends = fold.ends
        if require_all:
            eligible &= (fold.support[k] > 0).all(axis=1)
            ends = ends[(fold.support[ends] > 0).all(axis=1)]
        choices.append(ends)
    ks = counts[:, eligible]
    mean = np.mean([f.metrics[k] for f, k in zip(folds, ks)], axis=0)
    distance = np.max(np.abs(mean - TARGET), axis=1)
    i = distance.argmin()  # thresholds ascending: first tie retains most pairs
    best = snapshot(folds, ks[:, i])
    best["threshold"] = float(thresholds[eligible][i])
    peaks = np.array([c[np.argmax(f.metrics[c, 1])] for f, c in zip(folds, choices)])
    peak = snapshot(folds, peaks)
    remaining = 5 - len(folds)
    ceilings = []
    for fold, ends in zip(folds, choices):
        # For each possible minimum coverage, best recall among thresholds retaining at least it.
        suffix_max = np.maximum.accumulate(fold.metrics[ends[::-1], 1])[::-1]
        ceilings.append(suffix_max[np.searchsorted(ends, np.arange(1, len(fold.gate)+1))])
    upper = (np.sum(ceilings, axis=0) + remaining) / 5
    floors = np.flatnonzero(upper >= TARGET[1] - TOL)
    report = {"best_common_on_observed_folds": best,
              "max_common_recall_on_observed_folds": float(mean[:, 1].max()),
              "per_fold_threshold_max_recall": peak,
              "five_fold_recall_upper": float(upper[0]),
              "largest_min_retained_per_observed_fold_compatible_with_recall": int(floors[-1]+1) if floors.size else None}
    if not remaining:
        report["common_within_tolerance"] = bool(distance.min() <= TOL)
        report["separate_within_tolerance"] = joint_witness(folds, choices, TOL)
        report["separate_within_printed_cells"] = joint_witness(folds, choices, 0.00005)
    return report


def main():
    known = json.loads((EVIDENCE / "table3-v32/scalar-joint.json").read_text())["sources"]
    output = {"target_prf": TARGET.tolist(), "absolute_tolerance_with_rounding": TOL, "runs": {}}
    for dataset in ("archived", "regenerated"):
        keys = []
        for name in ("K_star", "T_star"):
            if dataset == "archived":
                folder = EVIDENCE / f"cpu-plan/v32-{name}-1234-cpu"
                files = sorted(folder.glob("fold_?.npz"))
                hashes = [known[p.relative_to(ROOT).as_posix()] for p in files]
            else:
                folder = EVIDENCE / "v32-source-order-native"
                if name == "T_star":
                    folder = folder / name
                rows = json.loads((folder / "summary.json").read_text())["folds"]
                files = [folder / f"fold{row['fold']}.npz" for row in rows]
                hashes = [row["prediction_sha256"] for row in rows]
            folds = [Fold(p, h) for p, h in zip(files, hashes)]
            assert len(folds) == (5 if dataset == "archived" else 2)
            ids = np.vstack([f.ids for f in folds])
            assert len(np.unique(ids, axis=0)) == len(ids)
            keys.append(np.column_stack([ids, np.concatenate([f.truth for f in folds])]))
            output["runs"][f"{dataset}_{name}"] = {
                "sources": dict(zip([p.relative_to(ROOT).as_posix() for p in files], hashes)),
                "unfiltered": snapshot(folds, np.array([len(f.gate) for f in folds])),
                "at_half": snapshot(folds, np.array([f.counts(0.5) for f in folds])),
                "all_five": analyse(folds, True), "present_only": analyse(folds, False)}
        np.testing.assert_array_equal(*keys)
    path = EVIDENCE / "table3-v32/conditional-top1.json"
    path.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
