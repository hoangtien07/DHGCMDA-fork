"""Pool archived confusion counts and check rounded Table 3 targets exactly."""
from fractions import Fraction as F
import json
from pathlib import Path

import numpy as np
from research_score import digest, read_json


def harmonic(p, r):
    return 2*p*r/(p+r) if p+r else F(0)


def metrics(cm):
    tp, n, calls = cm.diagonal(), cm.sum(1), cm.sum(0)
    precision = [F(int(t), int(c)) if c else F(0) for t, c in zip(tp, calls)]
    recall = [F(int(t), int(s)) for t, s in zip(tp, n)]
    p = F(int(tp.sum()), int(n.sum()))
    r, mp = sum(recall)/len(n), sum(precision)/len(n)
    return [[p,r,harmonic(p,r)], [mp,r,harmonic(mp,r)],
            [mp,r,sum(map(harmonic,precision,recall))/len(n)]]


def review(rows, target):
    cms = [np.array(row["confusion"], dtype=int) for row in rows]
    cm = sum(cms)
    pooled = metrics(cm)
    avg = np.mean(np.array([metrics(c) for c in cms], dtype=float), axis=0)
    n = int(cm.sum())
    eps = F(1,20000)
    p, r, f = map(F,target)
    hits = [h for h in range(n+1) if abs(F(h,n)-p)<=eps]
    hmin, hmax = harmonic(p-eps,r-eps), harmonic(p+eps,r+eps)
    # Exact maximum macro recall for fixed scalar accuracy: assign errors to
    # largest supports first, where each missed label costs least macro recall.
    def upper(h):
        errors, penalty = n-h, F(0)
        for size in sorted(map(int, cm.sum(1)), reverse=True):
            wrong = min(errors, size)
            penalty += F(wrong, size)
            errors -= wrong
        return 1-penalty/len(cm)
    return dict(n=n, confusion=cm.tolist(), target=target,
                pooled=np.array(pooled,dtype=float).tolist(), fold_mean=avg.tolist(),
                max_abs_change=float(abs(np.array(pooled,dtype=float)-avg).max()),
                hits_at_printed_P=hits, recall_ceiling_at_printed_P=[float(upper(h)) for h in hits],
                harmonic_interval=[str(hmin),str(hmax)],
                harmonic_can_round_to_F1=not(hmin>f+eps or hmax<f-eps),
                all_within_point_one=[all(abs(x-F(y))<=F(1,10) for x,y in zip(row,target)) for row in pooled])


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent/"evidence/table3-v20-coverage"
    source = folder/"scorers.json"
    data = read_json(source)
    result = {"source_sha256": digest(source), "v20": review(data["folds"], ["0.5842","0.6341","0.5970"])}
    for name, rows in data["archived_v32_counts"].items():
        result[name] = review(rows, ["0.7915","0.9421","0.8600"])
    print(json.dumps(result, indent=2))
