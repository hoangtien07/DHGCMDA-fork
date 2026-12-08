"""Audit target-channel ranks and discrimination at fixed endpoints on the four K* arms."""
import json

import numpy as np

from check_v20_view_routing import digest, write_json
from prepare_v32 import DATASET, RELEASE_TYPES, SOURCE_TYPES, sha
from score_v32_head_optimizer import ROOT, OUT, score_paths

TARGET = RELEASE_TYPES.index("target")


def ranks_and_gaps(rank, gap):
    return dict(n=len(rank), rank_counts=np.bincount(rank, minlength=6)[1:].tolist(),
                gap_quartiles=np.quantile(gap, [0.25, 0.5, 0.75]).tolist(),
                gap_at_most_001=int((gap <= .01).sum()), gap_at_most_005=int((gap <= .05).sum()))


def matched_scores(focal, others, ids, score, truth):
    # Match on one endpoint at a time. Keep the same focal IDs for all three contrasts.
    concordance = []
    disease_mix_reference = []
    pair_counts = np.zeros(3, dtype=int)
    for i in np.flatnonzero(focal):
        groups = (others, others & (ids[:, 0] == ids[i, 0]), others & (ids[:, 1] == ids[i, 1]))
        if not all(mask.any() for mask in groups):
            continue
        row = []
        for j, mask in enumerate(groups):
            other = score[mask]
            row.append(((score[i] > other).sum() + .5 * (score[i] == other).sum()) / len(other))
            pair_counts[j] += len(other)
        concordance.append(row)
        # Compare against all diseases while retaining this disease's comparator class proportions.
        disease_classes, counts = np.unique(truth[groups[2]], return_counts=True)
        class_wins = []
        for label in disease_classes:
            other = score[others & (truth == label)]
            class_wins.append(np.mean((score[i] > other) + .5 * (score[i] == other)))
        disease_mix_reference.append(np.average(class_wins, weights=counts))
    return dict(eligible=len(concordance), comparators=int(others.sum()),
                comparison_counts=pair_counts.tolist(),
                all_diseases_with_matched_class_mix=float(np.mean(disease_mix_reference)),
                mean_win_probability=np.mean(concordance, axis=0).tolist())


def inspect():
    file = ROOT.parents[1] / DATASET / "Y_multilabel.npy"
    tensor = np.load(file)
    source_hash = json.loads((ROOT.parent / "data/manifest.json").read_bytes())["data"]["source_sha256"][file.name]
    assert sha(file) == source_hash
    tensor = tensor[..., [SOURCE_TYPES.index(t) for t in RELEASE_TYPES]]
    old = json.loads((ROOT / "type-graph/single-target-ranks.json").read_bytes())
    factorial = json.loads((OUT / "head-optimizer-summary.json").read_bytes())
    folds = []
    seen = set()
    for n in range(1, 6):
        paths = score_paths(n)
        if n > 2:
            paths = {"8-AdamW": paths["8-AdamW"]}
        with np.load(paths["8-AdamW"][0]) as base:
            ids, truth = base["test_pos"], base["truth_pos"]
        keys = set(map(tuple, ids.tolist()))
        assert len(keys) == len(ids) == 1571 and seen.isdisjoint(keys)
        seen.update(keys)
        labels = tensor[tuple(ids.T)]
        np.testing.assert_array_equal(truth, (labels * np.arange(1, 6)).max(axis=1))
        focal = truth == TARGET + 1
        single = labels.sum(axis=1) == 1
        others = single & ~focal
        arms, all_ranks, all_gaps = {}, [], []
        for name, (path, evidence) in paths.items():
            with np.load(path) as data:
                np.testing.assert_array_equal(data["test_pos"], ids)
                np.testing.assert_array_equal(data["truth_pos"], truth)
                raw = data["score_pos"]
                assert digest(raw) == json.loads(evidence.read_bytes())["arrays"]["score_pos"]["sha256"]
            scores = raw[:, 1:].astype(float)
            assert np.isfinite(scores).all() and (scores >= 0).all() and (scores <= 1).all()
            np.testing.assert_allclose(scores.sum(1), 1, atol=3e-7, rtol=0)
            target = scores[:, TARGET]
            competitors = np.delete(scores[focal], TARGET, axis=1)
            assert not np.any(competitors == target[focal, None])
            rank = 1 + np.sum(competitors > target[focal, None], axis=1)
            gap = scores[focal].max(1) - target[focal]
            alone = single[focal]
            arms[name] = dict(all=ranks_and_gaps(rank, gap), singleton=ranks_and_gaps(rank[alone], gap[alone]),
                              matched=matched_scores(focal & single, others, ids, target, truth))
            if name == "8-AdamW":
                assert arms[name]["singleton"]["rank_counts"] == old["K_star"]["folds"][n-1]["singleton_ranks"]
            all_ranks.append(rank)
            all_gaps.append(gap)
        best_rank = np.min(all_ranks, axis=0)
        best_gap = np.min(all_gaps, axis=0)
        row = dict(fold=n, arms=arms)
        if n <= 2:
            assert (best_rank == 1).sum() == factorial["folds"][n-1]["oracle_tp"][TARGET]
            missed = best_rank > 1
            row.update(best=ranks_and_gaps(best_rank, best_gap),
                       best_singleton=ranks_and_gaps(best_rank[alone], best_gap[alone]),
                       all_missed=ranks_and_gaps(best_rank[missed], best_gap[missed]))
        folds.append(row)
    assert len(seen) == 7855
    return dict(order_of_comparisons=["all other singletons", "same miRNA", "same disease"],
                type_order=RELEASE_TYPES, folds=folds)


if __name__ == "__main__":
    write_json(OUT / "target-neighbors.json", inspect())
