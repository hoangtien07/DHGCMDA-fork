"""Bound archived scalar macro-recall using errors on unambiguously target-only pairs."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES

HERE = Path(__file__).resolve().parent
OUT = HERE / "evidence/type-graph"
TARGET = RELEASE_TYPES.index("target")


def minimum_rescues(bound, miss_by_fold, supports, goal):
    # One rescue in a fold contributes 1/(5 folds * 5 types * target support).
    total = 0
    for support, available in sorted(zip(supports, miss_by_fold)):
        unit = Fraction(1, 25 * support)
        need = (goal - bound) / unit
        take = min(available, max(0, -(-need.numerator // need.denominator)))
        bound += take * unit
        total += take
    assert bound >= goal
    return total


def inspect():
    tensor = np.load(HERE.parent / "v3.2_spld_paper/Y_multilabel.npy").astype(bool)
    tensor = tensor[..., [SOURCE_TYPES.index(name) for name in RELEASE_TYPES]]
    report = {}
    reference_ids = {}
    for arm in ("K_star", "T_star"):
        folds = []
        caps = [Fraction() for _ in range(4)]
        seen = set()
        for fold in range(1, 6):
            file = HERE / "evidence/cpu-plan" / f"v32-{arm}-1234-cpu" / f"fold_{fold}.npz"
            with np.load(file) as data:
                ids, y, scores = data["test_pos"], data["truth_pos"].astype(int), data["score_pos"][:, 1:]
            if arm == "K_star":
                reference_ids[fold] = ids
            np.testing.assert_array_equal(ids, reference_ids[fold])
            keys = set(map(tuple, ids))
            assert len(keys) == len(ids) == 1571 and keys.isdisjoint(seen)
            seen.update(keys)
            labels = tensor[tuple(ids.T)]
            np.testing.assert_array_equal(y, (labels * np.arange(1,6)).max(axis=1))
            assert np.array_equal(np.unique(y), np.arange(1,6)) and np.isfinite(scores).all()
            target = y == TARGET + 1
            singleton = target & (labels.sum(axis=1) == 1)
            items = scores[singleton]
            assert np.all(items[:,TARGET,None] != np.delete(items,TARGET,axis=1))
            ranks = 1 + (items > items[:,TARGET,None]).sum(axis=1)
            rank_counts = np.bincount(ranks,minlength=6)[1:]
            winners = np.bincount(items.argmax(axis=1), minlength=5)
            assert rank_counts[0] == winners[TARGET]
            support = int(target.sum())
            for k in range(1,5):
                miss = int((ranks > k).sum())
                cap = 1 - Fraction(miss,5*support)
                # Construct the optimistic prediction: perfect everywhere except these unavoidable errors.
                optimistic = y.copy()
                optimistic[np.flatnonzero(singleton)[ranks > k]] = items[ranks > k].argmax(1)+1
                hit = optimistic == y
                rebuilt = sum(Fraction(int(hit[y == t].sum()),int((y == t).sum())) for t in range(1,6))/5
                assert rebuilt == cap
                caps[k-1] += cap / 5
            folds.append(dict(target_support=support, singleton_ranks=rank_counts.tolist(),
                              singleton_winners=winners.tolist()))
        assert len(seen) == 7855
        misses = [sum(f["singleton_ranks"][1:]) for f in folds]
        supports = [f["target_support"] for f in folds]
        report[arm] = dict(folds=folds, singleton_rank_counts=np.sum([f["singleton_ranks"] for f in folds],axis=0).tolist(),
            singleton_winner_counts=np.sum([f["singleton_winners"] for f in folds],axis=0).tolist(),
            optimistic_macro_recall_by_k=[{"fraction":str(x),"value":float(x)} for x in caps],
            minimum_top1_rescues={t: minimum_rescues(caps[0], misses, supports, Fraction(t))
                                 for t in ("0.84205","0.94205")})
    with np.load(OUT / "fold1-A.npz") as fitted:
        labels = tensor[tuple(fitted["fit_ids"].T)]
        np.testing.assert_array_equal(fitted["fit_y"], (labels*np.arange(1,6)).max(axis=1))
        mask = (labels.sum(axis=1) == 1) & labels[:, TARGET]
        values = fitted["fit_scores"][mask,1:]
        assert np.all(values[:,TARGET,None] != np.delete(values,TARGET,axis=1))
        ranks = 1+(values > values[:,TARGET,None]).sum(axis=1)
        report["K_star"]["fold1_fit_single_target_ranks"] = np.bincount(ranks, minlength=6)[1:].tolist()
    return report


if __name__ == "__main__":
    (OUT / "single-target-ranks.json").write_text(json.dumps(inspect(),indent=2)+"\n",encoding="utf-8")
