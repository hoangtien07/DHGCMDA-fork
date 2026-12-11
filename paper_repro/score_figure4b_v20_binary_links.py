"""Partition the common-epoch no-HGT comparison by the release binary association labels."""
from types import SimpleNamespace

import numpy as np
from sklearn.metrics import roc_auc_score

from check_case_rank_bounds import binary_pairs
from check_r4_negative_population import auc_credit
from check_release_anchors import REVISION, triplets
from figure4b_v20_population import DATA, HISTORY, OUT, negative_pools
from research_score import digest, mean, read_json, write_json
from score_figure4b_v20_hgt_ranks import auc_contributions


def auc(pos, neg):
    pos, neg = pos.ravel(), neg.ravel()
    value = float(auc_credit(pos, neg).mean())
    truth = np.repeat([1, 0], [len(pos), len(neg)])
    np.testing.assert_allclose(value, roc_auc_score(truth, np.r_[pos, neg]), rtol=0, atol=1e-12)
    return value


def score_fold(row, prior, labels, linked, args):
    assert (row["fold"], row["common_epoch"]) == (prior["fold"], prior["epoch"])
    with np.load(OUT / row["sources"]["full"]["archive"]) as ids:
        masks, fit_count = negative_pools(ids, labels, args)
        test = ids["test"]
    eligible = masks["untyped_pair_excluding_fit"].all(axis=2)
    groups = dict(unrecorded=eligible & ~linked, linked_untyped=eligible & linked)
    sizes = {key: int(mask.sum()) for key, mask in groups.items()}
    assert sum(sizes.values()) == int(eligible.sum()) == prior["negative_pairs"]
    pairs = tuple(np.unique(test[:, :2], axis=0).T)
    assert labels[tuple(test.T)].all() and not eligible[pairs].any()
    factors, link_auc = {}, {}
    results = {key: dict(pair_auc={}, crossed_auc={}) for key in groups}
    for arm, src in row["sources"].items():
        path, archive = OUT / src["tensor"], OUT / src["archive"]
        assert digest(path) == src["tensor_sha256"] and digest(archive) == src["archive_sha256"]
        with np.load(archive) as ids:
            np.testing.assert_array_equal(ids["test"], test)
        tensor = np.load(path)
        mass = tensor.sum(axis=2, dtype=np.float64)
        assert (mass > 0).all()
        factors[arm] = (mass[:, :, None], tensor / mass[:, :, None])
        # Separate association task: binary-only links now supply the recorded positives.
        link_auc[arm] = auc(mass[groups["linked_untyped"]], mass[groups["unrecorded"]])
        for key, mask in groups.items():
            results[key]["pair_auc"][arm] = auc(mass[pairs], mass[mask])
        mixture = np.average([r["pair_auc"][arm] for r in results.values()], weights=list(sizes.values()))
        np.testing.assert_allclose(mixture, prior[arm]["pair_auc"], rtol=0, atol=1e-12)
    for a, (mass, _) in factors.items():
        for b, (_, types) in factors.items():
            name = a + "_" + b
            points = (mass * types).astype(np.float32)
            for key, mask in groups.items():
                results[key]["crossed_auc"][name] = auc(points[tuple(test.T)], points[mask])
            mixture = np.average([r["crossed_auc"][name] for r in results.values()], weights=list(sizes.values()))
            np.testing.assert_allclose(mixture, prior["crossed_auc"][name], rtol=0, atol=1e-12)
    for group in results.values():
        crossed = group["crossed_auc"]
        group["contributions"] = auc_contributions(crossed)
        group["triplet_delta"] = crossed["direct_direct"] - crossed["full_full"]
        np.testing.assert_allclose(sum(group["contributions"].values()), group["triplet_delta"], atol=1e-12, rtol=0)
    link_auc["delta"] = link_auc["direct"] - link_auc["full"]
    return dict(fold=row["fold"], epoch=row["common_epoch"], eligible_pairs=sizes, fit_negative_pairs=fit_count,
                linked_untyped_in_fit=int((linked & ~labels.any(2) & ~eligible).sum()),
                groups=results, linked_untyped_as_positive_auc=link_auc)


def main():
    source = OUT / "fig4b-hgt-common-negative-populations.json"
    prior_path = OUT / "fig4b-hgt-common-ranks.json"
    population, prior = read_json(source), read_json(prior_path)
    assert prior["population_sha256"] == digest(source)
    with np.load(DATA) as data:
        labels = data["Y"].astype(bool)
    linked = binary_pairs()
    assert set(map(tuple, np.argwhere(labels) + 1)) == triplets("")
    binary_only = int((linked & ~labels.any(2)).sum())
    assert binary_only == 3932
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    seeds = {}
    for seed, record in population["seeds"].items():
        folds = [score_fold(row, ref, labels, linked, args) for row, ref in
                 zip(record["folds"], prior["seeds"][seed]["folds"], strict=True)]
        assert [f["fold"] for f in folds] == list(range(5))
        assert all(f["eligible_pairs"]["linked_untyped"] + f["linked_untyped_in_fit"] == binary_only for f in folds)
        summary = {}
        for group in folds[0]["groups"]:
            rows = [f["groups"][group] for f in folds]
            summary[group] = {key: mean([r[key] for r in rows]) for key in ("pair_auc", "crossed_auc", "contributions")}
            summary[group]["triplet_delta"] = float(np.mean([r["triplet_delta"] for r in rows]))
        # The paired AUC difference is linear in the shared stratum weights within each fold.
        endpoints = np.array([[g["triplet_delta"] for g in f["groups"].values()] for f in folds])
        mixture_bounds = [float(endpoints.min(axis=1).mean()), float(endpoints.max(axis=1).mean())]
        seeds[seed] = dict(folds=folds, mean=summary, foldwise_mixture_triplet_delta_range=mixture_bounds,
                           linked_untyped_as_positive_auc=mean([f["linked_untyped_as_positive_auc"] for f in folds]))
    write_json(OUT / "fig4b-hgt-binary-links.json", dict(release=REVISION, binary_only_pairs=binary_only,
               split_seed=population["split_seed"], positive_triplets=population["positive_triplets"],
               fit_exclusion="All pair candidates sampled as fit negatives are removed from both strata",
               ranks_sha256=digest(prior_path), population_sha256=digest(source), seeds=seeds))


if __name__ == "__main__":
    main()
