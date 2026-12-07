"""Bound Table 3 scalar recall after fixing the source-deleted K* fold 1."""
import io
import json
import argparse
from fractions import Fraction

import numpy as np

from audit_release import HERE, git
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


def after_fold2():
    measured = []
    seen = set()
    for fold in (1, 2):
        directory = HERE / f"evidence/v32-misim-fold{fold}"
        checked = json.loads((directory / "paired.json").read_bytes())["groups"]["all"]
        with np.load(directory / "masked-scores.npz") as data:
            ids = set(map(tuple, data["test_pos"]))
            assert seen.isdisjoint(ids) and len(ids) == 1571
            seen.update(ids)
            y = data["truth_pos"]
            pred = 1 + data["score_pos"][:, 1:].argmax(axis=1)
            counts = [int(np.count_nonzero(y == k)) for k in range(1, 6)]
            hits = [int(np.count_nonzero((y == k) & (pred == k))) for k in range(1, 6)]
            assert counts == checked["support"] and hits == checked["masked_tp"]
            measured.append(metrics(counts, hits))
    maximum = [(a + b + 3)/5 for a,b in zip(*measured, strict=True)]
    ceiling = maximum[1]
    return dict(fixed_folds=[1,2], tested_pairs=len(seen), masked_recall=[float(row[1]) for row in measured],
                max_mean_recall=float(ceiling), max_mean_recall_fraction=str(ceiling),
                smallest_gap_to_published=float(TARGET[1]-ceiling),
                minimum_remaining_mean_for_rounding_tolerance=float((5*Fraction("0.84205")-measured[0][1]-measured[1][1])/3),
                outside_tolerance_including_rounding=ceiling < Fraction("0.84205"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--after-fold2", action="store_true")
    args = parser.parse_args()
    print(json.dumps(after_fold2() if args.after_fold2 else run(), indent=2))
