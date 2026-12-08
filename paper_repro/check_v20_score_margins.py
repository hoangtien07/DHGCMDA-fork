"""Test whether rounding or reordering near-top C1 scores can reproduce Table 3."""
from fractions import Fraction
import json
from itertools import product

import numpy as np
from check_v20_table3_feasibility import OUT, TARGET, EPS, WITNESS, from_predictions, Metric_fun


def hit_limits(allowed, y):
    # If the true class is the only allowed one the row must hit.
    can_hit = allowed[np.arange(len(y)), y-1]
    must_hit = can_hit & (allowed.sum(axis=1) == 1)
    return int(must_hit.sum()), int(can_hit.sum())


def target_counts(limits):
    # Fold means have two denominators, 300 and 299. Inside either
    # group every integer between the extreme hit counts is attainable.
    (lo_a, hi_a), (lo_b, hi_b) = (np.sum(group, axis=0) for group in (limits[:3], limits[3:]))
    for b in range(lo_b, hi_b+1):
        low = 5*300*(TARGET[0]-EPS) - Fraction(300*b,299)
        a = max(int(lo_a), -(-low.numerator // low.denominator))
        if a <= hi_a and abs((Fraction(a,300)+Fraction(b,299))/5-TARGET[0]) <= EPS:
            return a, b
    return None


def harmonic_gap_cap(folds, gaps, radius):
    """Upper-bound H(mean P,mean R)-mean F using the per-class TP boxes."""
    p, r, _ = TARGET
    # d=(P-R)/(P+R) increases with P and decreases with R.
    endpoints = [(p-r+sign*2*EPS)/(p+r) for sign in (-1,1)]
    maxima = []
    for (y,_), g in zip(folds,gaps):
        allowed = g <= radius
        box = [hit_limits(allowed[y==c],y[y==c]) for c in range(1,5)]
        n = np.bincount(y)[1:]
        worst = Fraction()
        # Quadratic-over-linear is convex in (P_fold,R_fold) for fixed d,
        # and convex in d for fixed fold metrics. Vertices suffice.
        for hits in product(*box):
            a = Fraction(sum(hits),len(y))
            b = sum(Fraction(h,int(k)) for h,k in zip(hits,n))/4
            if a+b:
                worst = max(worst, *((a-b-d*(a+b))**2/(a+b) for d in endpoints))
        maxima.append(worst)
    return sum(maxima)/(2*len(folds))


def first_true(candidates, predicate):
    low, high = 0, len(candidates)-1
    assert predicate(candidates[high])
    while low < high:
        mid = (low+high)//2
        if predicate(candidates[mid]):
            high = mid
        else:
            low = mid+1
    return low


def main():
    folds, gaps = [], []
    for i in range(1, 6):
        with np.load(OUT / f"fold{i}.npz") as data:
            y, scores = data["truth"].astype(int), data["scores"].astype(float)
        s = scores[:, 1:]
        assert len(y) == (300 if i<=3 else 299) and s.shape == (len(y),4)
        np.testing.assert_allclose(s.sum(1), 1, atol=2e-7)
        folds.append((y, scores))
        gaps.append(s.max(1)[:, None]-s)

    def summary(masks):
        limits = [hit_limits(m,y) for m,(y,_) in zip(masks,folds)]
        upper = sum(Fraction(h,len(y)) for (_,h),(y,_) in zip(limits,folds))/5
        return dict(tied_rows=sum(int((m.sum(1)>1).sum()) for m in masks),
                    allowed_hits_by_fold=limits, max_precision=float(upper),
                    hits_by_group_for_target=target_counts(limits))

    scorer = Metric_fun()
    rounded = {}
    for decimals in (None,4,3,2,1):
        masks, rows = [], []
        for y, scores in folds:
            s = scores.copy()
            if decimals is not None:
                s[:,1:] = s[:,1:].round(decimals)
            masks.append(s[:,1:] == s[:,1:].max(1)[:,None])
            rows.append(from_predictions(y, s, scorer))
        rounded["original" if decimals is None else str(decimals)] = dict(
            **summary(masks), native_mean_prf=[float(sum(col)/5) for col in zip(*rows)])

    candidates = np.unique(np.concatenate(gaps))
    def reaches_precision(radius):
        return target_counts([hit_limits(g<=radius,y) for g,(y,_) in zip(gaps,folds)]) is not None
    low = first_true(candidates, reaches_precision)
    assert low > 0
    radius = candidates[low]
    masks = [g<=radius for g in gaps]
    at = summary(masks)
    prev = summary([g<=candidates[low-1] for g in gaps])
    assert at["hits_by_group_for_target"] and prev["hits_by_group_for_target"] is None
    # Materialize a prediction at the boundary, then call the native scorer on it.
    quota = list(at["hits_by_group_for_target"])
    for i, (minimum,_) in enumerate(at["allowed_hits_by_fold"]):
        quota[int(i>=3)] -= minimum
    rows, switched = [], 0
    for i,(m,(y,scores)) in enumerate(zip(masks,folds)):
        idx = np.arange(len(y))
        group = int(i>=3)
        pred = scores[:,1:].argmax(1)
        right = pred == y-1
        alternative = m.copy()
        alternative[idx,y-1] = False
        optional = m[idx,y-1] & alternative.any(1)
        candidates_here = np.flatnonzero(optional)
        # Prefer to retain original hits when distributing this fold's quota.
        candidates_here = candidates_here[np.argsort(~right[candidates_here], kind="stable")]
        count = min(quota[group],len(candidates_here))
        pred[optional] = alternative[optional].argmax(1)
        pred[candidates_here[:count]] = y[candidates_here[:count]]-1
        quota[group] -= count
        assert m[idx,pred].all()
        switched += int((pred!=scores[:,1:].argmax(1)).sum())
        rows.append(from_predictions(y,np.column_stack((scores[:,0],np.eye(4)[pred])),scorer))
    assert quota == [0,0]
    witness = [sum(col)/5 for col in zip(*rows)]
    assert abs(witness[0]-TARGET[0]) <= EPS
    p, r, f = TARGET
    required = 2*(p-EPS)*(r-EPS)/(p+r-2*EPS)-(f+EPS)
    joint = first_true(candidates, lambda x: harmonic_gap_cap(folds,gaps,x) >= required)
    before = harmonic_gap_cap(folds,gaps,candidates[joint-1])
    assert joint > low and before < required
    # Explicit upper bound for the joint problem using the prior TP certificate.
    # Pick the cheaper of a hit or a miss for each row subject to its class quota.
    used = []
    joint_rows = []
    for (y,scores), g, counts in zip(folds,gaps,WITNESS):
        wrong = g.copy()
        idx = np.arange(len(y))
        wrong[idx,y-1] = np.inf
        pred = wrong.argmin(1)
        for code, quota in enumerate(counts,1):
            group = np.flatnonzero(y==code)
            # Current hits cost zero to keep; if some must become misses,
            # retain the ones whose cheapest wrong alternative is farthest.
            order = np.argsort((g[idx,y-1]-wrong.min(1))[group],kind="stable")
            pred[group[order[:quota]]] = code-1
        used.append(float(g[idx,pred].max()))
        joint_rows.append(from_predictions(y,np.column_stack((scores[:,0],np.eye(4)[pred])),scorer))
    assert all(abs(sum(col)/5-t) <= EPS for col,t in zip(zip(*joint_rows),TARGET))
    report = dict(rounded=rounded, min_gap_for_printed_precision=float(radius),
                  at_boundary=at, previous_gap=float(candidates[low-1]), below_boundary=prev,
                  boundary_witness_prf=list(map(float,witness)), boundary_witness_switches=switched,
                  joint_gap_necessary_lower_bound=float(candidates[joint]),
                  joint_gap_witness_upper_bound=max(used),
                  required_harmonic_gap_lower=str(required),
                  previous_joint_radius=float(candidates[joint-1]), previous_harmonic_gap_cap=str(before),
                  harmonic_gap_cap_at_precision_radius=float(harmonic_gap_cap(folds,gaps,radius)))
    (OUT/"score-margins.json").write_text(json.dumps(report,indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
