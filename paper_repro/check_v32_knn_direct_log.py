"""Check the type-loss gradient and compare two unsmoothed losses on matched folds."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace

import numpy as np
import torch
import torch.nn.functional as F

from check_v32_hgt_cadence import load_run
from check_v32_knn_training import AugmentedKNN
from check_v32_native_triplet import DATA, OUT, array_hash, direct_log_source, inputs, prep, run
from check_v32_release_r4_contract import definition
from check_v32_tdrc_scalar_fit import evaluate
from research_score import mean, read_json, write_json


def gradient_check(index):
    args, _, fold, _, _, _, pairs, lookup, contract = inputs(index)
    baseline, scores = load_run(f"native-knn-no-smoothing-fold{index}")
    np.testing.assert_array_equal(pairs, scores["pairs"])
    val = fold["val"]
    ix = lookup[tuple(val[:, :2].T)]
    assert ix.min() >= 0 and baseline["fit_weights"] == contract["weights"]
    labels = torch.tensor([prep.RELEASE_TYPES.index(prep.SOURCE_TYPES[k]) for k in val[:, 2]])
    assert len(labels.unique()) == 5
    ids = torch.stack((torch.arange(len(ix)), torch.zeros(len(ix), dtype=torch.long)), dim=1)
    probabilities = torch.tensor(scores["epoch10"][ix, 1:], dtype=torch.float64)
    torch.testing.assert_close(probabilities.sum(dim=1), torch.ones_like(probabilities[:, 0]), atol=2e-7, rtol=0)
    z = probabilities.log().requires_grad_()
    p = z.softmax(dim=1)
    w = torch.tensor(contract["weights"], dtype=z.dtype)
    a = w[labels] / w[labels].sum()
    y = F.one_hot(labels, num_classes=5)
    port = prep.PORT / "main_experiments_hetero1.py"
    assert prep.sha(port) == read_json(OUT / "historical-release-loss-fold0.json")["port_sha256"]
    original = port.read_text(encoding="utf-8")
    values, grads = {}, {}
    for name, source in (("control", original), ("direct", direct_log_source(original))):
        with redirect_stdout(StringIO()):
            criterion = definition(source, "SimplifiedMultiTypeAssociationLoss")(SimpleNamespace(alpha=args.neg_w)).double()
        criterion.class_weights.copy_(w)
        criterion.label_smoothing = 0.
        actual = criterion._compute_type_loss(ids, p[:, None, :], labels[:, None] + 1)
        if name == "direct":
            expected = F.cross_entropy(z, labels, weight=w)
            gradient = a[:, None] * (p - y)
        else:
            expected = -(a * p.log_softmax(dim=1)[torch.arange(len(ix)), labels]).sum()
            upstream = a[:, None] * (p.softmax(dim=1) - y)
            gradient = p * (upstream - (upstream * p).sum(dim=1, keepdim=True))
        g = torch.autograd.grad(actual, z, retain_graph=True)[0]
        torch.testing.assert_close(expected, actual, atol=1e-12, rtol=0)
        torch.testing.assert_close(gradient, g, atol=1e-12, rtol=0)
        grads[name] = g.flatten()
        values[name] = float(actual.detach())
    return dict(validation_positive_triplets=len(ix), loss=values,
                gradient_norm_ratio=float(grads["direct"].norm() / grads["control"].norm()),
                gradient_cosine=float(F.cosine_similarity(grads["control"], grads["direct"], dim=0)))


def compare(index):
    _, labels, fold, _, target, native, pairs, _, contract = inputs(index)
    b, original = load_run(f"native-knn-no-smoothing-fold{index}")
    d, changed = load_run(f"native-knn-direct-log-fold{index}")
    for key in ("seed", "release", "config_sha256", "fit_counts", "fit_weights", "fit_negative_ids", "view_sha256",
                "fit_target_sha256", "native_sha256", "split_sha256", "graph_epochs", "knn_input_sha256",
                "source_channels", "release_channels", "parameters", "hgt_layers"):
        assert b[key] == d[key], key
    assert b["split_sha256"] == contract["split_sha256"] and b["fit_target_sha256"] == array_hash(target)
    assert b["knn_refresh"]["initial_graphs"] == d["knn_refresh"]["initial_graphs"]
    assert [k for k in b["code_sha256"] if b["code_sha256"][k] != d["code_sha256"][k]] == ["main_experiments_hetero1.py"]
    channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    epochs = {}
    for epoch in ("epoch10", "epoch30"):
        conditions = {}
        for name, meta, archive in (("control", b, original), ("direct", d, changed)):
            np.testing.assert_array_equal(pairs, archive["pairs"])
            heads = archive[epoch]
            tensor = np.full(labels.shape, np.nan, dtype=heads.dtype)
            tensor[tuple(pairs.T)] = heads[:, [0]] * heads[:, channels]
            measured = evaluate(tensor, fold, dict(native_draws=native, r4_draws=fold["test_negs"]), target.numpy() > 0)
            conditions[name] = {}
            for pool, result in measured["pools"].items():
                metrics = result["mean"]
                for k in ("auc", "aupr", "f1_validation"):
                    np.testing.assert_allclose(metrics[k], meta["metrics"][epoch][pool][k], rtol=0, atol=1e-12)
                conditions[name][pool] = metrics
        epochs[epoch] = conditions
    return dict(fold=index, test_positives=len(fold["test"]), gradient_check=gradient_check(index),
                control_scores_sha256=b["scores_sha256"], direct_scores_sha256=d["scores_sha256"], epochs=epochs)


def summarize():
    rows, ids = [], []
    best_validation_epochs = {"control": [], "direct": []}
    for i in range(5):
        row = compare(i)
        assert row == read_json(OUT / f"native-knn-direct-log-fold{i}-comparison.json")
        rows.append(row)
        with np.load(OUT / f"r4-fold{i}-seed1234.npz") as split:
            ids.append(split["test"])
        for name, stem in (("control", "native-knn-no-smoothing"), ("direct", "native-knn-direct-log")):
            history = read_json(OUT / f"{stem}-fold{i}.json")["validation_aupr"]
            assert list(map(int, history)) == [10, 20, 30]
            best_validation_epochs[name].append(int(max(history, key=history.get)))
    with np.load(DATA) as z:
        observed = np.ravel_multi_index(np.vstack(ids).T, z["Y"].shape)
        np.testing.assert_array_equal(np.sort(observed), np.flatnonzero(z["Y"]))
    groups = {}
    for name, subset in (("all_five", rows), ("follow_up_four", rows[1:])):
        epochs = {}
        for epoch in ("epoch10", "epoch30"):
            epochs[epoch] = {}
            for pool in ("native_draws", "r4_draws"):
                controls = [r["epochs"][epoch]["control"][pool] for r in subset]
                direct = [r["epochs"][epoch]["direct"][pool] for r in subset]
                deltas = [{k: d[k] - c[k] for k in d} for d, c in zip(direct, controls, strict=True)]
                epochs[epoch][pool] = dict(control=mean(controls), direct=mean(direct), delta=mean(deltas),
                                           positive_folds={k: sum(d[k] > 0 for d in deltas) for k in deltas[0]})
        groups[name] = epochs
    return dict(test_positives=len(observed), groups=groups, best_validation_epochs_to_30=best_validation_epochs,
                aggregation="Equal weights per negative draw within fold, then equal weights per fold.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-fold", type=int, choices=range(5))
    args = parser.parse_args()
    if args.train_fold is not None:
        i = args.train_fold
        print(gradient_check(i), flush=True)
        run(False, fold_index=i, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True, direct_log=True)
        write_json(OUT / f"native-knn-direct-log-fold{i}-comparison.json", compare(i))
    else:
        write_json(OUT / "native-knn-direct-log-cv.json", summarize())
