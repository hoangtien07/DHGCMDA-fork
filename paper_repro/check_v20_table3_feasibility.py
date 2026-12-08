"""Test exact four-decimal Table 3 feasibility on the full four-type C1 split."""
from collections import defaultdict
from fractions import Fraction as F
import json
from math import ceil, floor, sqrt
from pathlib import Path
import re
import sys

import numpy as np

from check_pooled_table3 import harmonic, metrics

HERE = Path(__file__).resolve().parent
OUT = HERE / "evidence/table3-v20-coverage"
sys.path.insert(0, str(HERE / "release"))
from Calculate_Metrics import Metric_fun

# A feasible integer certificate found by searching TP allocations within the
# fixed per-class supports. Only the verification uses these counts.
WITNESS = [(8,27,57,0), (54,18,26,116), (19,0,19,135),
           (66,35,62,10), (63,30,61,69)]
TARGET = tuple(map(F, ("0.5842", "0.6341", "0.5970")))
EPS = F(1, 20000)


def from_predictions(y, scores, scorer):
    pred = scores[:, 1:].argmax(1)
    cm = np.zeros((4, 4), dtype=int)
    np.add.at(cm, (y-1, pred), 1)
    values = metrics(cm)[0]
    native = scorer.compute_top1_metrics(y, scores)
    np.testing.assert_allclose([native[k] for k in ("top1_precision", "top1_recall", "top1_f1")],
                               list(map(float, values)), rtol=0, atol=1e-14)
    return values


def variation(rows):
    p, r, f = [sum(col)/len(rows) for col in zip(*rows)]
    gap = harmonic(p, r) - f
    # H(p,r) = (p+r)(1-d^2)/2, with d=(p-r)/(p+r).
    mean_d = (p-r)/(p+r)
    var = sum((a+b)*((a-b)/(a+b)-mean_d)**2 for a,b,_ in rows if a+b) / (len(rows)*(p+r))
    assert var == 2*gap/(p+r)
    return dict(mean=list(map(float, (p,r,f))), harmonic_gap=float(gap), weighted_sd=sqrt(var))


def main():
    choices = defaultdict(set)
    csv = HERE / "release/v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv"
    for a, b, t in np.loadtxt(csv, dtype=int, delimiter=","):
        choices[a-1,b-1].add(t)
    scorer = Metric_fun()
    observed, constructed, sizes, flexible_hits, by_fold = [], [], [], [], []
    for fold, counts in enumerate(WITNESS, 1):
        with np.load(OUT / f"fold{fold}.npz") as z:
            y, ids, scores = z["truth"].astype(int), z["ids"], z["scores"]
        sizes.append(len(y))
        observed.append(from_predictions(y, scores, scorer))
        original = scores[:, 1:].argmax(1)+1
        flexible_hits.append(sum(p in choices[tuple(pair)] for p,pair in zip(original,ids)))
        synthetic = y % 4 + 1
        for code, count in enumerate(counts, 1):
            members = np.flatnonzero(y == code)
            assert 0 <= count <= len(members)
            synthetic[members[:count]] = code
        made = np.column_stack((np.ones(len(y)), np.eye(4)[synthetic-1]))
        constructed.append(from_predictions(y, made, scorer))
        by_fold.append(dict(support=np.bincount(y)[1:].tolist(), hypothetical_tp=counts,
                            hypothetical_prf=list(map(float, constructed[-1]))))
    assert sizes == [300,300,300,299,299]
    assert all(abs(sum(col)/5-t) < EPS for col,t in zip(zip(*constructed), TARGET))
    # Enumerate the combined hit counts on the two fold sizes using integers.
    by_total = defaultdict(list)
    low, high = TARGET[0]-EPS, TARGET[0]+EPS
    for total in range(ceil(5*299*low), floor(5*300*high)+1):
        for small_hits in range(599):
            large_hits = total - small_hits
            p = (F(small_hits,299) + F(large_hits,300))/5
            if 0 <= large_hits <= 900 and low <= p <= high:
                by_total[total].append(small_hits)
    assert set(by_total) == {875,876}
    actual_hits = sum(int(row[0]*n) for row,n in zip(observed,sizes))
    assert actual_hits == 770
    old_matches = [h for h in range(1341) if abs(F(h,1340)-TARGET[0]) <= EPS]
    low_gap = harmonic(TARGET[0]-EPS, TARGET[1]-EPS) - (TARGET[2]+EPS)
    low_sd = sqrt(2*low_gap/(TARGET[0]+TARGET[1]+2*EPS))
    fork_sd = {}
    for seed in (0, 1, 42, 1234):
        path = HERE.parent / "logs" / f"seed_sweep_seed{seed}.log"
        line, = [line for line in path.read_text(encoding="utf-16").splitlines()
                 if "Average Top-1 metrics across folds:" in line]
        p, r, f = map(F, re.findall(r": (?:np\.float64\()?([0-9]+\.[0-9]+)", line))
        fork_sd[seed] = sqrt(2*(harmonic(p,r)-f)/(p+r))
    report = dict(old_5x268_hits_for_printed_P=old_matches, actual_hits=actual_hits,
                  any_true_label_hits=list(map(int,flexible_hits)),
                  required_net_gain_for_printed_P=min(by_total)-actual_hits,
                  required_new_hits_even_with_flexible_labels=min(by_total)-int(sum(flexible_hits)),
                  small_fold_hits_by_total={str(k):[min(v),max(v)] for k,v in by_total.items()},
                  observed=variation(observed), hypothetical=variation(constructed), folds=by_fold,
                  printed_harmonic_gap_lower=float(low_gap), printed_weighted_sd_lower=low_sd,
                  fork_seed_sweep_implied_weighted_sd=fork_sd)
    (OUT/"joint-feasibility.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
