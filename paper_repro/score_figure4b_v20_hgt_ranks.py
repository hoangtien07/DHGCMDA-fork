"""Separate within-pair type ranking and between-pair association ranking at fixed HGT checkpoints."""
from types import SimpleNamespace

import numpy as np
from sklearn.metrics import roc_auc_score

from check_r4_negative_population import auc_credit, check_scores
from check_r4_within_pair import concordance
from figure4b_v20_population import DATA, HISTORY, OUT, negative_pools
from research_score import digest, mean, read_json, write_json


def auc_contributions(crossed):
    mass_effect = ((crossed["direct_full"] - crossed["full_full"]) +
                   (crossed["direct_direct"] - crossed["full_direct"])) / 2
    type_effect = ((crossed["full_direct"] - crossed["full_full"]) +
                   (crossed["direct_direct"] - crossed["direct_full"])) / 2
    return dict(pair_mass=mass_effect, conditional_type=type_effect)


def score_fold(row, labels, args):
    sources = row["sources"]
    with np.load(OUT / sources["full"]["archive"]) as full:
        ids = {key: full[key] for key in ("train", "val", "test", "test_neg", "test_negs", "val_neg")}
    m, d, target = ids["test"].T
    assert labels[m, d, target].all()
    unknown = ~labels[m, d]
    in_fit = np.zeros(labels.shape[:2], dtype=bool)
    in_fit[tuple(ids["train"][:, :2].T)] = True
    seen = in_fit[m, d]
    masks, _ = negative_pools(ids, labels, args)
    negative_pairs = masks["untyped_pair_excluding_fit"].all(axis=2)
    positive_pairs = np.unique(ids["test"][:, :2], axis=0)
    assert not negative_pairs[tuple(positive_pairs.T)].any()
    truth = np.repeat([1, 0], [len(positive_pairs), int(negative_pairs.sum())])
    result = {}
    factors = {}
    for arm in ("full", "direct"):
        source = sources[arm]
        path, archive = OUT / source["tensor"], OUT / source["archive"]
        assert digest(path) == source["tensor_sha256"] and digest(archive) == source["archive_sha256"]
        meta = read_json(archive.with_suffix(".json"))
        assert meta["selected_epoch"] == row["common_epoch"] and meta["input_sha256"] == digest(DATA)
        scores = np.load(path)
        assert scores.dtype == np.float32
        with np.load(archive) as stored:
            for key in ids:
                np.testing.assert_array_equal(ids[key], stored[key])
            check_scores(scores, stored)
        values = scores[m, d]
        assert np.all(values > 0)
        within = {name: concordance(values[mask], target[mask], unknown[mask]) for name, mask in
                  (("all", np.ones_like(seen)), ("seen", seen), ("unseen", ~seen))}
        # R4 stores existence times softmax over types. Sum in float64 to recover the pair score.
        pair_scores = scores.sum(axis=2, dtype=np.float64)
        assert np.all(pair_scores > 0)
        factors[arm] = (pair_scores[:, :, None], scores / pair_scores[:, :, None])
        pos, neg = pair_scores[tuple(positive_pairs.T)], pair_scores[negative_pairs]
        pair_auc = float(auc_credit(pos, neg).mean())
        np.testing.assert_allclose(pair_auc, roc_auc_score(truth, np.r_[pos, neg]), rtol=0, atol=1e-12)
        result[arm] = dict(within=within, pair_auc=pair_auc)
    # Cross the two stored score factors, holding the positive and negative IDs fixed.
    crossed = {}
    for mass_arm, (mass, _) in factors.items():
        for type_arm, (_, types) in factors.items():
            # Round all four combinations to stored precision, retaining native ties.
            scores = (mass * types).astype(np.float32)
            if mass_arm == type_arm:
                native = np.load(OUT / sources[mass_arm]["tensor"])
                np.testing.assert_array_equal(scores, native)
            auc = float(auc_credit(scores[m, d, target], scores[masks["untyped_pair_excluding_fit"]]).mean())
            if mass_arm == type_arm:
                np.testing.assert_allclose(auc, row["pools"]["untyped_pair_excluding_fit"][mass_arm], atol=1e-12, rtol=0)
            crossed[mass_arm + "_" + type_arm] = auc
    effects = auc_contributions(crossed)
    np.testing.assert_allclose(sum(effects.values()), row["pools"]["untyped_pair_excluding_fit"]["delta"],
                               atol=1e-12, rtol=0)
    return dict(fold=row["fold"], epoch=row["common_epoch"], positive_pairs=len(positive_pairs),
                negative_pairs=int(negative_pairs.sum()), crossed_auc=crossed,
                auc_contributions=effects, **result)


def main():
    source = OUT / "fig4b-hgt-common-negative-populations.json"
    population = read_json(source)
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    with np.load(DATA) as data:
        labels = data["Y"].astype(bool)
    seeds = {}
    for seed, record in population["seeds"].items():
        coverage = np.zeros(labels.shape, dtype=int)
        folds = []
        for i, row in enumerate(record["folds"]):
            assert row["fold"] == i
            with np.load(OUT / row["sources"]["full"]["archive"]) as split:
                np.add.at(coverage, tuple(split["test"].T), 1)
            folds.append(score_fold(row, labels, args))
        np.testing.assert_array_equal(coverage, labels)
        summary = {}
        for arm in ("full", "direct"):
            metrics = []
            for fold in folds:
                within = fold[arm]["within"]
                metrics.append(dict(**{k: v["mean_per_positive"] for k, v in within.items()},
                                    macro_type=within["all"]["macro_type"], pair_auc=fold[arm]["pair_auc"]))
            summary[arm] = mean(metrics)
        summary["direct_minus_full"] = {k: v - summary["full"][k] for k, v in summary["direct"].items()}
        summary["auc_contributions"] = mean([f["auc_contributions"] for f in folds])
        seeds[seed] = dict(folds=folds, mean=summary)
    write_json(OUT / "fig4b-hgt-common-ranks.json", dict(
        population_sha256=digest(source), split_seed=population["split_seed"],
        within="Mean over eligible held-out triplets, ties count half, equal fold weights",
        pair_auc="Unique test pairs per fold vs all untyped pairs excluding fit negatives, sum of stored type scores",
        crossed_auc="Mass from first arm times normalized type score from second, rounded to float32; contributions average both swap orders",
        seeds=seeds))


if __name__ == "__main__":
    main()
