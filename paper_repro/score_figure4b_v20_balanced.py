"""Balanced-population and expected finite-draw PR-AUC and F1 at the locked R4 checkpoints."""
import argparse
from itertools import combinations
from types import SimpleNamespace

import numpy as np
from scipy.stats import hypergeom
from sklearn.metrics import auc, f1_score, precision_recall_curve

from figure4b_v20_population import DATA, HISTORY, OUT, load_reference, negative_pools
from research_score import digest, mean, read_json, write_json


def balanced_metrics(pos, neg, threshold):
    n, size = len(pos), len(neg)
    assert n <= size
    levels, counts = np.unique(pos, return_counts=True)
    neg = np.sort(neg)
    # The trapezoid gains area only at score levels that contain positives.
    tp_ge = np.cumsum(counts[::-1])[::-1]
    tp = np.r_[tp_ge - counts, tp_ge][:, None]
    fp_population = np.r_[size - neg.searchsorted(levels, side="right"),
                          size - neg.searchsorted(levels, side="left")][:, None]

    def precision(fp):
        total = tp + fp
        return np.divide(tp, total, where=total != 0, out=np.ones(total.shape))

    def area(prec):
        before, after = np.split(prec, 2)
        return float(np.dot(counts, before + after) / (2 * n))

    weighted_aupr = area(precision(n * fp_population / size).ravel())
    # Uniform sampling without replacement gives a hypergeometric FP count
    # at each endpoint. Linearity of expectation suffices across endpoints.
    k = np.arange(n + 1)
    pmf = np.exp(hypergeom.logpmf(k, size, fp_population, n))
    mass = pmf.sum(axis=1, keepdims=True)
    np.testing.assert_allclose(mass, 1, rtol=0, atol=3e-8)
    expected_aupr = area(((pmf / mass) * precision(k)).sum(axis=1))
    hits = int((pos >= threshold).sum())
    fp_total = int(size - neg.searchsorted(threshold, side="left"))
    weighted_f1 = 2 * hits / (n + hits + n * fp_total / size)
    expected_f1 = np.dot(hypergeom.pmf(k, size, fp_total, n), 2 * hits / (n + hits + k))
    truth = np.repeat([True, False], [n, size])
    weights = np.repeat(np.array([size, n], dtype=np.float64), [n, size])
    scores = np.r_[pos, neg]
    p, r, _ = precision_recall_curve(truth, scores, sample_weight=weights)
    np.testing.assert_allclose([weighted_aupr, weighted_f1],
                               [auc(r, p), f1_score(truth, scores >= threshold, sample_weight=weights)],
                               rtol=0, atol=1e-12)
    return dict(weighted_aupr=weighted_aupr, expected_draw_aupr=expected_aupr,
                weighted_f1=weighted_f1, expected_draw_f1=float(expected_f1))


def check_small_draws():
    # Include ties, a negative above the highest positive, and empty predictions.
    for pos, neg, threshold in (([3, 2, 2], [4, 3, 2, 1, 0], 2), ([1, 1], [1, 1, 1], 2)):
        pos, neg = np.array(pos), np.array(neg)
        metrics = balanced_metrics(pos, neg, threshold)
        truth = np.repeat([True, False], len(pos))
        draws = []
        for sample in combinations(neg, len(pos)):
            scores = np.concatenate((pos, sample))
            p, r, _ = precision_recall_curve(truth, scores)
            draws.append((auc(r, p), f1_score(truth, scores >= threshold)))
        np.testing.assert_allclose(np.mean(draws, axis=0),
                                   [metrics["expected_draw_aupr"], metrics["expected_draw_f1"]],
                                   atol=1e-12, rtol=0)


def main(direct_hgt_bypass=False):
    check_small_draws()
    prefix = "fig4b-hgt" if direct_hgt_bypass else "fig4b"
    other_arm = "direct" if direct_hgt_bypass else "matched"
    population_path = OUT / f"{prefix}-common-negative-populations.json"
    population, common = read_json(population_path), load_reference(direct_hgt_bypass)
    assert common["common_epoch_sha256"] == population["common_epoch_sha256"]
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    with np.load(DATA) as data:
        labels = data["Y"].astype(bool)
    seeds = {}
    for seed, record in population["seeds"].items():
        rows = []
        for fold, previous in zip(record["folds"], common["seeds"][seed]["folds"], strict=True):
            assert (fold["fold"], fold["common_epoch"]) == (previous["fold"], previous["common_epoch"])
            sources = fold["sources"]
            with np.load(OUT / sources["full"]["archive"]) as split:
                ids = dict(split)
            masks, fit_count = negative_pools(ids, labels, args)
            assert fit_count == fold["fit_negative_pairs"]
            pools = {}
            for arm, source in sources.items():
                path = OUT / source["tensor"]
                assert digest(path) == source["tensor_sha256"]
                archive = OUT / source["archive"]
                meta = read_json(archive.with_suffix(".json"))
                assert digest(archive) == source["archive_sha256"] == meta["scores_sha256"]
                assert digest(DATA) == meta["input_sha256"]
                threshold = previous["thresholds"][arm]
                assert threshold == meta["val_threshold"]
                tensor = np.load(path)
                pos = tensor[tuple(ids["test"].T)]
                for pool, mask in masks.items():
                    if pool == "unknown_type_on_typed_pair":
                        continue
                    assert int(mask.sum()) == fold["pools"][pool]["candidates"]
                    result = pools.setdefault(pool, {})
                    result[arm] = balanced_metrics(pos, tensor[mask], threshold)
            for result in pools.values():
                result["delta"] = {k: val - result["full"][k] for k, val in result[other_arm].items()}
            rows.append(dict(fold=fold["fold"], epoch=fold["common_epoch"], positives=fold["n_test"],
                             thresholds=previous["thresholds"], pools=pools))
        summary = {name: {arm: mean([row["pools"][name][arm] for row in rows])
                          for arm in ("full", other_arm, "delta")} for name in rows[0]["pools"]}
        seeds[seed] = dict(folds=rows, mean=summary)
    write_json(OUT / f"{prefix}-common-balanced-pr-f1.json", dict(
        population_sha256=digest(population_path), common_epoch_sha256=common["common_epoch_sha256"],
        weighted="Equal total mass for fixed test positives and all eligible negatives within each fold",
        expected_draw="Uniform draw without replacement, one negative per fixed test positive",
        aupr="Trapezoidal PR area, tied scores grouped", f1="Arm-specific archived validation threshold",
        figure_delta=common["figure_delta"], positive_triplets=population["positive_triplets"],
        split_seed=args.seed, seeds=seeds))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct-hgt-bypass", action="store_true", help="Compare direct no-HGT with full R4")
    main(parser.parse_args().direct_hgt_bypass)
