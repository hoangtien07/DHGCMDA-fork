"""Rescore v2.0 Figure 4a from archived marginals and bound sample-level scores."""
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from sklearn.metrics import precision_recall_fscore_support

from check_harmonic import LABELS, PANEL


def metrics(tp, pred, support):
    n, t = pred.sum(), support.sum()
    cp = np.divide(tp, pred, out=np.zeros(len(tp)), where=pred>0)
    cr = tp/support
    cf = 2*tp/(pred+support)
    p, r = tp.sum()/n, cr.mean()
    return {"r4":[p,r,2*p*r/(p+r)], "micro":[p,tp.sum()/t,2*tp.sum()/(n+t)],
            "macro":[cp.mean(),r,cf.mean()], "weighted":[np.average(a,weights=support) for a in (cp,cr,cf)]}


def sample_bounds(y, tp, pred):
    patterns, index, count = np.unique(y, axis=0, return_inverse=True, return_counts=True)
    g, k = patterns.shape
    # Send each truth-pattern count to one of eight bins (a hit or miss for each predicted type).
    bins = np.arange(k) + k*patterns
    rows = np.repeat(np.arange(g), k)
    cols = np.arange(g*k)
    matrix = np.zeros((g+2*k,g*k), dtype=int)
    matrix[rows, cols] = 1
    matrix[g+bins.ravel(), cols] = 1
    supply = np.r_[count, pred-tp, tp]
    result = {}
    for key, credit in (("recall", patterns/patterns.sum(1)[:,None]),
                        ("f1", 2*patterns/(1+patterns.sum(1)[:,None]))):
        interval = []
        for sign in (1,-1):
            # Multiplying by 60 makes every recall/F1 contribution an integer for 1..4 labels.
            objective = sign*np.rint(60*credit.ravel()).astype(np.int64)
            opt = linprog(objective, A_eq=matrix, b_eq=supply, bounds=(0,None), method="highs")
            assert opt.success
            assignment = np.rint(opt.x).astype(int)
            np.testing.assert_array_equal(matrix@assignment, supply)
            assert assignment.min()>=0
            # Primal integer witness and a feasible dual with the same value certify sharpness.
            dual = np.rint(opt.eqlin.marginals).astype(np.int64)
            assert (matrix.T@dual <= objective).all() and supply@dual == objective@assignment
            calls = np.empty(len(y), dtype=int)
            for i, cells in enumerate(assignment.reshape(g,k)):
                calls[index==i] = np.repeat(np.arange(k),cells)
            top = np.eye(k,dtype=bool)[calls]
            p,r,f,_ = precision_recall_fscore_support(y,top,average="samples",zero_division=0)
            np.testing.assert_array_equal(top.sum(0),pred)
            np.testing.assert_array_equal((top & y).sum(0),tp)
            value = float(credit.ravel()@assignment/len(y))
            np.testing.assert_allclose([p,value],[sum(tp)/len(y),r if key=="recall" else f],atol=1e-14,rtol=0)
            interval.append(value)
        result[key] = interval
    return result


def minimum_changes_lower_bound(folds, target):
    # Relax ID constraints: each changed call may gain one TP without losing a previous TP.
    lower = {}
    for metric, printed in zip(("precision","recall"),target[:2]):
        current = Fraction(0)
        gains = []
        for row in folds:
            if metric == "precision":
                hits = sum(row["tp"])
                gain = Fraction(1,5*row["n"])
                current += hits*gain
                gains.extend([gain]*(row["n"]-hits))
            else:
                for hits, support in zip(row["tp"],row["support"]):
                    gain = Fraction(1,20*support)
                    current += hits*gain
                    gains.extend([gain]*(support-hits))
        threshold = Fraction(2*printed-2001,20000)
        count = 0
        for gain in sorted(gains,reverse=True):
            if current >= threshold:
                break
            current += gain
            count += 1
        assert current >= threshold
        lower[metric] = count
    return lower


def main():
    here = Path(__file__).resolve().parent
    base = here.parents[2]/"faithful_repro"
    with np.load(base/"data/v2.0.npz") as z:
        y = z["Y"]>0
    ids = np.argwhere(y.any(2))
    np.random.default_rng(1234).shuffle(ids)
    splits = np.array_split(ids,5)
    report = {}
    for label, target, mode in zip(LABELS,PANEL["v2.0"],("none","no_cl","no_hgcn","no_avf","no_hgt","no_dv")):
        archive = json.loads((base/"results"/f"v2.0_type_{mode}_s1234.json").read_bytes())
        folds = []
        for i,(row, pairs) in enumerate(zip(archive["folds"],splits,strict=True)):
            truth = y[tuple(pairs.T)]
            support, pred = truth.sum(0), np.array(row["pred_hist"])
            assert row["n"] == len(truth) == pred.sum() and row["fold"]==i
            hits = support*row["per_type_recall"]
            tp = np.rint(hits).astype(int)
            np.testing.assert_allclose(tp,hits,atol=1e-10,rtol=0)
            scores = metrics(tp,pred,support)
            np.testing.assert_allclose(scores["r4"],[row["top1_"+k] for k in ("precision","recall","f1")],
                                       rtol=0,atol=1e-12)
            folds.append({"tp":tp.tolist(), "pred":pred.tolist(), "support":support.tolist(), "n":len(truth),
                          "scores":scores,"sample_bounds":sample_bounds(truth,tp,pred)})
        mean = {k:np.mean([r["scores"][k] for r in folds],axis=0).tolist() for k in folds[0]["scores"]}
        pooled = metrics(*(np.sum([r[k] for r in folds],axis=0) for k in ("tp","pred","support")))
        intervals = {}
        for name, weights in (("fold_mean",None),("pooled",[r["n"] for r in folds])):
            intervals[name] = {k:np.average([r["sample_bounds"][k] for r in folds],axis=0,weights=weights).tolist()
                               for k in ("recall","f1")}
        report[label] = {"paper":(np.array(target)/10000).tolist(),"fold_mean":mean,"pooled":pooled,
                         "sample_bounds":intervals,"r4_changes_lower_bound":minimum_changes_lower_bound(folds,target),
                         "folds":folds}
    (here/"v20-rescore-counts.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
