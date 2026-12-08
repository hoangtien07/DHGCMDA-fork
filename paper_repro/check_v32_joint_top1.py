"""Bound Top-1 metrics allowing simultaneous score mixing, channel permutation and scalar label choice."""
from fractions import Fraction as Q
from itertools import combinations, permutations

import numpy as np

from research_score import BUNDLE, HERE, HISTORY, digest, read_json, write_json

OUT = HERE / "evidence/table3-v32"
ORDERS = list(permutations(range(5)))


def winners(a, b):
    # Scale both float32 rows to a common integer lattice before comparing intersections.
    ratios = [float(x).as_integer_ratio() for x in (*a, *b)]
    unit = max(d for _, d in ratios)
    values = [n * (unit // d) for n, d in ratios]
    start, end = values[:5], values[5:]
    slope = [v-u for u,v in zip(start,end)]
    mask = []
    for k in range(5):
        lo, hi = Q(0), Q(1)
        for j in range(5):
            base, change = start[k]-start[j], slope[k]-slope[j]
            if change > 0:
                lo = max(lo, Q(-base, change))
            elif change < 0:
                hi = min(hi, Q(-base, change))
            elif base < 0:
                hi = -1
        mask.append(lo <= hi)
    # Independent enumeration: each winning closed interval has an endpoint at a
    # crossing or at 0 or 1. Check all ties at those points by integer arithmetic.
    knots = {(0,1), (1,1)}
    for i,j in combinations(range(5), 2):
        num, den = start[j]-start[i], slope[i]-slope[j]
        if den < 0:
            den, num = -den, -num
        if 0 <= num <= den and den:
            knots.add((num,den))
    verified = set()
    for num, den in knots:
        row = [s*den + m*num for s,m in zip(start,slope)]
        best = max(row)
        verified.update(k for k,v in enumerate(row) if v == best)
    assert verified == {k for k in range(5) if mask[k]}
    return mask


def limits(hits, forced, possible_pairs, size, extra):
    # Relax incompatible choices by granting all attainable TP to each class.
    # For the extra correct pairs, allocate exactly one TP each. The marginal
    # gain in macro recall is decreasing, so greedy allocation attains this relaxation.
    tp = list(map(int, hits))
    fn = list(map(int, forced))
    assert all(t+f > 0 for t,f in zip(tp,fn))
    for _ in range(extra):
        gains = [Q(f,(t+f)*(t+f+1)) for t,f in zip(tp,fn)]
        tp[gains.index(max(gains))] += 1
    p = Q(int(possible_pairs)+extra, size+extra)
    r = sum(Q(t,t+f) for t,f in zip(tp,fn))/5
    return (p,r,2*p*r/(p+r))


def run():
    manifest = read_json(BUNDLE / "manifest.json")["files"]
    def checked(path):
        value = digest(path)
        assert value == manifest[path.relative_to(HERE.parent).as_posix()]
        return value

    source = BUNDLE / "v32-labels.npz"
    label_hash = checked(source)
    with np.load(source) as saved:
        labels = saved["labels"].astype(bool)
        names = saved["channels"].tolist()
    sizes = ["archived", "optimistic_completion"]
    metric_names = ["pair_precision","macro_recall","harmonic_f1"]
    sums = {s:[Q(0)]*3 for s in sizes}
    records, seen = [], set()
    for n in range(1,6):
        scores, hashes = [], []
        for profile in ("K","T"):
            path = HISTORY / f"v32-{profile}_star-1234-cpu/fold_{n}.npz"
            hashes.append(checked(path))
            with np.load(path) as saved:
                if profile == "K":
                    ids = saved["test_pos"]
                np.testing.assert_array_equal(ids, saved["test_pos"])
                truth = labels[tuple(ids.T)]
                np.testing.assert_array_equal(saved["truth_pos"], 5 - truth[:,::-1].argmax(1))
                scores.append(saved["score_pos"][:,1:])
        assert all(s.shape == (1571,5) and np.isfinite(s).all() for s in scores)
        keys = set(map(tuple,ids.tolist()))
        assert len(keys)==1571 and seen.isdisjoint(keys)
        seen.update(keys)
        candidates = np.array([winners(a,b) for a,b in zip(*scores,strict=True)])
        endpoints = ((scores[0] == scores[0].max(1,keepdims=True)) |
                     (scores[1] == scores[1].max(1,keepdims=True)))
        assert not (endpoints & ~candidates).any()
        single = truth.sum(1)==1
        assert truth[single].any(0).all()
        extra = 1747-len(ids)
        best = {s:[None]*3 for s in sizes}
        loose_recall = Q(0)
        for order in ORDERS:
            usable = truth & candidates[:,order]
            possible = usable.any(1)
            hits = usable.sum(0)
            forced = truth[single & ~possible].sum(0)
            # Even giving every class all the extra correct pairs is an upper bound.
            loose = sum(Q(int(t)+extra,int(t+f)+extra) for t,f in zip(hits,forced))/5
            loose_recall = max(loose_recall, loose)
            for label,count in zip(sizes,(0,extra)):
                values = limits(hits,forced,possible.sum(),len(ids),count)
                assert values[1] <= loose
                for k,v in enumerate(values):
                    if best[label][k] is None or v > best[label][k][0]:
                        best[label][k] = (v,order)
        row = dict(fold=n, score_archive_sha256=hashes, candidates_per_pair=np.bincount(
            candidates.sum(1), minlength=6).tolist(), extra=extra,
            any_additional_channel_inside_segment=int((candidates & ~endpoints).any(1).sum()),
            hits_with_identity=int((truth & candidates).any(1).sum()),
            loose_completed_recall_upper=str(loose_recall))
        for label in sizes:
            row[label] = {}
            for k,(v,order) in enumerate(best[label]):
                sums[label][k] += v/5
                row[label][metric_names[k]] = dict(bound=str(v), mapping=order)
        records.append(row)
    assert len(seen)==7855 and labels.any(2).sum()-len(seen)==880
    summary = {s:{k:dict(upper=float(v),fraction=str(v)) for k,v in zip(metric_names,vs)}
               for s,vs in sums.items()}
    return dict(type_order=names, label_sha256=label_hash, profiles=["K_star","T_star"],
                mapping="true class index to score column (zero based, excluding existence)",
                folds=records, mean=summary)


if __name__ == "__main__":
    write_json(OUT / "joint-top1-choices.json", run())
