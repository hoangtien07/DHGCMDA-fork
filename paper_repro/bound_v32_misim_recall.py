"""Bound Table 3 scalar recall after fixing the source-deleted K* fold 1."""
import io
import json
from fractions import Fraction

import numpy as np

from audit_release import git
from v32_runs import top1_five_types

REV = "86bdbdab79049466ca79c04867a9c2542974fad9"
BASE = "paper_repro/evidence/cpu-plan/v32-K_star-1234-cpu"
TARGET = tuple(map(Fraction, ("0.7915", "0.9421", "0.8600")))


def read_predictions(path):
    with np.load(io.BytesIO(git("show", f"{REV}:{path}"))) as data:
        truth = data["truth_pos"].astype(int)
        scores = data["score_pos"]
        assert scores.shape == (len(truth), 6)
        return data["test_pos"], truth, scores[:, 1:].argmax(1) + 1


def metrics(support, tp):
    precision = Fraction(sum(tp), sum(support))
    recall = sum(Fraction(t, s) for t, s in zip(tp, support, strict=True)) / 5
    return precision, recall, 2 * precision * recall / (precision + recall)


def run():
    seen, folds = set(), []
    available = []
    for i in range(1, 6):
        ids, y, pred = read_predictions(f"{BASE}/fold_{i}.npz")
        if i == 1:
            control_fold1 = top1_five_types(y, np.eye(6)[pred])["top1_recall"]
            ids1, y1, pred = read_predictions("paper_repro/evidence/v32-misim-fold1/masked-scores.npz")
            np.testing.assert_array_equal(ids, ids1)
            np.testing.assert_array_equal(y, y1)
        pairs = set(map(tuple, ids))
        assert len(pairs) == len(y) == 1571 and seen.isdisjoint(pairs)
        seen.update(pairs)
        support = np.bincount(y, minlength=6)[1:].tolist()
        tp = np.bincount(y[pred == y], minlength=6)[1:].tolist()
        assert len(support) == 5 and min(support) > 0
        folds.append((y, pred, support, tp))
        if i > 1:
            for cls, count in enumerate(support, 1):
                for row in np.flatnonzero((y == cls) & (pred != y)):
                    available.append((count, i-1, int(row), cls))

    # An incorrect scalar call can gain at most one TP in its true class.
    # Equal cost per edit means the smallest supports maximize recall first.
    available.sort()
    exact = [metrics(s, t) for _, _, s, t in folds]
    r1 = exact[0][1]
    start = sum(v[1] for v in exact) / 5
    out = {"fixed_recall":float(r1), "max_mean_recall":float((r1+4)/5),
           "control_fold1_max_mean_recall":(control_fold1+4)/5,
           "other_pairs":6284, "other_archived_errors":len(available),
           "baseline_mean_using_archived_other_folds":float(start), "thresholds":{}}
    for name, tol in (("absolute_0.1", Fraction("0.1")), ("including_rounding", Fraction("0.10005"))):
        target = TARGET[1] - tol
        gains = [p.copy() for _, p, _, _ in folds]
        best = start
        for k, (s, i, row, cls) in enumerate(available, 1):
            before = best
            best += Fraction(1, 25*s)
            gains[i][row] = cls
            if best >= target:
                break
        assert before < target <= best
        scored = [top1_five_types(y, np.eye(6)[pred]) for (y, _, _, _), pred in zip(folds, gains, strict=True)]
        scores = {key: sum(r[key] for r in scored)/5 for key in scored[0]}
        assert abs(scores["top1_recall"]-float(best)) < 1e-12
        assert all(abs(scores[key]-float(t)) <= float(tol) for key,t in
                   zip(("top1_precision","top1_recall","top1_f1"), TARGET, strict=True))
        per_fold = [int((pred != orig).sum()) for (_,orig,_,_),pred in zip(folds,gains,strict=True)]
        assert per_fold[0] == 0 and sum(per_fold) == k
        out["thresholds"][name] = dict(recall_target=float(target), min_changed=k,
            needed_mean_remaining=float((5*target-r1)/4), needed_fold2_if_later_perfect=float(5*target-r1-3),
            max_recall_one_fewer=float(before), achieved_recall_fraction=str(best),
            witness_mean=scores, witness_edits_by_fold=per_fold)
    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
