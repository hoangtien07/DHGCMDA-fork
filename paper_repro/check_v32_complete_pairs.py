"""Extend the five frozen K-star score sets to all positive pairs without refitting."""
import json

from check_v32_epoch_selection import CONTROL, HERE, final_scores
from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES
from research_score import spld_metrics
from score_type_graph import metrics
from scipy.optimize import linear_sum_assignment
import numpy as np
import torch

OUT = HERE / "evidence/type-graph"


def summarize(y, scores, multilabel):
    type_scores = scores[:, 1:]
    assert np.all((type_scores == type_scores.max(1, keepdims=True)).sum(1) == 1)
    scalar = metrics(y, scores)
    return dict(scalar={k: scalar[k] for k in ("precision", "recall", "f1")},
                multilabel=spld_metrics(multilabel, scores[:, 1:]))


def main():
    torch.set_num_threads(2)
    truth = np.load(HERE.parent / "v3.2_spld_paper/Y_multilabel.npy").astype(bool)
    truth = truth[..., [SOURCE_TYPES.index(k) for k in RELEASE_TYPES]]
    remaining = truth.any(axis=2)
    assert remaining.sum() == 8735 and truth.sum() == 11748
    for fold in range(1, 6):
        with np.load(CONTROL / f"fold{fold}-A.npz") as old:
            ids = old["test_ids"]
            assert len(np.unique(ids, axis=0)) == 1571 and remaining[tuple(ids.T)].all()
            remaining[tuple(ids.T)] = False
    extra = np.argwhere(remaining)
    assert len(extra) == 880
    slots = np.repeat(np.arange(5), 176)
    assignment = np.random.default_rng(1234).permutation(slots)
    new_truth = truth[tuple(extra.T)]
    new_y = (new_truth * np.arange(1, 6)).max(1)
    rows, new_scores, correct, recall_caps = [], [], [], []
    original_hits = 0
    for i in range(5):
        y, scores = final_scores(i + 1, extra)
        np.testing.assert_array_equal(y, new_y)
        new_scores.append(scores)
        correct.append(scores[:, 1:].argmax(1) + 1 == y)
        take = assignment == i
        with np.load(CONTROL / f"fold{i+1}-A.npz") as old:
            assert not remaining[tuple(old["fit_ids"].T)].any()
            old_truth = truth[tuple(old["test_ids"].T)]
            np.testing.assert_array_equal(old["test_y"], (old_truth * np.arange(1, 6)).max(1))
            old_stats = metrics(old["test_y"], old["test_scores"])
            original_hits += sum(old_stats["tp"])
            # Each class separately gets all available correct extra predictions,
            # up to the fold's 176 slots, and no extra errors.
            gain = np.bincount(new_y[correct[-1]], minlength=6)[1:].clip(max=176)
            recall_caps.append(np.mean((old_stats["tp"] + gain) / (old_stats["support"] + gain)))
            original = summarize(old["test_y"], old["test_scores"], old_truth)
            completed = summarize(np.r_[old["test_y"], y[take]], np.vstack([old["test_scores"], scores[take]]),
                                  np.vstack([old_truth, new_truth[take]]))
            rows.append(dict(original=original, completed=completed))

    # Exactly one model per extra ID, exactly 176 slots per model.
    cost = np.asarray(correct).T[:, slots].astype(int)
    ends = []
    for maximize in (False, True):
        row, col = linear_sum_assignment(cost, maximize=maximize)
        assert len(row) == 880 and np.all(np.bincount(slots[col]) == 176)
        ends.append(int(cost[row, col].sum()))
    average = {part: {rule: {k: np.mean([r[part][rule][k] for r in rows])
                             for k in rows[0][part][rule]} for rule in rows[0][part]}
               for part in ("original", "completed")}
    assigned_hits = int(np.asarray(correct)[assignment, np.arange(880)].sum())
    result = dict(seed=1234, folds=rows, mean=average, original_scalar_hits=original_hits,
                  assigned_extra_hits=assigned_hits, extra_ids_by_models_correct=
                  np.bincount(np.sum(correct, axis=0), minlength=6).tolist(),
                  attainable_extra_scalar_hits=ends,
                  attainable_full_accuracy=[(original_hits+h)/8735 for h in ends],
                  upper_mean_fold_macro_recall=float(np.mean(recall_caps)))
    assert ends[0] <= assigned_hits <= ends[1]
    assert average["completed"]["scalar"]["recall"] <= result["upper_mean_fold_macro_recall"]
    np.savez_compressed(OUT / "complete-pair-scores.npz", ids=extra, assigned_fold=assignment+1,
                        scalar=new_y, multilabel=new_truth, scores=np.stack(new_scores))
    (OUT / "complete-pairs.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
