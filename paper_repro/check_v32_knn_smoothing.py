"""Trace weighted smoothing on the five-class port and score matched control folds."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace

import numpy as np
import torch

from check_v32_hgt_cadence import load_run
from check_v32_knn_training import AugmentedKNN
from check_v32_native_triplet import OUT, array_hash, inputs, prep, run
from check_v32_release_r4_contract import definition
from check_v32_tdrc_scalar_fit import evaluate
from research_score import digest, mean, read_json, write_json


def check_mass(criterion, target, counts, weights):
    ids = torch.nonzero(target)
    gold = target[tuple(ids.T)].long() - 1
    np.testing.assert_array_equal(torch.bincount(gold), counts)
    criterion.class_weights.copy_(torch.as_tensor(weights))
    # Use the production method, with unequal probabilities to expose label permutations.
    logits = torch.linspace(-.4, .4, 5, dtype=torch.float64, requires_grad=True)
    probs = logits.softmax(0).expand(*target.shape, 5)
    w = criterion.class_weights.double()
    outputs = {}
    for smoothing in (.1, 0.):
        criterion.label_smoothing = smoothing
        criterion.double()
        actual = criterion._compute_type_loss(ids, probs, target)
        # Preserve double precision throughout the expression for the analytic gradient.
        mass = w * ((1 - smoothing) * torch.as_tensor(counts, dtype=w.dtype) + smoothing * len(ids) / 5)
        expected = -(mass * probs[0, 0].log_softmax(0)).sum() / w[gold].sum()
        torch.testing.assert_close(actual, expected, atol=1e-12, rtol=0)
        torch.testing.assert_close(torch.autograd.grad(actual, logits, retain_graph=True)[0],
                                   torch.autograd.grad(expected, logits, retain_graph=True)[0], atol=1e-12, rtol=0)
        outputs[str(smoothing)] = (mass / mass.sum()).tolist()
    return outputs


def summarize():
    port = prep.PORT / "main_experiments_hetero1.py"
    old = read_json(OUT / "historical-release-loss-fold0.json")
    assert prep.sha(port) == old["port_sha256"]
    loss_class = definition(port.read_text(encoding="utf-8"), "SimplifiedMultiTypeAssociationLoss")
    prior = read_json(OUT / "native-knn-unseen-head-ranks.json")
    tdrc = read_json(OUT / "tdrc-scalar-fit-comparison.json")
    take = [prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    assert prior["types"] == list(prep.SOURCE_TYPES)
    rows, test_ids = [], []
    for i in range(5):
        args, labels, fold, _, target, native, pairs, lookup, contract = inputs(i)
        test_ids.append(np.ravel_multi_index(fold["test"].T, labels.shape))
        meta, archive = load_run(f"native-knn-five-fold{i}")
        assert meta["source_channels"] == list(prep.SOURCE_TYPES) and meta["release_channels"] == list(prep.RELEASE_TYPES)
        assert meta["fit_target_sha256"] == array_hash(target) and meta["split_sha256"] == contract["split_sha256"]
        tdrc_fold = tdrc["folds"][i]
        assert tdrc_fold["fit_target_sha256"] == meta["fit_target_sha256"] and tdrc_fold["split_sha256"] == meta["split_sha256"]
        assert meta["fit_weights"] == contract["weights"] and meta["fit_counts"] == contract["fit_counts"]
        with redirect_stdout(StringIO()):
            criterion = loss_class(SimpleNamespace(alpha=args.neg_w))
        assert criterion.label_smoothing == .1
        mass = check_mass(criterion, target, meta["fit_counts"], meta["fit_weights"])
        val = np.unique(np.vstack((fold["val"], fold["val_neg"]))[:, :2], axis=0)
        val = val[target.numpy()[tuple(val.T)] == 0]
        ix = lookup[tuple(val.T)]
        assert ix.min() >= 0
        np.testing.assert_array_equal(pairs, archive["pairs"])
        row = dict(fold=i, fit_counts=meta["fit_counts"], weights=meta["fit_weights"], target_mass=mass,
                   smoothed_scores_sha256=meta["scores_sha256"],
                   validation_pairs=len(ix), split_sha256=meta["split_sha256"], epochs={})
        for epoch in ("epoch10", "epoch30"):
            averages = archive[epoch][ix, 1:].mean(axis=0, dtype=np.float64)
            np.testing.assert_allclose(averages[take], prior["folds"][i]["fixed_type_control"][epoch]["mean_type_probability"],
                                       rtol=0, atol=1e-12)
            row["epochs"][epoch] = dict(mean_type_probability=averages.tolist())
        if i == 0:
            assert old["weights"] == meta["fit_weights"] and old["fit_counts"] == meta["fit_counts"]
            assert old["class_order"] == meta["release_channels"] and old["split_sha256"] == meta["split_sha256"]
            row["r4_epoch30"] = {}
            for stem, key in (("historical-scalar-fold0", "control_score_sha256"),
                              ("historical-release-loss-fold0", "scores_sha256")):
                path = OUT / (stem + "-scores.npz")
                assert digest(path) == old[key]
                with np.load(path) as z:
                    mapped = np.full(target.shape, -1)
                    mapped[tuple(z["pairs"].T)] = np.arange(len(z["pairs"]))
                    query = mapped[tuple(val.T)]
                    assert query.min() >= 0
                    for k in z.files:
                        if k == "type" or k.endswith("_type"):
                            # R4 score arrays use SOURCE_TYPES.
                            means = z[k][query].mean(axis=0, dtype=np.float64)[np.argsort(take)]
                            row["r4_epoch30"][k] = means.tolist()
        other, no_smooth = load_run(f"native-knn-no-smoothing-fold{i}")
        for k in ("seed", "config_sha256", "fit_counts", "fit_weights", "fit_target_sha256", "fit_negative_ids",
                  "split_sha256", "native_sha256", "view_sha256", "knn_input_sha256", "graph_epochs", "release"):
            assert meta[k] == other[k], k
        assert meta["knn_refresh"]["initial_graphs"] == other["knn_refresh"]["initial_graphs"]
        changed_modules = [k for k in meta["code_sha256"] if meta["code_sha256"][k] != other["code_sha256"][k]]
        assert changed_modules == ["main_experiments_hetero1.py"]
        np.testing.assert_array_equal(no_smooth["pairs"], pairs)
        row["no_smoothing_scores_sha256"] = other["scores_sha256"]
        for epoch, entry in row["epochs"].items():
            heads = no_smooth[epoch]
            entry["without_smoothing_mean_type_probability"] = heads[ix, 1:].mean(axis=0, dtype=np.float64).tolist()
            tensor = np.full(labels.shape, np.nan, dtype=heads.dtype)
            tensor[tuple(pairs.T)] = heads[:, [0]] * heads[:, np.array(take) + 1]
            measured = evaluate(tensor, fold, dict(native_draws=native, r4_draws=fold["test_negs"]), target.numpy() > 0)
            for pool, scores in measured["pools"].items():
                audit = prior["folds"][i]["epochs"][epoch][pool]
                np.testing.assert_allclose(scores["mean"]["auc"], other["metrics"][epoch][pool]["auc"], atol=1e-12, rtol=0)
                entry[pool] = dict(joint_unseen_smooth=audit["joint_auc"],
                                   joint_unseen_without=scores["mean"]["auc_both_pairs_outside_fit"],
                                   joint_all_smooth=meta["metrics"][epoch][pool]["auc"],
                                   joint_all_without=scores["mean"]["auc"])
                scalar = tdrc_fold["scalar"]["pools"][pool]["mean"]
                entry[pool]["tdrc_scalar_all"] = scalar["auc"]
                entry[pool]["tdrc_scalar_unseen"] = scalar["auc_both_pairs_outside_fit"]
                for metric in ("aupr", "f1_validation"):
                    np.testing.assert_allclose(scores["mean"][metric], other["metrics"][epoch][pool][metric],
                                               atol=1e-12, rtol=0)
                    entry[pool][metric + "_all_smooth"] = meta["metrics"][epoch][pool][metric]
                    entry[pool][metric + "_all_without"] = scores["mean"][metric]
        rows.append(row)
    np.testing.assert_array_equal(np.sort(np.concatenate(test_ids)), np.flatnonzero(labels))
    groups = {}
    for name, group in (("all_five", rows), ("follow_up_four", rows[1:])):
        epochs = {}
        for epoch in ("epoch10", "epoch30"):
            entries = [r["epochs"][epoch] for r in group]
            epochs[epoch] = {k: np.mean([entry[k] for entry in entries], axis=0).tolist()
                             for k in ("mean_type_probability", "without_smoothing_mean_type_probability")}
            for pool in ("native_draws", "r4_draws"):
                epochs[epoch][pool] = mean([entry[pool] for entry in entries])
        groups[name] = epochs
    return dict(types=list(prep.RELEASE_TYPES), test_positives=sum(map(len, test_ids)), groups=groups, folds=rows,
                mass_definition="Normalized coefficients of log_softmax(model probabilities) over all scalar fit labels.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-fold", type=int, choices=range(5), help="train one matched control fold")
    index = parser.parse_args().train_fold
    if index is not None:
        run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True)
    else:
        write_json(OUT / "native-knn-smoothing-audit.json", summarize())
