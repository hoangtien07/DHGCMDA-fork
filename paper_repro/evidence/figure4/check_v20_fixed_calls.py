"""Test whether the six archived class histograms preclude the printed v2.0 scores."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from check_harmonic import LABELS, PANEL
from rescore_v20_counts import metrics

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]/"faithful_repro"
sys.path.insert(0,str(BASE/"independent_v32_outer_refit_20261117"))
from prior import fit_counts, predict_counts


def assign(score, histogram, order):
    slots = np.repeat(np.arange(len(histogram)), histogram)
    rows, cols = linear_sum_assignment(score[order][:,slots], maximize=True)
    calls = np.empty(len(order), int)
    calls[order[rows]] = slots[cols]
    np.testing.assert_array_equal(np.bincount(calls,minlength=len(histogram)), histogram)
    return calls


def score_calls(labels, calls):
    tp = np.bincount(calls[labels[np.arange(len(calls)),calls]], minlength=4)
    return metrics(tp,np.bincount(calls,minlength=4),labels.sum(0))["r4"]


def main():
    archive = json.loads((HERE/"v20-rescore-counts.json").read_bytes())
    with np.load(BASE/"data/v2.0.npz") as z:
        y = z["Y"]>0
    ids = np.argwhere(y.any(2))
    np.random.default_rng(1234).shuffle(ids)
    splits = np.array_split(ids,5)
    truths, predictor = [], []
    for f,test in enumerate(splits):
        rest = np.concatenate(splits[:f]+splits[f+1:])
        fit = rest[round(.1*len(rest)):]
        counts = fit_counts(fit,y[tuple(fit.T)],*y.shape[:2])
        predictor.append(predict_counts(counts,test)["product_laplace1"])
        truths.append(y[tuple(test.T)])

    report = {}
    saved = {"ids":ids}
    for label,printed in zip(LABELS,PANEL["v2.0"]):
        target = np.array(printed)/10000
        baseline, best_recall, best_precision, prior_calls, reverse_calls = [], [], [], [], []
        permutation_scores = []
        for f,truth in enumerate(truths):
            hist = archive[label]["folds"][f]["pred"]
            idx = np.arange(len(truth))
            prior_calls.append(assign(predictor[f],hist,idx))
            reverse_calls.append(assign(predictor[f],hist,idx[::-1]))
            rng = np.random.default_rng(2026+f)
            order_scores = []
            original_value = predictor[f][idx,prior_calls[-1]].sum()
            for _ in range(32):
                alternative = assign(predictor[f],hist,rng.permutation(idx))
                np.testing.assert_allclose(predictor[f][idx,alternative].sum(),original_value,rtol=0,atol=1e-9)
                order_scores.append(score_calls(truth,alternative))
            permutation_scores.append(order_scores)
            # The best assignment for macro-recall gives a hit in class k weight 1/support[k].
            best_recall.append(assign(truth/truth.sum(0),hist,idx))
            best_precision.append(assign(truth.astype(float),hist,idx))
            baseline.append(np.random.default_rng(1234+f).permutation(best_recall[-1]))
        def mean_score(calls):
            return np.mean([score_calls(yf,c) for yf,c in zip(truths,calls,strict=True)],axis=0)
        # Interpolate by swaps: every intermediate assignment has exactly the archived counts.
        # This is a constructive search for a witness, not minimization over all assignments.
        paths = []
        for f,(initial,goal) in enumerate(zip(baseline,best_recall)):
            c = initial.copy()
            path = [c.copy()]
            for i in range(len(c)):
                if c[i] != goal[i]:
                    j = i+1+np.flatnonzero((c[i+1:]==goal[i]) & (c[i+1:]!=goal[i+1:]))[0]
                    c[i],c[j] = c[j],c[i]
                    path.append(c.copy())
            np.testing.assert_array_equal(c,goal)
            paths.append(path)
        paths_scores = [np.array([score_calls(t,c) for c in path]) for t,path in zip(truths,paths)]
        options = np.arange(1001)/1000
        steps = np.array([np.rint(options*(len(path)-1)).astype(int) for path in paths])
        values = np.mean([v[k] for v,k in zip(paths_scores,steps)],axis=0)
        chosen = np.abs(values-target).max(axis=1).argmin()
        witness = [path[k[chosen]] for path,k in zip(paths,steps)]
        for f,c in enumerate(witness):
            np.testing.assert_array_equal(np.bincount(c,minlength=4),archive[label]["folds"][f]["pred"])
        w = mean_score(witness)
        np.testing.assert_allclose(w,values[chosen],rtol=0,atol=1e-14)
        for name,calls in (("witness",witness),("prior",prior_calls),("prior_reverse",reverse_calls)):
            saved[label+"_"+name] = np.concatenate(calls).astype(np.uint8)
        tie_gaps = np.abs(np.mean(permutation_scores,axis=0)-target).max(axis=1)
        report[label] = {"published":target.tolist(),"trained":archive[label]["fold_mean"]["r4"],
                         "max_precision":float(mean_score(best_precision)[0]),"max_recall":float(mean_score(best_recall)[1]),
                         "witness":w.tolist(),"witness_gap":float(abs(w-target).max()),
                         "prior":mean_score(prior_calls).tolist(),"prior_reverse":mean_score(reverse_calls).tolist(),
                         "unconstrained_prior":mean_score([v.argmax(1) for v in predictor]).tolist(),
                         "prior_shuffle_gaps":tie_gaps.tolist()}
    np.savez_compressed(HERE/"v20-fixed-histogram-calls.npz",**saved)
    (HERE/"v20-fixed-histogram.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__=="__main__":
    main()
