"""Sensitivity of the masked fork CL contrast to the shared scalar test labels."""
import itertools
import json
from fractions import Fraction as F

import numpy as np

from check_harmonic import LABELS, PANEL
from replay_v20_fork_anchor import OUT, ROOT, expanded_ids


def metrics(calls, refs):
    """One scalar call per pair, one or more rows of possible reference labels."""
    correct = refs == calls
    p = correct.mean(axis=1)
    r = np.mean([(correct & (refs == c)).sum(axis=1) / (refs == c).sum(axis=1)
                 for c in range(4)], axis=0)
    return np.stack([p, r, 2*p*r/(p+r)], axis=1)


def intervals(truth, credit):
    """Sharp P bounds; outer R bounds by relaxing consistency across classes."""
    n = len(truth)
    p = [F(int(np.where(truth, credit, 9).min(1).sum()), n),
         F(int(np.where(truth, credit, -9).max(1).sum()), n)]
    r = [F(0), F(0)]
    for c in range(4):
        fixed = truth[:, c] & (truth.sum(1) == 1)
        count, hits = int(fixed.sum()), int(credit[fixed, c].sum())
        assert count > 0
        optional = sorted(credit[truth[:, c] & ~fixed, c].tolist())
        for side, (values, extreme) in enumerate(((optional, min), (optional[::-1], max))):
            sums = itertools.accumulate(values, initial=hits)
            r[side] += extreme(F(total, count+i) for i, total in enumerate(sums))/4
    return p, r


def f1_delta_bounds(full, off, delta):
    # Bound the two partial derivatives of H along the segment between the arms.
    p0, p1 = min(full[0][0], off[0][0]), max(full[0][1], off[0][1])
    r0, r1 = min(full[1][0], off[1][0]), max(full[1][1], off[1][1])
    dp = [2*(r0/(p1+r0))**2, 2*(r1/(p0+r1))**2]
    dr = [2*(p0/(r1+p0))**2, 2*(p1/(r0+p1))**2]
    p_terms = [a*b for a,b in itertools.product(dp, delta[0])]
    r_terms = [a*b for a,b in itertools.product(dr, delta[1])]
    return [min(p_terms)+min(r_terms), max(p_terms)+max(r_terms)]


def main():
    rows = np.loadtxt(ROOT/"v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv",
                      delimiter=",", dtype=int)-1
    truth = np.zeros((495,383,4), bool)
    truth[tuple(rows.T)] = True
    with np.load(ROOT/"faithful_repro/data/v2.0.npz") as ds:
        np.testing.assert_array_equal(truth, ds["Y"])
    bitmask = truth @ (2**np.arange(4))
    patterns = np.unique(bitmask[bitmask > 0])
    # Each distinct label set gets one common choice across every fold and both arms.
    choices = [np.flatnonzero(mask & (2**np.arange(4))) for mask in patterns]
    mappings = np.array(list(itertools.product(*choices)))
    orders = set()
    for order in itertools.permutations(range(4)):
        orders.add(tuple(next(c for c in order if c in options) for options in choices))
    priority = np.array([tuple(m) in orders for m in mappings])
    reference = json.loads((OUT/"cl-expanded-five-folds.json").read_bytes())
    exact_p, outer_r, outer_f = [], [], []
    all_deltas, witness, details = [], [], []
    with np.load(OUT/"fork-splits.npz") as splits:
        for k in range(1, 6):
            _, test = expanded_ids(splits, k)
            ix = tuple(test.T)
            t = truth[ix]
            refs = mappings[:, np.searchsorted(patterns, bitmask[ix])]
            calls = []
            for arm, infix in (("full",""), ("no_cl","-no-cl")):
                with np.load(OUT/f"fork-fit-only{infix}-seed1234-1498-fold{k}.npz") as z:
                    np.testing.assert_array_equal(z["test"], test)
                    scores = z["scores"][:,1:5]
                    pred = scores.argmax(1)
                    calls.append(pred)
                    default = z["labels"].astype(int)-1
                    assert t[np.arange(len(t)), default].all()
                    np.testing.assert_allclose(metrics(pred, default[None,:])[0], reference["folds"][k-1]["all"][arm]["prf"])
            full, off = [np.eye(4, dtype=int)[pred] for pred in calls]
            delta = off-full
            p, r = intervals(t, delta)
            f = f1_delta_bounds(intervals(t, full), intervals(t, off), (p, r))
            all_deltas.append(metrics(calls[1], refs) - metrics(calls[0], refs))
            # Attain minimum precision difference, breaking ties by lowest class code.
            adversarial = np.where(t, delta, 9).argmin(1)
            w = metrics(calls[1], adversarial[None,:])[0] - metrics(calls[0], adversarial[None,:])[0]
            np.testing.assert_allclose(w[0], float(p[0]), atol=1e-14, rtol=0)
            exact_p.append(p)
            outer_r.append(r)
            outer_f.append(f)
            witness.append(w)
            details.append(dict(fold=k, single=int((t.sum(1)==1).sum()),
                                multi=int((t.sum(1)>1).sum()), hit_delta_minmax=[int(x*len(t)) for x in p]))
    measured = np.mean(all_deltas, axis=0)
    def summary(values):
        return dict(rules=len(values), min_prf=values.min(0).tolist(), max_prf=values.max(0).tolist(),
                    with_negative_f1=int((values[:,2]<0).sum()))
    def average_bounds(folds):
        return [sum(side)/len(folds) for side in zip(*folds)]
    paper = np.subtract(PANEL["v2.0"][LABELS.index("w/o CL")], PANEL["v2.0"][0]).tolist()
    bounds = [average_bounds(folds) for folds in (exact_p, outer_r, outer_f)]
    for j, (lo, hi) in enumerate(bounds):
        assert float(lo)-1e-12 <= measured[:,j].min() <= measured[:,j].max() <= float(hi)+1e-12
    report = dict(folds=details, priority_orders=summary(measured[priority]), common_label_set_rules=summary(measured),
                  unrestricted_delta_prf_bounds=[[float(v) for v in interval] for interval in bounds],
                  unrestricted_delta_prf_exact_fractions=[[str(v) for v in interval] for interval in bounds],
                  min_precision_witness_delta_prf=np.mean(witness, axis=0).tolist(),
                  paper_delta_prf=[d/10000 for d in paper],
                  paper_excluded_even_with_rounding=[hi < F(d-1,10000) or lo > F(d+1,10000)
                                                     for d,(lo,hi) in zip(paper,bounds)])
    (OUT/"cl-expanded-label-choice.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
