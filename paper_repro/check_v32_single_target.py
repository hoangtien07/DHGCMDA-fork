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


def paired_fit_history(tensor, reference_ids):
    """Compare one held-out prediction and four training-set predictions for each ID."""
    shape = tensor.shape[:2]
    scalar = (tensor * np.arange(1, 6)).max(axis=2)
    singleton = tensor.sum(axis=2) == 1
    fit_count = np.zeros(shape, dtype=int)
    fit_hits = np.zeros(shape, dtype=int)
    test_fold = np.zeros(shape, dtype=int)
    test_hit = np.zeros(shape, dtype=bool)
    folds = []
    for fold in range(1, 6):
        row = {"fold": fold}
        with np.load(OUT / f"fold{fold}-A.npz") as data:
            np.testing.assert_array_equal(data["test_ids"], reference_ids[fold])
            archive = HERE / "evidence/cpu-plan/v32-K_star-1234-cpu" / f"fold_{fold}.npz"
            with np.load(archive) as original:
                np.testing.assert_array_equal(data["test_scores"], original["score_pos"])
            fit_ids = set(map(tuple, data["fit_ids"]))
            assert len(fit_ids) == len(data["fit_ids"]) == 6284
            assert fit_ids.isdisjoint(map(tuple, reference_ids[fold]))
            for phase in ("fit", "test"):
                coords = tuple(data[f"{phase}_ids"].T)
                y = scalar[coords]
                np.testing.assert_array_equal(y, data[f"{phase}_y"])
                scores = data[f"{phase}_scores"][:, 1:]
                assert np.all(y > 0) and np.isfinite(scores).all()
                hits = scores.argmax(axis=1) + 1 == y
                if phase == "fit":
                    fit_count[coords] += 1
                    fit_hits[coords] += hits
                else:
                    assert not test_fold[coords].any()
                    test_fold[coords] = fold
                    test_hit[coords] = hits
                target = singleton[coords] & (y == TARGET + 1)
                row[phase] = dict(single_target=int(target.sum()), hits=int(hits[target].sum()))
        folds.append(row)

    used = test_fold > 0
    assert used.sum() == 7855 and np.array_equal(fit_count, 4 * used)
    tables = {}
    for index, name in enumerate(RELEASE_TYPES, 1):
        mask = used & singleton & (scalar == index)
        counts = np.zeros((2, 5), dtype=int)
        np.add.at(counts, (test_hit[mask].astype(int), fit_hits[mask]), 1)
        assert counts.sum() == mask.sum() and counts[1].sum() == test_hit[mask].sum()
        assert counts.sum(axis=0) @ np.arange(5) == fit_hits[mask].sum()
        tables[name] = counts.tolist()

    caps_target, caps_all = [], []
    perfect_choice = test_hit | (fit_hits > 0)
    for row in folds:
        mask = test_fold == row["fold"]
        support = int((mask & (scalar == TARGET + 1)).sum())
        missed = int((mask & singleton & (scalar == TARGET + 1) & ~perfect_choice).sum())
        caps_target.append(1 - Fraction(missed, 5 * support))
        terms = []
        for index in range(1, 6):
            group = mask & (scalar == index)
            terms.append(Fraction(int(perfect_choice[group].sum()), int(group.sum())))
        caps_all.append(sum(terms) / 5)
        row.update(target_support=support, single_target_missed_by_all=missed,
                   best_available_macro_recall=float(caps_all[-1]))
    target_cap, all_cap = sum(caps_target)/5, sum(caps_all)/5
    assert all_cap <= target_cap
    return dict(folds=folds, singleton_counts_by_test_hit_then_fit_hits=tables,
                optimistic_single_target_only=dict(value=float(target_cap), fraction=str(target_cap)),
                best_available_top1_all_ids=dict(value=float(all_cap), fraction=str(all_cap)))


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
    paired = paired_fit_history(tensor, reference_ids)
    for row, original in zip(paired["folds"], report["K_star"]["folds"]):
        assert row["target_support"] == original["target_support"]
        assert row["test"]["hits"] == original["singleton_ranks"][0]
        assert row["test"]["single_target"] == sum(original["singleton_ranks"])
    report["K_star"]["paired_fit_history"] = paired
    return report


if __name__ == "__main__":
    (OUT / "single-target-ranks.json").write_text(json.dumps(inspect(),indent=2)+"\n",encoding="utf-8")
