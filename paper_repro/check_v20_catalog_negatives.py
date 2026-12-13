"""Rescore frozen v2 triplet checkpoints after excluding candidates recorded in HMDD."""
from collections import defaultdict

import numpy as np

from check_case_other_pmids import old_records
from check_case_rank_bounds import TYPES
from check_case_universes import SNAPSHOT, disease_key, raw_records
from check_release_anchors import names_by_id, triplets
from check_table4_pooled_folds import load_fold
from check_v20_release_triplet import CV
from research_score import digest, mean, read_json, write_json
from score_v20_release_population import evaluate
from summarize_v32_native_triplet import POOLS, rank_metrics


def project(labels):
    mir = {n: i - 1 for i, n in names_by_id("miRNA name.xls").items()}
    diseases = defaultdict(list)
    for i, name in names_by_id("disease name.xls").items():
        diseases[disease_key(name)].append(i - 1)
    assert (len(mir), sum(map(len, diseases.values())), len(TYPES)) == labels.shape
    ambiguous = {n: [i + 1 for i in ids] for n, ids in diseases.items() if len(ids) > 1}
    unambiguous = np.ones(labels.shape[1], dtype=bool)
    for ids in ambiguous.values():
        unambiguous[np.array(ids) - 1] = False
    prefix = "HMDD_data/MDAv3.2/v3_"
    old = np.zeros_like(labels)
    current = np.zeros_like(labels)
    pairs = np.zeros(labels.shape[:2], dtype=bool)
    for k, kind in enumerate(TYPES):
        for catalog, records in ((current, raw_records(prefix, kind)), (old, old_records(kind))):
            for name, disease, _ in records:
                if name in mir and disease in diseases:
                    catalog[mir[name], diseases[disease], k] = True
    for name, disease, _ in raw_records(prefix, "alldata"):
        if name in mir and disease in diseases:
            pairs[mir[name], diseases[disease]] = True
    assert not (current.any(axis=2) & ~pairs).any()
    swap = [0, 1, 3, 2]
    historical = current[:, :, swap]
    clean = unambiguous[None, :, None]
    masks = dict(release_types=current & clean, historical_types=historical & clean,
                 historical_including_ambiguous=historical,
                 historical_absent_from_old=historical & ~old[:, :, swap] & clean,
                 any_v32_pair=np.broadcast_to(pairs[:, :, None], labels.shape))
    return {name: mask & ~labels for name, mask in masks.items()}, ambiguous


def metrics(pos, neg, threshold):
    result = rank_metrics(pos, neg, threshold)
    return {name: result[name] for name in ("auc", "aupr", "f1_validation")}


def run():
    labels = np.zeros((495, 383, 4), dtype=bool)
    labels[tuple((np.array(list(triplets(""))) - 1).T)] = True
    assert labels.sum() == 1679
    masks, ambiguous = project(labels)
    masks["baseline"] = np.zeros_like(labels)
    prior = read_json(CV / "population-sampling.json")
    folds = []
    unique_hits = {s: {p: set() for p in POOLS} for s in masks}
    for f in range(5):
        row, ids = load_fold("v20", f)
        np.testing.assert_array_equal(ids, np.flatnonzero(labels))
        path = CV / f"bundled-fold{f}-population.npy"
        ref = prior["folds"][f]
        assert digest(path) == ref["tensor_sha256"] and row["threshold"] == ref["threshold"]
        heads = np.load(path, mmap_mode="r")
        joint = heads[:, :, :1] * heads[:, :, 1:]
        pos, threshold = row["pos"], row["threshold"]
        np.testing.assert_array_equal(joint.ravel()[row["ids"]], pos)
        for draw in row["draws"].values():
            np.testing.assert_array_equal(joint.ravel()[draw["ids"]], draw["scores"])
        groups = {}
        for name, mask in masks.items():
            draws = {}
            for pool, draw in row["draws"].items():
                excluded = mask.ravel()[draw["ids"]]
                unique_hits[name][pool].update(draw["ids"][excluded].tolist())
                values = [metrics(pos, neg[~skip], threshold)
                          for neg, skip in zip(draw["scores"], excluded, strict=True)]
                result = mean(values)
                relabeled = None
                if name != "any_v32_pair":
                    relabeled = mean([metrics(np.r_[pos, neg[skip]], neg[~skip], threshold)
                                      for neg, skip in zip(draw["scores"], excluded, strict=True)])
                if name == "baseline":
                    for k in result:
                        np.testing.assert_allclose(result[k], row["reference"][pool][k], atol=1e-12, rtol=0)
                draws[pool] = dict(excluded=int(excluded.sum()),
                                   excluded_called_positive=int((excluded & (draw["scores"] >= threshold)).sum()),
                                   metrics=result, relabeled=relabeled)
            population = evaluate(pos, joint[~(labels | mask)], threshold)
            if name == "baseline":
                np.testing.assert_allclose(population["expected_auc"], ref["pools"]["all_unknown"]["expected_auc"])
                np.testing.assert_allclose(population["expected_draw_f1"], ref["pools"]["all_unknown"]["expected_draw_f1"])
            groups[name] = dict(draws=draws, balanced={k: population[k] for k in
                                ("expected_auc", "expected_draw_aupr", "expected_draw_f1")})
        folds.append(dict(fold=f, threshold=threshold, scores=row["source"], tensor=ref["tensor_sha256"], groups=groups))
    report = {}
    for name, mask in masks.items():
        groups = [f["groups"][name] for f in folds]
        pools = {}
        for pool in POOLS:
            draws = [g["draws"][pool] for g in groups]
            pools[pool] = dict(occurrences=sum(d["excluded"] for d in draws),
                               distinct=len(unique_hits[name][pool]),
                               called_positive=sum(d["excluded_called_positive"] for d in draws),
                               metrics=mean([d["metrics"] for d in draws]),
                               relabeled=mean([d["relabeled"] for d in draws]) if name != "any_v32_pair" else None)
        report[name] = dict(excluded_candidates=int(mask.sum()), by_numeric_channel=mask.sum((0, 1)).tolist(),
                            archived=pools, balanced=mean([g["balanced"] for g in groups]))
    return dict(catalog_revision=SNAPSHOT, ambiguous_disease_ids_1based=ambiguous,
                negative_population=int((~labels).sum()), summary=report, folds=folds)


if __name__ == "__main__":
    write_json(CV / "catalog-negative-sensitivity.json", run())
