"""Measure the effect of removing held-out IDs from the triplet training-negative sampler."""
import argparse

import numpy as np

from check_r4_score_heads import max_test_f1
from check_table4_test_draw_mask import sample_pairs
from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import SCALAR_FULL_COUNTS, checked_selection
from check_v32_native_triplet import OUT, array_hash, inputs, prep
from check_v32_second_partition import SPLIT_SEED, balanced_metrics, run_fold, score_heads
from research_score import mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS


def samples(args, fold, shape):
    samplers = {"masked": sample_pairs(fold, shape, args)[1],
                "fit_only": sample_pairs({"train": fold["train"]}, shape, args, fit_only=True)[1]}
    masks = {}
    for arm, ids in samplers.items():
        mask = np.zeros(shape, dtype=bool)
        mask[tuple(ids.T)] = True
        assert mask.sum() == len(ids) and not mask[tuple(fold["train"][:, :2].T)].any()
        masks[arm] = mask
    assert len(samplers["masked"]) == len(samplers["fit_only"])
    for split in ("test", "val", "test_neg", "val_neg", "test_negs"):
        assert not masks["masked"][tuple(fold[split].reshape(-1, 3)[:, :2].T)].any()
    return samplers, masks


def exposure_scores(tensor, fold, draws, exposed, threshold, expected):
    pos = fold["test"]
    positive = tensor[tuple(pos.T)]
    pos_exposed = exposed[tuple(pos[:, :2].T)]
    matched, contributions, ceilings = [], [], []
    for ids, row in zip(draws, expected, strict=True):
        negative = tensor[tuple(ids.T)]
        ceiling = max_test_f1(positive, negative)
        assert ceiling + 1e-12 >= row["f1_validation"]
        ceilings.append(ceiling)
        neg_exposed = exposed[tuple(ids[:, :2].T)]
        matched.append(balanced_metrics(positive[~pos_exposed], negative[~neg_exposed], threshold))
        credit = {}
        for px in (False, True):
            p = positive[pos_exposed == px]
            for nx in (False, True):
                n = np.sort(negative[neg_exposed == nx])
                wins = np.searchsorted(n, p, side="left") + np.searchsorted(n, p, side="right")
                credit[f"pos{int(px)}_neg{int(nx)}"] = float(wins.sum() / (2 * len(positive) * len(negative)))
        np.testing.assert_allclose(sum(credit.values()), row["auc"], atol=1e-12, rtol=0)
        contributions.append(credit)
    return dict(common_unexposed=mean(matched), auc_contributions=mean(contributions),
                f1_single_threshold_ceiling=float(np.mean(ceilings)))


def compare_fold(index, prior):
    args, labels, fold, _, target, native, pairs, lookup, contract = inputs(index, SPLIT_SEED)
    samplers, masks = samples(args, fold, target.shape)
    exposed = masks["masked"] | masks["fit_only"]
    assert exposed[tuple(fold["test"][:, :2].T)].any()
    pools = dict(native_draws=native, r4_draws=fold["test_negs"])
    key = f"{SCALAR_FULL_COUNTS}-fold{index}-split{SPLIT_SEED}-selected"
    selected = {}
    metadata = {}
    test = fold["test"]
    test_rows = lookup[tuple(test[:, :2].T)]
    test_types = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])[test[:, 2]]
    test_hit = masks["fit_only"][tuple(test[:, :2].T)]
    test_heads = {}
    assert np.all(test_rows >= 0) and test_hit.any() and (~test_hit).any()
    for arm, suffix in (("masked", ""), ("fit_only", "-fit-only-negatives")):
        meta, archive = load_run(key + suffix)
        metadata[arm] = meta
        assert meta["fit_negative_ids"] == array_hash(samplers[arm]) and meta["fit_negatives"] == len(samplers[arm])
        assert meta["split_sha256"] == contract["split_sha256"] == prior["split_sha256"]
        assert meta["fit_target_sha256"] == array_hash(target)
        np.testing.assert_array_equal(archive["pairs"], pairs)
        best, stop, history = checked_selection(meta)
        if best == 30:
            np.testing.assert_array_equal(archive["epoch30"], archive["selected"])
        scores = {}
        for snapshot, epoch in (("selected", best), ("epoch30", 30)):
            tensor, checked = score_heads(archive[snapshot], pairs, labels, fold, target, pools)
            val = checked["validation"]
            assert val == meta["metrics"][snapshot]["validation"]
            np.testing.assert_allclose(val["aupr"], history[epoch], rtol=0, atol=1e-12)
            scores[snapshot] = {}
            for pool, draws in pools.items():
                primary = checked["pools"][pool]["mean"]
                if arm == "masked":
                    assert primary == prior["scores"][snapshot][pool]
                for metric in PAPER:
                    np.testing.assert_allclose(primary[metric], meta["metrics"][snapshot][pool][metric], atol=1e-12, rtol=0)
                extras = exposure_scores(tensor, fold, draws, exposed, val["threshold"], checked["pools"][pool]["draws"])
                scores[snapshot][pool] = dict(all_test={m: primary[m] for m in PAPER}, **extras)
        selected[arm] = dict(best=best, stop=stop, scores=scores, scores_sha256=meta["scores_sha256"])
        heads = archive["selected"]
        presence = heads[test_rows, 0].astype(float)
        conditional = heads[test_rows, test_types].astype(float)
        test_heads[arm] = dict(existence=presence, conditional_type=conditional, joint=presence * conditional)
    for field in ("code_sha256", "config_sha256", "seed", "view_sha256", "knn_input_sha256", "native_sha256",
                  "type_loss_counts", "type_loss_weights", "fit_target_sha256", "split_arrays_sha256"):
        assert metadata["masked"][field] == metadata["fit_only"][field]
    assert metadata["masked"]["knn_refresh"]["initial_graphs"] == metadata["fit_only"]["knn_refresh"]["initial_graphs"]
    assert metadata["masked"]["scores_sha256"] == prior["scores_sha256"]
    overlap = {}
    for part in ("test", "val"):
        ids = fold[part]
        hit = masks["fit_only"][tuple(ids[:, :2].T)]
        overlap[part] = dict(positive_triplets=len(ids), hit_triplets=int(hit.sum()),
                             hit_pairs=len(np.unique(ids[hit, :2], axis=0)))
    for pool, draws in pools.items():
        overlap[pool] = {arm: float(mask[tuple(draws[:, :, :2].transpose(2, 0, 1))].sum(1).mean())
                         for arm, mask in dict(**masks, either=exposed).items()}
    score_changes = {}
    for group, keep in (("sampled_as_negative", test_hit), ("other", ~test_hit)):
        score_changes[group] = {}
        for head in test_heads["masked"]:
            delta = (test_heads["fit_only"][head] - test_heads["masked"][head])[keep]
            score_changes[group][head] = dict(mean_delta=float(delta.mean()), mean_absolute_delta=float(np.abs(delta).mean()))
    return dict(fold=index, sampled_pairs_per_arm=len(samplers["masked"]), shared_sampled_pairs=int(
        (masks["masked"] & masks["fit_only"]).sum()), exposure=overlap, arms=selected,
        selected_positive_score_changes=score_changes)


def summarize():
    prior = read_json(OUT / "native-scalar-full-count-second-partition.json")
    rows = [compare_fold(i, f) for i, f in enumerate(prior["folds"])]
    assert len(rows) == 5 and [r["fold"] for r in rows] == list(range(5))
    test_positives = sum(r["exposure"]["test"]["positive_triplets"] for r in rows)
    assert test_positives == prior["coverage"]["test_positives"]
    coverage = dict(test_positive_triplets=test_positives,
                    test_positive_triplets_sampled_as_negative=sum(r["exposure"]["test"]["hit_triplets"] for r in rows),
                    sampled_fold_pairs_per_arm=sum(r["sampled_pairs_per_arm"] for r in rows),
                    sampled_fold_pairs_in_both=sum(r["shared_sampled_pairs"] for r in rows))
    averages = {}
    for snapshot in ("selected", "epoch30"):
        averages[snapshot] = {}
        for pool in POOLS:
            result = {}
            for group in ("all_test", "common_unexposed", "auc_contributions"):
                both = {arm: [r["arms"][arm]["scores"][snapshot][pool][group] for r in rows] for arm in ("masked", "fit_only")}
                delta = [{k: b[k] - a[k] for k in a} for a, b in zip(both["masked"], both["fit_only"], strict=True)]
                result[group] = dict(masked=mean(both["masked"]), fit_only=mean(both["fit_only"]), difference=mean(delta),
                                     fit_only_lower_folds={k: sum(r[k] < -1e-12 for r in delta) for k in delta[0]})
            np.testing.assert_allclose(sum(result["auc_contributions"]["difference"].values()),
                                       result["all_test"]["difference"]["auc"], rtol=0, atol=1e-12)
            if snapshot == "selected":
                result["f1_single_threshold_ceiling"] = {
                    arm: float(np.mean([r["arms"][arm]["scores"][snapshot][pool]["f1_single_threshold_ceiling"] for r in rows]))
                    for arm in ("masked", "fit_only")}
                gap = {metric: abs(result["all_test"]["fit_only"][metric] - target) for metric, target in PAPER.items()}
                result["fit_only_absolute_paper_gap"] = gap
                result["fit_only_within_tolerance"] = {metric: value <= prior["tolerance"] for metric, value in gap.items()}
            averages[snapshot][pool] = result
    return dict(split_seed=SPLIT_SEED, coverage=coverage, folds=rows, summary=averages, paper=PAPER,
                tolerance=prior["tolerance"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5))
    cli = parser.parse_args()
    if cli.fold is not None:
        run_fold(cli.fold, fit_only_negatives=True)
    else:
        write_json(OUT / "native-fit-only-negatives-split42.json", summarize())
