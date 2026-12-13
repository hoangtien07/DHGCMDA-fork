"""Paired fold-0 refit of the selected port with the fork triplets.csv scalar priority."""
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
from research_score import binary, digest, read_json, write_json
from summarize_v32_native_triplet import POOLS, rank_metrics


OUTPUT = port.OUT / "split42-local-csv-refit-fold0.npz"


def data():
    args, labels, split, views, original, native, pairs, lookup, contract = port.inputs(0, 42)
    ref = read_json(paths(0)[0].with_suffix(".json"))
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
    prior = read_json(port.OUT / "split42-training-label-order.json")["folds"][0]
    assert changed.sum() == prior["variants"]["local_csv"]["changed_fit_pairs"]
    assert ref["split_sha256"] == contract["split_sha256"] == prior["split"]
    assert ref["fit_target_sha256"] == port.array_hash(original) == prior["target"]
    assert ref["scores_sha256"] == digest(paths(0)[0]) == prior["scores"]
    np.testing.assert_array_equal(target > 0, original.numpy() > 0)
    return (args, labels, split, views, torch.from_numpy(target), native, pairs, lookup, contract), ref, changed


def run():
    batch, ref, _ = data()
    # Retain the original port source and configuration. Inside the trainer the
    # active type-loss weights are overwritten with weights from *all* fit triples.
    with patch.object(port, "inputs", return_value=batch):
        pairs, heads, audit = port.run(False, fold_index=0, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                                       without_type_smoothing=True, direct_log=True, select_knn=True,
                                       recount_type_weights=True, split_seed=42, fit_only_negatives=True,
                                       readout_epoch=ref["best_epoch"])
    for field in ("seed", "split_sha256", "view_sha256", "code_sha256", "fit_negative_ids", "type_loss_counts"):
        assert audit[field] == ref[field], field
    np.testing.assert_array_equal(pairs, batch[6])
    assert audit["fit_target_sha256"] == port.array_hash(batch[4]) and audit["epoch"] == 40
    assert audit["fit_triples_sha256"] == port.array_hash(batch[2]["train"])
    assert np.isfinite(heads).all()
    np.testing.assert_allclose(heads[:, 1:].sum(1), 1, atol=2e-6, rtol=0)
    np.savez_compressed(OUTPUT, pairs=pairs, heads=heads)
    write_json(OUTPUT.with_suffix(".json"), dict(**audit, scores_sha256=digest(OUTPUT), source_sha256=ref["scores_sha256"]))


def score():
    (_, _, fold, _, target, native, pairs, lookup, _), ref, changed = data()
    info = read_json(OUTPUT.with_suffix(".json"))
    assert digest(OUTPUT) == info["scores_sha256"] and info["source_sha256"] == ref["scores_sha256"]
    assert info["fit_target_sha256"] == port.array_hash(target)
    channels = 1 + np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])
    val = np.vstack((fold["val"], fold["val_neg"]))
    truth = np.arange(len(val)) < len(fold["val"])
    result = {}
    for pool, draws in zip(POOLS, (native, fold["test_negs"]), strict=True):
        arms = []
        for path, name in ((paths(0)[0], "selected"), (OUTPUT, "heads")):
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
            aupr = float(np.mean([rank_metrics(pos, n, cut)["aupr"] for n in neg]))
            arms.append(dict(pos=pos, neg=neg, cut=cut, auc=float(auc), aupr=aupr))
        old, new = arms
        assert old["cut"] == ref["metrics"]["selected"]["validation"]["threshold"]
        out = compare(old, new, changed, fold["test"], draws)
        np.testing.assert_allclose([old["auc"], old["aupr"], out["mean"]["old_f1"]],
                                   [ref["metrics"]["selected"][pool][key] for key in ("auc", "aupr", "f1_validation")],
                                   rtol=0, atol=1e-12)
        out.update(old_auc=old["auc"], new_auc=new["auc"], old_aupr=old["aupr"], new_aupr=new["aupr"])
        result[pool] = out
    write_json(port.OUT / "split42-local-csv-refit-effects.json", dict(fold=0, epoch=info["epoch"],
               split_sha256=ref["split_sha256"], scores_sha256=info["scores_sha256"],
               groups=["changed fit pair", "other pair sharing an endpoint", "neither endpoint"], pools=result))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--train", action="store_true")
    if cli.parse_args().train:
        run()
    score()
