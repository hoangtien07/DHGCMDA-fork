"""Construct Top-1 calls for the Figure 4a v2.0 figures on the seed-1234 R4 folds."""
import json
from fractions import Fraction as F
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from check_harmonic import LABELS, PANEL, rounding_bounds
from check_precision_denominators import bounds


def recall_options(capacity, support, hits):
    # Assign each hit to one known label. Counts for the final class follow from total hits.
    a,b,c = np.indices(tuple(capacity[:3]+1), dtype=np.int32).reshape(3,-1)
    d = hits-a-b-c
    keep = (d>=0) & (d<=capacity[3])
    tp = np.stack([a[keep], b[keep], c[keep], d[keep]], axis=1)
    recall = (tp/support).mean(1)
    order = recall.argsort(kind="stable")
    return recall[order], tp[order]


def construct(truth, hit_counts, printed, require_f1):
    # For this witness family choose the rarest true class (fold support) on any hit.
    supports = [y.sum(0) for y in truth]
    choices = [np.argmax(y/s, axis=1) for y,s in zip(truth,supports)]
    curves = [recall_options(np.bincount(k,minlength=4),s,h) for k,s,h in zip(choices,supports,hit_counts)]
    precision = np.array(hit_counts)/[len(y) for y in truth]
    lows, highs = (np.array([rec[i] for rec,_ in curves]) for i in (0,-1))
    base = np.array(printed)/10000
    for offset in (0, .000035, .000047, -.000035):
        target_r = base[1] + offset
        if not lows.mean() < target_r < highs.mean():
            continue
        def profile(t):
            weight = precision*np.exp(t*np.linspace(-1,1,5))
            def recall(scale):
                return np.clip(scale*weight, lows, highs)
            scale = brentq(lambda s:recall(s).mean()-target_r, 0, 2/min(weight))
            return recall(scale)
        def fmean(t):
            r = profile(t)
            return (2*precision*r/(precision+r)).mean()
        t = 0
        if require_f1 and fmean(0)>base[2] and fmean(2)<base[2]:
            t = brentq(lambda x:fmean(x)-base[2], 0, 2)
        target = profile(t)
        calls, scores, tps = [], [], []
        for y, assigned, support, (r,options), goal in zip(truth,choices,supports,curves,target):
            tp = options[np.argmin(abs(r-goal))]
            pred = (~y).argmax(1)
            assert (~y).any(1).all()
            for k,n in enumerate(tp):
                pred[np.flatnonzero(assigned==k)[:n]] = k
            actual = y[np.arange(len(y)),pred]
            measured = np.bincount(pred[actual],minlength=4)
            np.testing.assert_array_equal(measured,tp)
            p = F(int(actual.sum()),len(y))
            recall = sum(F(int(h),int(n)) for h,n in zip(measured,support))/4
            scores.append((p,recall,2*p*recall/(p+recall)))
            calls.append(pred.tolist())
            tps.append(measured.tolist())
        means = [sum(col)/5 for col in zip(*scores)]
        matches = [bounds(v)[0] < m < bounds(v)[1] for v,m in zip(printed,means)]
        if all(matches[:2]) and (matches[2] or not require_f1):
            return {"mean_prf":list(map(float,means)), "exact_mean_prf":list(map(str,means)),
                    "hits_by_fold":hit_counts, "tp_by_fold":tps, "calls":calls, "matches":matches}


def main():
    here = Path(__file__).resolve().parent
    previous = json.loads((here/"precision-denominators.json").read_bytes())["v2.0"]
    with np.load(here.parents[2]/"faithful_repro/data/v2.0.npz") as data:
        tensor = data["Y"]>0
    pairs = np.argwhere(tensor.any(2))
    np.random.default_rng(1234).shuffle(pairs)
    folds = np.array_split(pairs,5)
    truth = [tensor[tuple(ids.T)] for ids in folds]
    assert [len(y) for y in truth]==previous["unequal_fold_sizes"]
    report, all_calls = {}, {}
    for name,row,mode in zip(LABELS,PANEL["v2.0"],("none","no_cl","no_hgcn","no_avf","no_hgt","no_dv")):
        f_min, upper = rounding_bounds(*row)
        hits = previous["equal_fold_weight"][name]["minimum_range_hits"]
        if name == "w/o HGCN":
            # Reallocate hits among the three 300-ID folds. This preserves mean precision
            # and leaves room for near-proportional fold recalls under their actual supports.
            hits = [176,198,192,*hits[3:]]
        result = construct(truth,hits,row,upper>=f_min)
        assert result is not None, name
        all_calls[name] = np.concatenate(result.pop("calls")).astype(np.uint8)
        archive = here.parents[2]/"faithful_repro/results"/f"v2.0_type_{mode}_s1234.json"
        trained = json.loads(archive.read_bytes())["folds"]
        assert [f["n"] for f in trained] == [len(y) for y in truth]
        actual = np.mean([[f[k] for k in ("top1_precision","top1_recall","top1_f1")] for f in trained], axis=0)
        report[name] = {"harmonic_upper":float(upper),"printed_f1_lower":float(f_min),
                        "archived_trained_prf":actual.tolist(),
                        "archived_max_gap":float(np.max(np.abs(actual-np.asarray(row)/10000))),**result}
    np.savez_compressed(here/"v20-joint-calls.npz", ids=np.concatenate(folds), **all_calls)
    (here/"v20-joint-scores.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__=="__main__":
    main()
