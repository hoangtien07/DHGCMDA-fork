"""Paired fold refits of the selected port with the fork triplets.csv scalar priority."""
import argparse
from io import BytesIO
from unittest.mock import patch

import numpy as np
import torch

import check_v32_native_triplet as port
from audit_release import git
from check_v32_knn_training import AugmentedKNN
from check_v32_label_order_lineage import FORK
from check_v32_negative_population import paths
from check_v32_order_nonlocal import compare, wins
from research_score import binary, digest, mean, read_json, write_json
from summarize_v32_native_triplet import POOLS, rank_metrics


def archive_path(index):
    return port.OUT / f"split42-local-csv-refit-fold{index}.npz"


def data(index):
    args, labels, split, views, original, native, pairs, lookup, contract = port.inputs(index, 42)
    ref = read_json(paths(index)[0].with_suffix(".json"))
    rows = np.loadtxt(BytesIO(git("show", f"{FORK}:v3.2_spld_paper/triplets.csv")),
                      delimiter=",", skiprows=1, dtype=int)
    assert len(rows) == len(np.unique(rows, axis=0)) == labels.sum() and labels[tuple(rows.T)].all()
    fit = np.zeros_like(labels)
    fit[tuple(split["train"].T)] = True
    filtered = rows[fit[tuple(rows.T)]]
    assert len(filtered) == len(split["train"])
    to_port = [port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES]
    target = np.zeros(labels.shape[:2], dtype=np.float32)
    for m, d, k in filtered:
        target[m, d] = 1 + to_port[k]
    changed = target != original.numpy()
    prior = read_json(port.OUT / "split42-training-label-order.json")["folds"][index]
    assert changed.sum() == prior["variants"]["local_csv"]["changed_fit_pairs"]
    assert ref["split_sha256"] == contract["split_sha256"] == prior["split"]
    assert ref["fit_target_sha256"] == port.array_hash(original) == prior["target"]
    assert ref["scores_sha256"] == digest(paths(index)[0]) == prior["scores"]
    np.testing.assert_array_equal(target > 0, original.numpy() > 0)
    return (args, labels, split, views, torch.from_numpy(target), native, pairs, lookup, contract), ref, changed


def run(index):
    output = archive_path(index)
    batch, ref, _ = data(index)
    # Retain the original port source and configuration. Inside the trainer the
    # active type-loss weights are overwritten with weights from *all* fit triples.
    with patch.object(port, "inputs", return_value=batch):
        pairs, heads, audit = port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                                       without_type_smoothing=True, direct_log=True, select_knn=True,
                                       recount_type_weights=True, split_seed=42, fit_only_negatives=True,
                                       readout_epoch=ref["best_epoch"])
    for field in ("seed", "split_sha256", "view_sha256", "code_sha256", "fit_negative_ids", "type_loss_counts"):
        assert audit[field] == ref[field], field
    np.testing.assert_array_equal(pairs, batch[6])
    assert audit["fit_target_sha256"] == port.array_hash(batch[4]) and audit["epoch"] == ref["best_epoch"]
    assert audit["fit_triples_sha256"] == port.array_hash(batch[2]["train"])
    assert np.isfinite(heads).all()
    np.testing.assert_allclose(heads[:, 1:].sum(1), 1, atol=2e-6, rtol=0)
    np.savez_compressed(output, pairs=pairs, heads=heads)
    write_json(output.with_suffix(".json"), dict(**audit, scores_sha256=digest(output), source_sha256=ref["scores_sha256"]))


def score(index):
    output = archive_path(index)
    (_, labels, fold, _, target, native, pairs, lookup, _), ref, changed = data(index)
    info = read_json(output.with_suffix(".json"))
    assert digest(output) == info["scores_sha256"] and info["source_sha256"] == ref["scores_sha256"]
    assert info["fit_target_sha256"] == port.array_hash(target) and info["epoch"] == ref["best_epoch"]
    assert info["fit_triples_sha256"] == port.array_hash(fold["train"])
    for key in ("split_sha256", "seed", "view_sha256", "fit_negative_ids", "type_loss_counts", "code_sha256"):
        assert info[key] == ref[key]
    channels = 1 + np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])
    val = np.vstack((fold["val"], fold["val_neg"]))
    truth = np.arange(len(val)) < len(fold["val"])
    result, threshold_checks = {}, {}
    for pool, draws in zip(POOLS, (native, fold["test_negs"]), strict=True):
        arms = []
        for path, name in ((paths(index)[0], "selected"), (output, "heads")):
            with np.load(path) as archive:
                np.testing.assert_array_equal(archive["pairs"], pairs)
                h = archive[name]
            def points(ids):
                m, d, k = np.moveaxis(ids, -1, 0)
                ix = lookup[m, d]
                assert ix.min() >= 0
                return h[ix, 0] * h[ix, channels[k]]
            pos, neg = points(fold["test"]), points(draws)
            auc = np.mean([wins(pos, n) / (2 * len(pos) * len(n)) for n in neg])
            cut = binary(truth, points(val), drop_intermediate=False)["threshold"]
            ranked = mean([rank_metrics(pos, n, cut) for n in neg])
            arms.append(dict(pos=pos, neg=neg, cut=cut, auc=float(auc), aupr=ranked["aupr"],
                             test_f1_ceiling=ranked["f1_test_ceiling"]))
        old, new = arms
        assert old["cut"] == ref["metrics"]["selected"]["validation"]["threshold"]
        out = compare(old, new, changed, fold["test"], draws)
        np.testing.assert_allclose([old["auc"], old["aupr"], out["mean"]["old_f1"]],
                                   [ref["metrics"]["selected"][pool][key] for key in ("auc", "aupr", "f1_validation")],
                                   rtol=0, atol=1e-12)
        out.update(old_auc=old["auc"], new_auc=new["auc"], old_aupr=old["aupr"], new_aupr=new["aupr"])
        result[pool] = out
        threshold_checks[pool] = dict(old_test_f1_ceiling=old["test_f1_ceiling"],
                                      new_test_f1_ceiling=new["test_f1_ceiling"])
    effect_name = "split42-local-csv-refit-effects.json" if index == 0 else f"split42-local-csv-refit-effects-fold{index}.json"
    effects = dict(fold=index, epoch=info["epoch"],
               split_sha256=ref["split_sha256"], scores_sha256=info["scores_sha256"],
               groups=["changed fit pair", "other pair sharing an endpoint", "neither endpoint"], pools=result)
    write_json(port.OUT / effect_name, effects)
    return effects, np.ravel_multi_index(fold["test"].T, labels.shape), np.flatnonzero(labels), threshold_checks


def summarize():
    folds, test_ids = [], []
    metrics = ("old_auc", "new_auc", "old_aupr", "new_aupr")
    for index in range(5):
        effects, ids, expected, threshold_checks = score(index)
        test_ids.extend(ids)
        row = dict(fold=index, epoch=effects["epoch"], positives=len(ids), pools={})
        for pool, pair in effects["pools"].items():
            rows = pair["draws"]
            assert len(rows) == 10
            positive_fields = ("positives", "positive_call_flips", "tp_delta")
            positive_counts = [{k: g[k] for k in positive_fields} for g in rows[0]["groups"]]
            for draw in rows:
                assert positive_counts == [{k: g[k] for k in positive_fields} for g in draw["groups"]]
            assert sum(g["positives"] for g in positive_counts) == len(ids)
            if "positive_groups" in row:
                assert row["positive_groups"] == positive_counts
            row["positive_groups"] = positive_counts
            row["changed_fit_pairs"] = pair["changed_fit_pairs"]
            row["pools"][pool] = {**{m: pair[m] for m in metrics}, **pair["mean"], **threshold_checks[pool]}
        folds.append(row)
    np.testing.assert_array_equal(np.sort(test_ids), expected)
    write_json(port.OUT / "split42-local-csv-refit-cv.json",
               dict(positives=len(test_ids), groups=effects["groups"], folds=folds,
                    means={p: mean([f["pools"][p] for f in folds]) for p in POOLS}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group()
    action.add_argument("--train", action="store_true")
    action.add_argument("--summarize", action="store_true", help="Rescore and verify all five folds")
    cli.add_argument("--fold", type=int, choices=range(5))
    options = cli.parse_args()
    if options.summarize:
        if options.fold is not None:
            cli.error("--summarize uses all five folds")
        summarize()
    else:
        index = options.fold or 0
        if options.train:
            run(index)
        score(index)
