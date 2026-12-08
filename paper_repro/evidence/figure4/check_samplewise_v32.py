"""HMDD v3.2: compare Figure 4a and Table 3 using one Top-1 call per positive pair."""
import hashlib
import json
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from pathlib import Path

import numpy as np
from sklearn.metrics import precision_recall_fscore_support

from check_harmonic import LABELS, PANEL


OUT = Path(__file__).resolve().parent
EVIDENCE = OUT.parent
ROOT = EVIDENCE.parents[1]
TABLE = tuple(map(F, ("0.7915", "0.9421", "0.8600")))
FIGURE = tuple(F(a,10000) for a in PANEL["v3.2"][0])
HALF = F(1,20000)


def prf(hits, n):
    return (F(sum(hits), n), sum(F(h, n*l) for l,h in enumerate(hits, 1)),
            sum(F(2*h, n*(l+1)) for l,h in enumerate(hits, 1)))


def gap(a, b):
    return max(abs(x-y) for x,y in zip(a,b))


def table_limit(counts):
    n = sum(counts)
    hits = [0,0,0,0,counts[-1]]
    best = None
    max_r_in_p_band = F(0)
    for total in range(counts[-1], n+1):
        p,r,f = prf(hits,n)
        bound = max(abs(p-TABLE[0]), TABLE[1]-r)
        if abs(p-TABLE[0]) <= F("0.1")+HALF:
            max_r_in_p_band = max(max_r_in_p_band, r)
        if best is None or bound < best[0]:
            best = (bound, hits.copy(), (p,r,f))
        # For fixed P, a hit on a pair with fewer labels earns more recall.
        if total < n:
            first = next(i for i in range(4) if hits[i] < counts[i])
            hits[first] += 1
    bound, witness, values = best
    assert gap(values,TABLE) == bound
    return {"minimum_max_abs_error": float(bound), "exact_error": str(bound),
            "hits_by_multiplicity": witness, "attained_prf": list(map(float,values)),
            "max_recall_inside_precision_tolerance": float(max_r_in_p_band)}


def figure_limits(counts):
    n = sum(counts)
    # For a hit, P+2R-3F = (L-1)(L-2)/(L(L+1)). Every five-label pair is a hit.
    forced = F(2*counts[-1],5*n)
    lower = {}
    for label, row in zip(LABELS, PANEL["v3.2"]):
        p,r,f = (F(x,10000) for x in row)
        lower[label] = (3*f-p-2*r+forced)/6
    # A near-bound witness using only singleton and double-label hits beyond the forced ones.
    p,r,_ = FIGURE
    doubles = 2*((p-r)*n-F(4*counts[-1],5))
    singles = (p+lower["DHGCMDA"])*n - doubles-counts[-1]
    choices = ([a,b,0,0,counts[-1]] for a,b in product(
        (floor(singles),ceil(singles)), (floor(doubles),ceil(doubles))))
    h = min((v for v in choices if all(x<=z for x,z in zip(v,counts)) and min(v)>=0),
            key=lambda v: gap(prf(v,n),FIGURE))
    values = prf(h,n)
    assert all(v>HALF for v in lower.values())
    return {"lower_by_variant": {key:float(v) for key,v in lower.items()},
            "baseline_upper": float(gap(values,FIGURE)), "baseline_hits": h,
            "baseline_attained_prf": list(map(float,values))}


def observed(truth, scores):
    assert truth.shape == scores.shape and np.isfinite(scores).all()
    pred = scores.argmax(1)
    size = truth.sum(1).astype(int)
    assert size.min() >= 1
    hit = truth[np.arange(len(pred)),pred]
    h = np.bincount(size[hit],minlength=6)[1:].tolist()
    result = list(map(float,prf(h,len(pred))))
    reference = precision_recall_fscore_support(
        truth, np.eye(5,dtype=bool)[pred], average="samples", zero_division=0)[:3]
    np.testing.assert_allclose(result, reference, atol=1e-14, rtol=0)
    return result


def main():
    bundle = EVIDENCE/"post-review"
    known = json.loads((bundle/"manifest.json").read_bytes())["files"]
    def checked(path):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == known[path.relative_to(ROOT).as_posix()]
        return np.load(path)
    with checked(bundle/"v32-labels.npz") as z:
        truth = z["labels"]
    all_ids = np.argwhere(truth.any(2))
    pair_truth = truth[tuple(all_ids.T)]
    types_per_pair = pair_truth.sum(1)
    counts = np.bincount(types_per_pair,minlength=6)[1:].tolist()
    report = {"multiplicity": counts, "table3": table_limit(counts), "figure4a": figure_limits(counts)}
    for counts_key, score_key, section in [("hits_by_multiplicity","attained_prf","table3"),
                                           ("baseline_hits","baseline_attained_prf","figure4a")]:
        # Realize the mathematical witness by choosing a true or a false type on each ID.
        hit = np.zeros(len(pair_truth),dtype=bool)
        for size, num in enumerate(report[section][counts_key], 1):
            hit[np.flatnonzero(types_per_pair==size)[:num]] = True
        pred = np.where(hit, pair_truth.argmax(1), (~pair_truth).argmax(1))
        np.testing.assert_array_equal(pair_truth[np.arange(len(hit)),pred],hit)
        np.testing.assert_allclose(observed(pair_truth,np.eye(5)[pred]),report[section][score_key],
                                   atol=1e-14,rtol=0)
    selection = json.loads((EVIDENCE/"table3-v32/top1-oof.json").read_bytes())["folds"]
    runs = {}
    for seed in (1234,42,2025):
        parts = []
        rows = {m:[] for m in ("graph","logistic","prior","global")}
        for fold in range(1,6):
            key = f"v32-{seed}-{fold}"
            assert selection[key]["selection"]["selected"] == "graph"
            with checked(bundle/(key+".npz")) as z:
                pairs = z["test_pos"]
                assert len(pairs)==1747
                parts.append(pairs)
                for method in rows:
                    rows[method].append(observed(truth[tuple(pairs.T)],z[method+"_test"]))
        ids = np.vstack(parts)
        np.testing.assert_array_equal(np.unique(ids,axis=0),all_ids)
        runs[str(seed)] = {m:{"folds":v,"mean":np.mean(v,axis=0).tolist()} for m,v in rows.items()}
    report["observed_full_coverage"] = runs
    (OUT/"samplewise-v32.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
