"""Can one hit count per model reproduce the six printed Figure 4a precisions?"""
import json
from fractions import Fraction as F
from itertools import combinations
from math import ceil, floor
from pathlib import Path

import numpy as np

from check_harmonic import LABELS, PANEL


def counts(n, p):
    return range((n*(2*p-1)+19999)//20000, n*(2*p+1)//20000+1)


def bounds(p):
    return F(2*p-1, 20000), F(2*p+1, 20000)


def v20_fold_witness(p):
    # For a fixed number of hits across equal-sized folds, distributing evenly
    # minimizes their maximum deviation from the printed precision.
    lo, hi = bounds(p)
    target = F(p, 10000)
    best = narrowest = None
    for big in range(901):
        left = max(0, ceil((5*lo - F(big, 300))*299))
        right = min(598, floor((5*hi - F(big, 300))*299))
        for small in range(left, right+1):
            hits = [big//3 + (i < big%3) for i in range(3)]
            hits += [small//2 + (i < small%2) for i in range(2)]
            rates = [F(h,n) for h,n in zip(hits, (300,300,300,299,299))]
            mean = sum(rates)/5
            assert lo <= mean <= hi
            candidate = (max(abs(value-target) for value in rates), hits, mean)
            if best is None or candidate < best:
                best = candidate
            spread = (max(rates)-min(rates), hits)
            if narrowest is None or spread < narrowest:
                narrowest = spread
    if best is None:
        return None
    deviation, hits, mean = best
    return {"hits":hits, "fold_mean":float(mean), "minimum_max_distance_from_print":float(deviation),
            "minimum_fold_range":float(narrowest[0]), "minimum_range_hits":narrowest[1]}


def unequal_witness(p, sizes):
    # A construction, not an optimum. Fix three cells near their target, then solve for the last two.
    lo, hi = bounds(p)
    initial = [round(F(n*p, 10000)) for n in sizes]
    best = None
    for i,j in combinations(range(5), 2):
        other = sum(F(initial[k], sizes[k]) for k in range(5) if k not in (i,j))
        for x in range(sizes[i]+1):
            subtotal = other + F(x, sizes[i])
            low = max(0, ceil((5*lo-subtotal)*sizes[j]))
            high = min(sizes[j], floor((5*hi-subtotal)*sizes[j]))
            if low > high:
                continue
            h = initial.copy()
            h[i], h[j] = x, low
            rates = [F(a,b) for a,b in zip(h,sizes)]
            mean = sum(rates)/5
            assert lo <= mean <= hi
            candidate = (max(abs(v-F(p,10000)) for v in rates), h, mean)
            if best is None or candidate < best:
                best = candidate
    if best:
        return {"hits":best[1], "fold_mean":float(best[2])}


def main():
    here = Path(__file__).resolve().parent
    with np.load(here.parents[2]/"faithful_repro/data/v2.0.npz") as z:
        v20 = int(z["Y"].any(2).sum())
    v32_sizes = []
    for f in range(5):
        with np.load(here/"v32-single-view-cv/four-type-fit"/f"fold{f}-none.npz") as z:
            v32_sizes.append(len(z["test"]))
    assert v20 == 1498 and sum(v32_sizes) == 6342
    report = {}
    for version, cases in (("v2.0", (1340, v20)), ("v3.2", (5705, sum(v32_sizes), 7855, 8735))):
        values = [r[0] for r in PANEL[version]]
        feasible = [n for n in range(1,10001) if all(counts(n,p) for p in values)]
        minimum = feasible[0]
        rows = {n:{label:list(counts(n,p)) for label,p in zip(LABELS, values)} for n in cases}
        report[version] = {
            "precision_in_ten_thousandths": dict(zip(LABELS,values)), "first_shared_denominator":minimum,
            "first_shared_hits":[list(counts(minimum,p)) for p in values],
            "feasible_denominators_through_max_test_size":sum(n<=max(cases) for n in feasible),
            "pooled_hit_options":rows,
            "minimum_equal_repetitions_for_precision":{n:next(k for k in range(1,10001)
                       if all(counts(k*n,p) for p in values)) for n in cases}}
    report["v2.0"]["unequal_fold_sizes"] = [300,300,300,299,299]
    report["v2.0"]["equal_fold_weight"] = {label:v20_fold_witness(p) for label,(p,_,_) in zip(LABELS,PANEL["v2.0"])}
    for label, mode in zip(LABELS, ("none","no_cl","no_hgcn","no_avf","no_hgt","no_dv")):
        path = here.parents[2]/"faithful_repro/results"/f"v2.0_type_{mode}_s1234.json"
        folds = json.loads(path.read_bytes())["folds"]
        assert [r["n"] for r in folds] == report["v2.0"]["unequal_fold_sizes"]
        precision = [r["top1_precision"] for r in folds]
        report["v2.0"]["equal_fold_weight"][label]["archived_fold_range"] = max(precision)-min(precision)
    report["v3.2"]["unequal_fold_sizes"] = v32_sizes
    report["v3.2"]["equal_fold_weight"] = {label:unequal_witness(p,v32_sizes) for label,(p,_,_) in zip(LABELS,PANEL["v3.2"])}
    (here/"precision-denominators.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__=="__main__":
    main()
