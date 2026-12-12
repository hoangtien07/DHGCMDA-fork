"""Measure the type-logit gradient from fit labels omitted by scalar collapse."""
import argparse
from unittest.mock import patch

import numpy as np
import torch
import torch.nn.functional as F

import check_v32_native_triplet as port
from check_v32_hgt_cadence import load_run
from check_v32_knn_training import AugmentedKNN
from check_v32_tdrc_scalar_fit import evaluate
from research_score import digest, read_json, write_json


def replay(index):
    meta, saved = load_run(f"native-knn-direct-log-fold{index}-selected")
    schedule = AugmentedKNN()
    epoch = meta["best_epoch"]
    train = port.train
    result = {}

    class Captured(Exception):
        pass

    def capture_training(author, *args, **kwargs):
        evaluate = author.test_optimized

        def capture(model, data, *graphs):
            if len(schedule.forward_epochs) != epoch:
                return evaluate(model, data, *graphs)
            # Query the same network output once, adding all positive fit pairs in the unused second slot.
            queries, empty = data[3]
            assert len(empty) == 0 and all(a is b for a, b in zip(graphs[2:6], schedule.active, strict=True))
            np.testing.assert_array_equal(queries.numpy(), saved["pairs"])
            fit = torch.nonzero(data[4])
            expanded = list(data)
            expanded[3] = (queries, fit)
            _, _, reference, fitted = evaluate(model, expanded, *graphs)
            np.testing.assert_array_equal(reference.numpy(), saved["selected"])
            result.update(pairs=fit.numpy(), heads=fitted.numpy())
            raise Captured

        with patch.object(author, "test_optimized", capture):
            train(author, *args, **kwargs)
            raise AssertionError("Selected checkpoint was not captured")

    with patch.object(port, "train", capture_training):
        try:
            port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=schedule, without_type_smoothing=True,
                     direct_log=True, select_knn=True)
        except Captured:
            np.savez_compressed(port.OUT / f"native-direct-fit-fold{index}.npz", **result)


def measure(index):
    _, _, fold, _, target, _, _, _, contract = port.inputs(index)
    meta, saved = load_run(f"native-knn-direct-log-fold{index}-selected")
    assert meta["fit_weights"] == contract["weights"] and meta["split_sha256"] == contract["split_sha256"]
    assert meta["fit_target_sha256"] == port.array_hash(target)
    path = port.OUT / f"native-direct-fit-fold{index}.npz"
    with np.load(path) as fitted:
        pairs, heads = fitted["pairs"], fitted["heads"]
    np.testing.assert_array_equal(pairs, torch.nonzero(target).numpy())
    # Check stored predictions wherever fit and the previous query set intersect.
    lookup = np.full(target.shape, -1)
    lookup[tuple(saved["pairs"].T)] = np.arange(len(saved["pairs"]))
    previous = lookup[tuple(pairs.T)]
    overlap = previous >= 0
    assert overlap.any()
    np.testing.assert_array_equal(heads[overlap], saved["selected"][previous[overlap]])
    labels = target[tuple(pairs.T)].long() - 1
    scalar = F.one_hot(labels, 5)
    source_to_release = np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])
    full = np.zeros((*target.shape, 5), dtype=bool)
    m, d, k = fold["train"].T
    full[m, d, source_to_release[k]] = True
    for split in ("val", "test"):
        m, d, k = fold[split].T
        assert not full[m, d, source_to_release[k]].any()
    full = torch.tensor(full[tuple(pairs.T)]).long()
    assert full.sum() == len(fold["train"]) and (full >= scalar).all()
    dropped = (full - scalar).bool()
    multiple = dropped.any(dim=1)
    w = torch.tensor(meta["fit_weights"], dtype=torch.float64)
    denominator = w[labels].sum()
    z = torch.tensor(heads[:, 1:], dtype=w.dtype).log().requires_grad_()
    p = z.softmax(dim=1)
    np.testing.assert_allclose(p.detach(), heads[:, 1:], atol=2e-7, rtol=0)
    losses, gradients = [], []
    for indicator in (scalar, full):
        weighted = indicator * w
        pair_loss = -(weighted * z.log_softmax(dim=1)).sum(dim=1) / denominator
        grad = torch.autograd.grad(pair_loss.sum(), z)[0]
        formula = (weighted.sum(dim=1, keepdim=True) * p - weighted) / denominator
        torch.testing.assert_close(grad, formula, atol=1e-12, rtol=0)
        losses.append(pair_loss.detach())
        gradients.append(grad)
    s, f = gradients
    assert torch.equal(s[~multiple], f[~multiple]) and torch.equal(losses[0][~multiple], losses[1][~multiple])
    assert ((f - s)[multiple].abs().amax(dim=1) > 0).all() and (s[dropped] > 0).all()
    torch.testing.assert_close(losses[0].sum(), F.cross_entropy(z, labels, weight=w), rtol=0, atol=1e-12)
    groups = {}
    for key, mask in (("all", torch.ones_like(multiple)), ("single", ~multiple), ("multi", multiple)):
        a, b = s[mask].flatten(), f[mask].flatten()
        pair_cosines = F.cosine_similarity(s[mask], f[mask], dim=1, eps=1e-16)
        groups[key] = dict(pairs=int(mask.sum()), scalar_loss=float(losses[0][mask].sum()),
                           full_loss=float(losses[1][mask].sum()), cosine=float(F.cosine_similarity(a, b, dim=0)),
                           gradient_norm_ratio=float(b.norm() / a.norm()),
                           pairs_negative_cosine=int((pair_cosines < 0).sum()))
    scalar_mass = (scalar * w).sum(dim=0)
    full_mass = (full * w).sum(dim=0)
    return dict(fold=index, epoch=meta["best_epoch"], fit_triplets=int(full.sum()), denominator=float(denominator),
                full_to_scalar_target_weight=float(full_mass.sum() / denominator),
                scalar_weight_share=(scalar_mass / denominator).tolist(),
                full_weight_share=(full_mass / full_mass.sum()).tolist(),
                dropped_by_type=dropped.sum(dim=0).tolist(), sign_reversals_by_type=((f < 0) & dropped).sum(dim=0).tolist(),
                groups=groups, overlap_pairs=int(overlap.sum()), split_sha256=contract["split_sha256"],
                selected_sha256=meta["scores_sha256"], fit_scores_sha256=digest(path))


def score_pilot(check_denominator=False, check_recount=False, index=0):
    _, labels, fold, _, target, native, pairs, _, contract = port.inputs(index)
    channels = np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])
    full = np.zeros(labels.shape, dtype=bool)
    m, d, k = fold["train"].T
    full[m, d, channels[k]] = True
    epochs = {e: {} for e in ("epoch10", "epoch30")}
    scalar, _ = load_run(f"native-knn-direct-log-fold{index}")
    arms = [("scalar", "native-knn-direct-log")]
    if index == 0:
        arms.append(("all_types", "native-knn-all-fit-types"))
    if check_denominator:
        arms.append(("full_weight_sum", "native-knn-all-fit-weight-sum"))
    if check_recount:
        assert check_denominator
        arms.append(("full_counts", "native-knn-full-count-weights"))
    trainer_hashes = {}
    for arm, stem in arms:
        meta, archive = load_run(f"{stem}-fold{index}")
        for name in ("seed", "config_sha256", "split_sha256", "fit_target_sha256", "fit_negative_ids", "fit_weights",
                     "native_sha256", "view_sha256", "knn_input_sha256", "graph_epochs", "release_channels"):
            assert meta[name] == scalar[name]
        assert meta["split_sha256"] == contract["split_sha256"]
        assert meta["knn_refresh"]["initial_graphs"] == scalar["knn_refresh"]["initial_graphs"]
        if arm != "scalar":
            assert meta["fit_type_mask_sha256"] == port.array_hash(full)
            changed = [k for k, v in scalar["code_sha256"].items() if meta["code_sha256"][k] != v]
            assert changed == ["main_experiments_hetero1.py"]
            trainer_hashes[arm] = meta["code_sha256"][changed[0]]
        np.testing.assert_array_equal(archive["pairs"], pairs)
        for e, result in epochs.items():
            heads = archive[e]
            scores = np.full(labels.shape, np.nan, dtype=heads.dtype)
            scores[tuple(pairs.T)] = heads[:, [0]] * heads[:, channels + 1]
            measured = evaluate(scores, fold, dict(native_draws=native, r4_draws=fold["test_negs"]), full.any(2))
            assert measured["validation"] == meta["metrics"][e]["validation"]
            result[arm] = {pool: values["mean"] for pool, values in measured["pools"].items()}
            for pool, values in result[arm].items():
                for metric in ("auc", "aupr", "f1_validation"):
                    np.testing.assert_allclose(values[metric], meta["metrics"][e][pool][metric], rtol=0, atol=1e-12)
    if check_denominator and index == 0:
        assert trainer_hashes["all_types"] != trainer_hashes["full_weight_sum"]
    if check_recount:
        assert trainer_hashes["full_counts"] == trainer_hashes["full_weight_sum"]
    return dict(fold=index, epochs=epochs)


def denominator_check():
    _, _, fold, _, target, _, _, _, contract = port.inputs(0)
    prior = read_json(port.OUT / "native-direct-fit-label-gradient.json")["folds"][0]
    path = port.OUT / "native-direct-fit-fold0.npz"
    assert digest(path) == prior["fit_scores_sha256"] and contract["split_sha256"] == prior["split_sha256"]
    with np.load(path) as z:
        pairs = z["pairs"]
        logits = torch.from_numpy(z["heads"][:, 1:]).double().log().requires_grad_()
    np.testing.assert_array_equal(pairs, torch.nonzero(target).numpy())
    lookup = np.full(target.shape, -1)
    lookup[tuple(pairs.T)] = np.arange(len(pairs))
    m, d, k = fold["train"].T
    row = lookup[m, d]
    assert row.min() >= 0
    channel = np.array([port.prep.RELEASE_TYPES.index(t) for t in port.prep.SOURCE_TYPES])[k]
    w = torch.tensor(contract["weights"], dtype=logits.dtype)
    old = w[target[tuple(pairs.T)].long() - 1].sum()
    new = w[channel].sum()
    numerator = -(w[channel] * logits.log_softmax(1)[row, channel]).sum()
    a, b = numerator / old, numerator / new
    ga = torch.autograd.grad(a, logits, retain_graph=True)[0]
    gb = torch.autograd.grad(b, logits)[0]
    torch.testing.assert_close(gb, ga * old / new, atol=1e-12, rtol=0)
    np.testing.assert_allclose(float(a.detach()), prior["groups"]["all"]["full_loss"], atol=1e-12, rtol=0)
    return dict(fit_pairs=len(pairs), fit_labels=len(row), scalar_weight_sum=old.item(), full_weight_sum=new.item(),
                loss_before=a.item(), loss_after=b.item(), gradient_ratio=(gb.norm() / ga.norm()).item(),
                gradient_cosine=F.cosine_similarity(ga.flatten(), gb.flatten(), dim=0).item())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture-fold", type=int, choices=range(5))
    parser.add_argument("--train-pilot", action="store_true")
    parser.add_argument("--denominator", choices=("train", "score"))
    cli = parser.parse_args()
    index = cli.capture_fold
    if sum((cli.train_pilot, index is not None, cli.denominator is not None)) > 1:
        parser.error("choose one action per process")
    if cli.denominator:
        check = denominator_check()
        if cli.denominator == "train":
            print(check, flush=True)
            port.run(False, fold_index=0, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
                     direct_log=True, all_fit_types=True, full_weight_denominator=True)
        pilot = score_pilot(check_denominator=True)
        previous = read_json(port.OUT / "native-direct-fit-label-gradient.json")["pilot"]
        for epoch, arms in previous["epochs"].items():
            assert all(pilot["epochs"][epoch][arm] == values for arm, values in arms.items())
        write_json(port.OUT / "native-knn-fit-denominator-pilot.json", dict(gradient=check, pilot=pilot))
    elif cli.train_pilot:
        port.run(False, fold_index=0, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
                 direct_log=True, all_fit_types=True)
    elif index is not None:
        replay(index)
        print(measure(index)["groups"], flush=True)
    else:
        write_json(port.OUT / "native-direct-fit-label-gradient.json",
                   dict(types=list(port.prep.RELEASE_TYPES), folds=[measure(i) for i in range(5)], pilot=score_pilot()))
