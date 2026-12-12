"""Recover the locked v3.2 score tensors and assess uniform triplet-negative sampling."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir

from filelock import FileLock
import numpy as np
from scipy.stats import hypergeom

from check_v20_release_loss import draw_metrics
from check_v32_knn_selection import SCALAR_FULL_COUNTS
from check_v32_knn_training import AugmentedKNN
from check_v32_native_triplet import OUT, inputs, prep, run
from research_score import binary, digest, mean, read_json, write_json
from score_figure4b_v20_balanced import check_small_draws
from score_v20_release_population import evaluate
from summarize_v32_native_triplet import PAPER, rank_metrics


MATCHED_DRAWS = 512


def paths(index):
    source = OUT / f"{SCALAR_FULL_COUNTS}-fold{index}-split42-selected-fit-only-negatives.npz"
    return source, OUT / f"native-fit-only-split42-fold{index}-population.npy"


def capture(index):
    source, path = paths(index)
    lock_id = sha256(str(path.resolve()).encode()).hexdigest()
    with FileLock(Path(gettempdir()) / f"dhgcmda-{lock_id}.lock"):
        if path.is_file():
            assert digest(source) == read_json(source.with_suffix(".json"))["scores_sha256"]
            with np.load(source) as archive:
                np.testing.assert_array_equal(np.load(path, mmap_mode="r")[tuple(archive["pairs"].T)], archive["selected"])
            return
        population = run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
                         direct_log=True, select_knn=True, recount_type_weights=True, split_seed=42,
                         fit_only_negatives=True, capture_population=True)
        tmp = path.with_suffix(".tmp.npy")
        np.save(tmp, population)
        tmp.replace(path)
        print(f"Verified population scores for fold {index}", flush=True)


def cut_counts(pos, neg):
    cuts = np.unique(pos)
    tp = len(pos) - np.searchsorted(np.sort(pos), cuts)
    fp = len(neg) - np.searchsorted(np.sort(neg), cuts)
    return tp, fp


def tail(parts, levels):
    # Only positive score levels need consideration when maximizing F1. A lower
    # cutoff adding only negatives cannot improve the score; ties enter together.
    per_fold = []
    for (n, size, tp, fp), level in zip(parts, levels, strict=True):
        limit = np.floor(2 * tp / level - n - tp + 1e-9).astype(int)
        feasible = limit >= np.maximum(0, n + fp - size)
        p = hypergeom.cdf(limit[feasible], size, fp[feasible], n)
        assert np.isfinite(p).all()
        per_fold.append(min(1., float(np.maximum(p, 1e-300).sum())))
    return dict(fold_levels=levels.tolist(), marginal_upper=per_fold, upper=min(1., sum(per_fold)),
                best_of_ten_per_fold_upper=min(1., 10 * sum(per_fold)))


def match_negative_types(pos, pos_codes, scores, mask, threshold, seed):
    # Keep the test positives fixed; sample negatives separately within each
    # query type, then score the pooled 1:1 draw with the same global threshold.
    counts = np.bincount(pos_codes, minlength=len(prep.SOURCE_TYPES))
    groups = [scores[:, :, k][mask[:, :, k]] for k in range(len(counts))]
    ordered = np.sort(pos)
    auc = 0.
    fp_pmf = np.array([1.])
    for count, group in zip(counts, groups, strict=True):
        assert 0 < count <= len(group)
        beats = 2 * len(pos) - ordered.searchsorted(group, "left") - ordered.searchsorted(group, "right")
        auc += (count / len(pos)) * (beats.mean() / (2 * len(pos)))
        fp_pmf = np.convolve(fp_pmf, hypergeom.pmf(np.arange(count + 1), len(group), int((group >= threshold).sum()), count))
    np.testing.assert_allclose(fp_pmf.sum(), 1, atol=1e-10, rtol=0)
    tp = int((pos >= threshold).sum())
    f1 = float(fp_pmf @ (2 * tp / (len(pos) + tp + np.arange(len(fp_pmf)))))
    rng = np.random.default_rng(seed)
    simulations = []
    for _ in range(MATCHED_DRAWS):
        neg = np.concatenate([rng.choice(group, int(count), replace=False) for group, count in zip(groups, counts, strict=True)])
        row = rank_metrics(pos, neg, threshold)
        simulations.append([row[k] for k in PAPER])
    center = np.mean(simulations, axis=0)
    se = np.std(simulations, axis=0, ddof=1) / np.sqrt(MATCHED_DRAWS)
    assert abs(center[0] - auc) <= 7 * se[0] and abs(center[2] - f1) <= 7 * se[2]
    return dict(negatives_per_type=counts.tolist(), candidates_per_type=[len(g) for g in groups], seed=seed,
                expected_auc=float(auc), expected_draw_f1=f1, simulated_aupr=float(center[1]), aupr_mc_se=float(se[1]))


def summarize():
    check_small_draws()
    prior = read_json(OUT / "native-fit-only-negatives-split42.json")
    rows, fixed, oracle, ids = [], {}, {}, []
    threshold_target = PAPER["f1_validation"] - .00005
    channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    for i in range(5):
        _, labels, fold, _, _, native, pairs, _, contract = inputs(i, 42)
        source, path = paths(i)
        meta = read_json(source.with_suffix(".json"))
        assert meta["split_sha256"] == contract["split_sha256"] and meta["scores_sha256"] == digest(source)
        assert meta["release_channels"] == list(prep.RELEASE_TYPES)
        population = np.load(path, mmap_mode="r")
        assert population.shape == (*labels.shape[:2], 6)
        with np.load(source) as archive:
            np.testing.assert_array_equal(archive["pairs"], pairs)
            np.testing.assert_array_equal(population[tuple(pairs.T)], archive["selected"])
        scores = population[:, :, :1] * population[:, :, channels]
        val = np.vstack((fold["val"], fold["val_neg"]))
        validation = binary(np.arange(len(val)) < len(fold["val"]), scores[tuple(val.T)], drop_intermediate=False)
        assert validation == meta["metrics"]["selected"]["validation"]
        threshold = validation["threshold"]
        pos = scores[tuple(fold["test"].T)]
        ids.extend(np.ravel_multi_index(fold["test"].T, labels.shape))
        for name, draws in (("native_draws", native), ("r4_draws", fold["test_negs"])):
            rescore = draw_metrics(pos, scores[tuple(draws.transpose(2, 0, 1))], threshold)
            for m in PAPER:
                np.testing.assert_allclose(rescore[m], meta["metrics"]["selected"][name][m], rtol=0, atol=1e-12)
        typed = labels.any(2)[:, :, None]
        unknown = ~labels
        masks = dict(all_unknown=unknown, unrecorded_pair=unknown & ~typed, other_type_on_recorded_pair=unknown & typed)
        pools, matched = {}, {}
        for name, mask in masks.items():
            neg = scores[mask]
            row = evaluate(pos, neg, threshold)
            n, size = len(pos), len(neg)
            tp, fp = cut_counts(pos, neg)
            row["max_balanced_population_f1"] = float(np.max(2 * tp / (n + tp + n * fp / size)))
            pools[name] = row
            fixed.setdefault(name, []).append((n, size, np.array([row["tp"]]), np.array([row["above_threshold"]])))
            oracle.setdefault(name, []).append((n, size, tp, fp))
            if name in ("all_unknown", "unrecorded_pair"):
                seed = 10000 + 2 * i + int(name == "unrecorded_pair")
                matched[name] = match_negative_types(pos, fold["test"][:, 2], scores, mask, threshold, seed)
        strata = [pools[k] for k in ("unrecorded_pair", "other_type_on_recorded_pair")]
        assert sum(r["candidates"] for r in strata) == pools["all_unknown"]["candidates"]
        np.testing.assert_allclose(np.average([r["expected_auc"] for r in strata], weights=[r["candidates"] for r in strata]),
                                   pools["all_unknown"]["expected_auc"], rtol=0, atol=1e-12)
        rows.append(dict(fold=i, epoch=meta["best_epoch"], validation_threshold=threshold, matched_pairs=len(pairs),
                         source_sha256=meta["scores_sha256"], split_sha256=meta["split_sha256"], population_sha256=digest(path),
                         pools=pools, matched_types=matched))
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    assert len(ids) == prior["coverage"]["test_positive_triplets"]
    summaries = {}
    for name in fixed:
        items = [r["pools"][name] for r in rows]
        metrics = mean([{k: row[k] for k in ("expected_auc", "expected_draw_aupr", "expected_draw_f1",
                                               "max_balanced_population_f1", "max_draw_f1")} for row in items])
        for key, parts, center in (("validation_threshold", fixed[name], "expected_draw_f1"),
                                   ("best_test_threshold", oracle[name], "max_balanced_population_f1")):
            levels = np.array([row[center] for row in items]) + (threshold_target - metrics[center])
            assert (levels > 0).all() and abs(levels.mean() - threshold_target) < 1e-12
            metrics[key] = tail(parts, levels)
        summaries[name] = metrics
    mix = np.mean([max(r["pools"][s]["expected_auc"] for s in ("unrecorded_pair", "other_type_on_recorded_pair")) for r in rows])
    matched_summary = {}
    for name in rows[0]["matched_types"]:
        items = [row["matched_types"][name] for row in rows]
        metrics = mean([{k: v[k] for k in ("expected_auc", "expected_draw_f1", "simulated_aupr")} for v in items])
        metrics["aupr_mc_se"] = float(np.linalg.norm([v["aupr_mc_se"] for v in items]) / len(items))
        matched_summary[name] = metrics
    write_json(OUT / "native-fit-only-negative-population.json", dict(split_seed=42, paper=PAPER, test_positives=len(ids),
               f1_rounding_lower=threshold_target, best_expected_auc_over_pair_stratum_mixtures=float(mix), folds=rows, summary=summaries,
               types=prep.SOURCE_TYPES, matched_draws_per_fold=MATCHED_DRAWS, matched_type_summary=matched_summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5))
    index = parser.parse_args().fold
    if index is None:
        summarize()
    else:
        capture(index)
