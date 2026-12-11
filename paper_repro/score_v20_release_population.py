"""Table 4 v2.0 metrics under uniform sampling of unknown triplets at frozen release scores."""

import argparse
import numpy as np
from scipy.stats import hypergeom
from sklearn.metrics import roc_auc_score

from check_case_rank_bounds import binary_pairs
from check_r4_negative_population import auc_credit
from check_r4_score_heads import max_test_f1
from check_v20_release_loss import draw_metrics
from check_v20_release_triplet import CV, archive_path, array_hash, inputs, native_draws, sample_pairs
from research_score import binary, digest, mean, read_json, write_json
from score_figure4b_v20_balanced import balanced_metrics, check_small_draws


F1_LOWER = 0.92775  # Lower edge when rounding the five-fold mean to 0.9278.


def evaluate(pos, neg, threshold):
    n, size = len(pos), len(neg)
    metrics = balanced_metrics(pos, neg, threshold)
    credit = auc_credit(pos, neg)
    auc = float(credit.mean())
    truth = np.arange(n + size) < n
    np.testing.assert_allclose(auc, roc_auc_score(truth, np.r_[pos, neg]), rtol=0, atol=1e-12)
    tp, fp = int((pos >= threshold).sum()), int((neg >= threshold).sum())
    min_fp = max(0, n - (size - fp))
    return dict(candidates=size, above_threshold=fp, positives=n, tp=tp, expected_auc=auc,
                auc_draw_sd=float(np.sqrt((1 - n / size) * credit.var(ddof=1) / n)),
                max_draw_f1=2 * tp / (n + tp + min_fp), **metrics)


def f1_tail_bound(rows):
    # If the average reaches the target, at least one fold exceeds its allocated
    # level. The union bound requires only the marginal sampling law in each fold.
    means = np.array([r["expected_draw_f1"] for r in rows])
    targets = means + (F1_LOWER - means.mean())
    tails = []
    for row, target in zip(rows, targets):
        n, tp = row["positives"], row["tp"]
        k = np.arange(n + 1)
        eligible = 2 * tp / (n + tp + k) >= target - 1e-12
        max_fp = int(eligible.sum()) - 1
        min_fp = max(0, n + row["above_threshold"] - row["candidates"])
        p = hypergeom.cdf(max_fp, row["candidates"], row["above_threshold"], n)
        tails.append(max(1e-300, float(p)) if max_fp >= min_fp else 0.0)
    upper = min(1.0, sum(tails))
    if np.mean([r["max_draw_f1"] for r in rows]) < F1_LOWER - 1e-12:
        upper = 0.0
    return dict(fold_levels=targets.tolist(), marginal_upper=tails, probability_upper=upper)


def summarize(compare_heads=False):
    check_small_draws()
    known = binary_pairs()
    joint_path = CV / "population-sampling.json"
    if compare_heads:
        baseline = read_json(joint_path)
        archived_draws = read_json(CV / "summary.json")
    folds = []
    test_ids = []
    for index in range(5):
        data, args, fold, split = inputs(index)
        labels = data["Y"].astype(bool)
        typed = labels.any(axis=2)
        assert not (typed & ~known).any()
        source = archive_path("bundled", index)
        reference = read_json(source.with_suffix(".json"))
        path = CV / f"bundled-fold{index}-population.npy"
        meta = read_json(path.with_suffix(".json"))
        assert digest(path) == meta["tensor_sha256"]
        assert digest(source) == reference["scores_sha256"] == meta["source_sha256"]
        assert split["scores_sha256"] == meta["split_sha256"] == reference["split_sha256"]
        assert meta["epoch"] == reference["selected_epoch"] and meta["fold"] == index
        heads = np.load(path, mmap_mode="r")
        with np.load(source) as saved:
            np.testing.assert_array_equal(heads[tuple(saved["pairs"].T)], saved["selected"])
        joint = heads[:, :, :1] * heads[:, :, 1:]
        scores = np.broadcast_to(heads[:, :, :1], joint.shape) if compare_heads else joint
        pos = scores[tuple(fold["test"].T)]
        assert labels[tuple(fold["test"].T)].all()
        test_ids.append(np.ravel_multi_index(fold["test"].T, labels.shape))
        val = np.vstack([fold["val"], fold["val_neg"]])
        truth = np.arange(len(val)) < len(fold["val"])
        val_joint = binary(truth, joint[tuple(val.T)], drop_intermediate=False)
        assert val_joint == reference["metrics"]["selected"]["validation"]
        validation = binary(truth, scores[tuple(val.T)], drop_intermediate=False) if compare_heads else val_joint
        threshold = validation["threshold"]

        _, fit_neg = sample_pairs(fold, labels.shape[:2], args)
        assert array_hash(fit_neg) == reference["negative_ids"]
        protected = np.ones_like(known)
        protected[tuple(fit_neg.T)] = False
        unknown = ~labels
        train = fold["train"]
        seen_m = np.bincount(train[:, 0], minlength=known.shape[0]) > 0
        seen_d = np.bincount(train[:, 1], minlength=known.shape[1]) > 0
        both_seen = seen_m[:, None] & seen_d[None, :]
        masks = dict(all_unknown=unknown, excluding_fit_negatives=unknown & protected[:, :, None],
                     untyped_pair=unknown & ~typed[:, :, None], no_binary_link=unknown & ~known[:, :, None],
                     binary_only=unknown & (known & ~typed)[:, :, None], other_type=unknown & typed[:, :, None],
                     both_endpoints_in_fit=unknown & both_seen[:, :, None])
        strata = ["no_binary_link", "binary_only", "other_type"]
        np.testing.assert_array_equal(sum(masks[k].astype(int) for k in strata), unknown.astype(int))
        pools = {k: evaluate(pos, scores[mask], threshold) for k, mask in masks.items()}
        recovered_auc = sum(pools[k]["expected_auc"] * pools[k]["candidates"] for k in strata) / unknown.sum()
        np.testing.assert_allclose(recovered_auc, pools["all_unknown"]["expected_auc"], rtol=0, atol=1e-12)
        folds.append(dict(fold=index, epoch=meta["epoch"], matched_pairs=meta["matched_pairs"],
                          threshold=threshold, tensor_sha256=meta["tensor_sha256"], pools=pools))
        if compare_heads:
            previous = baseline["folds"][index]
            assert (previous["fold"], previous["epoch"], previous["tensor_sha256"], previous["threshold"]) == (
                index, meta["epoch"], meta["tensor_sha256"], val_joint["threshold"])
            positive_joint = joint[tuple(fold["test"].T)]
            deltas = {}
            for pool, mask in masks.items():
                joint_row = previous["pools"][pool]
                current = pools[pool]
                for key in ("candidates", "positives"):
                    assert current[key] == joint_row[key]
                keys = ("expected_auc", "expected_draw_aupr", "expected_draw_f1")
                changes = {k: current[k] - joint_row[k] for k in keys}
                credit = auc_credit(pos, scores[mask]) - auc_credit(positive_joint, joint[mask])
                np.testing.assert_allclose(credit.mean(), changes["expected_auc"], atol=1e-12, rtol=0)
                deltas[pool] = changes
            draws = {}
            for pool, ids in (("r4_draws", fold["test_negs"]),
                              ("native_draws", native_draws(index, fold["test"], labels.shape))):
                neg = scores[tuple(ids.transpose(2, 0, 1))]
                draws[pool] = draw_metrics(pos, neg, threshold)
                oracle = [max_test_f1(pos, values) for values in neg]
                draws[pool].update(mean_best_test_f1=float(np.mean(oracle)), best_test_f1=max(oracle))
                prior = draw_metrics(positive_joint, joint[tuple(ids.transpose(2, 0, 1))], val_joint["threshold"])
                for key, value in prior.items():
                    np.testing.assert_allclose(value, reference["metrics"]["selected"][pool][key], atol=1e-12, rtol=0)
            np.testing.assert_allclose(draws["r4_draws"]["auc"], archived_draws["folds"][index]["auc_existence_only"],
                                       atol=1e-12, rtol=0)
            folds[-1].update(validation=validation, joint_threshold=val_joint["threshold"],
                             existence_minus_joint=deltas, existence_draw_means=draws)

    np.testing.assert_array_equal(np.sort(np.concatenate(test_ids)), np.flatnonzero(labels))
    summaries = {}
    for pool in folds[0]["pools"]:
        rows = [f["pools"][pool] for f in folds]
        keys = ("expected_auc", "expected_draw_aupr", "expected_draw_f1", "max_draw_f1")
        summaries[pool] = dict(mean=mean([{k: r[k] for k in keys} for r in rows]),
                               f1_tail=f1_tail_bound(rows))
    max_mixture_auc = np.mean([max(f["pools"][s]["expected_auc"] for s in strata) for f in folds])
    result = dict(f1_rounding_lower=F1_LOWER, folds=folds, pools=summaries,
                  max_stratum_mixture_auc=float(max_mixture_auc))
    if compare_heads:
        result.update(
            score="Pair existence, broadcast to four CSV types; same triplet IDs and joint-selected epochs",
            joint_reference_sha256=digest(joint_path),
            existence_minus_joint={k: mean([f["existence_minus_joint"][k] for f in folds]) for k in summaries},
            existence_draw_means={k: mean([f["existence_draw_means"][k] for f in folds])
                                  for k in ("r4_draws", "native_draws")},
            best_test_f1_with_draw_choice=float(np.mean([
                max(pool["best_test_f1"] for pool in f["existence_draw_means"].values()) for f in folds
            ])),
        )
    write_json(CV / "population-existence-vs-joint.json" if compare_heads else joint_path, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-heads", action="store_true", help="Rescore the same triplets with pair existence.")
    summarize(parser.parse_args().compare_heads)
