"""Run the pinned four-type release on the archived v2 triplet folds and score both heads."""

import hashlib
import os
import random
import sys
from contextlib import chdir, redirect_stdout
from copy import deepcopy
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from audit_release import RELEASE, prepare_release
from check_case_rank_bounds import binary_pairs
from check_v20_release_loss import (
    DIRECTORY,
    HISTORY,
    inputs,
    native_draws,
    r4,
    sample_pairs,
    score,
    supervision,
)
from research_score import binary, digest, read_json, write_json
from torch_geometric.nn import HGTConv
from trace_release_fit_negatives import ANCHOR_IDS, ANCHOR_LOSS, C1, trace_fold

OUT = DIRECTORY.parent / "release-triplet-fold0"
CV = DIRECTORY.parent / "release-triplet-cv"


def array_hash(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


class Finished(Exception):
    """The native optimizer has reached both predeclared endpoints."""


def archive_path(arm, fold_index):
    return OUT / (arm + ".npz") if fold_index == 0 else CV / f"{arm}-fold{fold_index}.npz"


def evaluation_pairs(fold_index, fold, shape):
    native = native_draws(fold_index, fold["test"], shape)
    triples = [fold[k] for k in ("val", "val_neg", "test", "test_negs")] + [native]
    pairs = np.unique(np.vstack([ids.reshape(-1, 3)[:, :2] for ids in triples]), axis=0)
    if fold_index == 0:
        reference_file = DIRECTORY / "multi.npz"
        assert digest(reference_file) == read_json(reference_file.with_suffix(".json"))["scores_sha256"]
        with np.load(reference_file) as archive:
            np.testing.assert_array_equal(pairs, archive["pairs"])
    return pairs


def run(arm, native_prefix=False, fold_index=0, trace_training=None):
    revision = prepare_release()["commit"]
    sys.path.insert(0, str(RELEASE))
    import main_experiments_hetero1 as author

    data, args, fold, meta = inputs(fold_index)
    hist = read_json(HISTORY)["args"]
    assert not args.diag_leak and arm in ("bundled", "r4_views")
    cfg = SimpleNamespace(**read_json(C1 / "config.json")["args"])
    cfg.data_path = str(RELEASE)
    assert author.device.type == "cpu" and cfg.epoch == hist["epochs"] == 650
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    target, criterion, info = supervision(data["Y"], fold["train"])
    pos = torch.nonzero(target)
    neg = torch.from_numpy(sample_pairs(fold, target.shape, args)[1])
    assert len(neg) == 10 * len(pos) and not target[tuple(neg.T)].any()
    for name in ("val", "test"):
        i, j, k = fold[name].T
        assert not (target[i, j].numpy() == k + 1).any()
    pairs = evaluation_pairs(fold_index, fold, data["Y"].shape)
    lookup = np.full(target.shape, -1)
    lookup[tuple(pairs.T)] = np.arange(len(pairs))
    val = np.vstack([fold["val"], fold["val_neg"]])
    val_rows = lookup[tuple(val[:, :2].T)]
    assert min(val_rows) >= 0
    truth = np.repeat([True, False], len(fold["val"]))
    fixed = 130  # Fixed-epoch sensitivity from the pilot; only validation selects the primary result.
    assert hist["patience"] == 10
    views, history, captures = {}, {}, {}
    graph_epochs, knn_hashes = [], []
    steps = best = stop = 0
    graph = prefix = None
    known = binary_pairs()
    with (
        TemporaryDirectory(prefix="dhg-triplet-") as tmp,
        chdir(tmp),
        open(os.devnull, "w", encoding="utf8") as quiet,
        redirect_stdout(quiet),
    ):
        batch = list(author.Dataset(cfg, author.prepare_data(cfg))[0])
        anchor, selected = trace_fold(author, cfg, batch, known & (batch[4].numpy() == 0))
        assert array_hash(selected) == ANCHOR_IDS
        np.testing.assert_allclose(anchor["existence_loss"], ANCHOR_LOSS, atol=1e-6, rtol=0)
        batch[2:6] = [(pos, neg), (torch.from_numpy(pairs), pos[:0]), target, target]
        fit_mask = (target.numpy() > 0).astype(np.float32)
        expected_knn = []
        for index, key, profile in (
            (9, "sim_m1", fit_mask),
            (1, "sim_m2", fit_mask),
            (8, "sim_d1", fit_mask.T),
            (0, "sim_d2", fit_mask.T),
        ):
            orig = batch[index].float().numpy()
            arr = data[key]
            matched = r4.gip(profile) if arr.ndim == 0 else arr.astype(np.float32)
            assert orig.shape == matched.shape
            views[key] = {
                "bundled": array_hash(orig),
                "r4": array_hash(matched),
                "different": int(np.count_nonzero(orig != matched)),
                "max_abs": float(np.max(np.abs(orig - matched))),
            }
            if arm == "r4_views":
                assert (views[key]["different"] > 0) == (key == "sim_m1")
                batch[index] = torch.from_numpy(matched)
            assoc = target if index in (9, 1) else target.T
            expected_knn.append(array_hash(torch.cat([assoc, batch[index].float()], dim=1)))
        cfg.seed = args.seed + fold_index  # R4 model initialization; negative sampling keeps args.seed.
        author.seed_torch(cfg.seed)
        author.hypergraph_builder.cache.clear()
        author.hypergraph_builder.access_count.clear()
        model = author.HeterogenousGraphCLAMIR(cfg.mi_num, cfg.dis_num, [256, 256], 64, cfg)
        parameters = sum(p.numel() for p in model.parameters())
        hgt = sum(isinstance(m, HGTConv) for m in model.modules())
        assert parameters == 2548037 and hgt > 0
        optim = torch.optim.AdamW(model.parameters(), lr=0.0001, weight_decay=1e-5)
        if trace_training is not None:
            return trace_training(author, model, batch, optim, cfg, fold, info)
        if native_prefix:
            path = OUT / (arm + ".npz")
            reference = read_json(path.with_suffix(".json"))
            assert reference["scores_sha256"] == digest(path)
            cfg.epoch = reference["selected_epoch"]
            _, _, heads, _ = author.train_epoch_optimized(model, batch, optim, cfg)
            with np.load(path) as saved:
                np.testing.assert_array_equal(pairs, saved["pairs"])
                np.testing.assert_array_equal(heads.numpy(), saved["selected"])
            write_json(
                OUT / (arm + "-native-prefix.json"),
                {
                    "epoch": cfg.epoch,
                    "pairs": len(pairs),
                    "heads_sha256": array_hash(heads),
                    "source_scores_sha256": digest(path),
                },
            )
            return
        make_graph = author.create_hetero_data_optimized
        make_knn = author.constructHW_knn
        loss = author.SimplifiedMultiTypeAssociationLoss.forward

        def graph_check(batch_items, *extra):
            nonlocal graph
            graph = make_graph(batch_items, *extra)
            for src, dst, ids in (("miRNA", "disease", pos), ("disease", "miRNA", pos.flip([1]))):
                edges = graph[src, "associates", dst]
                assert torch.equal(edges.edge_index.T, ids)
                assert torch.equal(edges.edge_attr.ravel(), target[tuple(pos.T)])
            graph_epochs.append(steps + (1 if extra else 0))
            return graph

        def knn(x, *a, **kw):
            knn_hashes.append(array_hash(x))
            assert knn_hashes[-1] == expected_knn[len(knn_hashes) - 1]
            return make_knn(x, *a, **kw)

        def check_loss(obj, p, n, pred, t):
            assert torch.equal(p, pos) and torch.equal(n, neg) and torch.equal(t, target)
            assert torch.equal(obj.class_weights, criterion.class_weights)
            return loss(obj, p, n, pred, t)

        def before(module, xs):
            nonlocal prefix
            if module is model:
                prefix = xs[:-1]
                assert xs[-1] is graph

        def after(*_):
            nonlocal steps, best, stop
            steps += 1
            if steps % 10:
                return
            prng, nrng = random.getstate(), np.random.get_state()
            try:
                with torch.random.fork_rng(devices=[]):
                    snap = deepcopy(model)
                    _, _, scores, _ = author.test_optimized(snap, batch, *prefix, graph.clone().detach())
            finally:
                random.setstate(prng)
                np.random.set_state(nrng)
            heads = scores.numpy().copy()
            assert heads.shape == (len(pairs), 5) and np.isfinite(heads).all()
            assert heads.min() >= 0 and heads.max() <= 1
            np.testing.assert_allclose(heads[:, 1:].sum(1), 1, atol=2e-6, rtol=0)
            vs = heads[val_rows, 0] * heads[val_rows, 1 + val[:, 2]]
            history[steps] = binary(truth, vs)["aupr"]
            print(
                f"{arm} fold {fold_index} epoch {steps}, validation AUPR {history[steps]:.6f}",
                file=sys.stderr,
                flush=True,
            )
            if not stop and (not best or history[steps] > history[best]):
                best = steps
                captures["selected"] = heads
            if steps == fixed:
                captures["fixed"] = heads
            if not stop and (steps - best >= 10 * hist["patience"] or steps == cfg.epoch):
                stop = steps
            if stop and steps >= fixed:
                raise Finished

        with (
            patch.object(author, "create_hetero_data_optimized", graph_check),
            patch.object(author, "constructHW_knn", knn),
            patch.object(author.SimplifiedMultiTypeAssociationLoss, "forward", check_loss),
            model.register_forward_pre_hook(before),
            optim.register_step_post_hook(after),
        ):
            try:
                author.train_epoch_optimized(model, batch, optim, cfg)
            except Finished:
                pass
            else:
                raise AssertionError("Missing checkpoint")
    assert knn_hashes == expected_knn and set(captures) == {"fixed", "selected"}
    path = archive_path(arm, fold_index)
    path.parent.mkdir(exist_ok=True)
    np.savez_compressed(path, pairs=pairs, **captures)
    metrics = {}
    with np.load(path) as saved:
        for key, epoch in (("fixed", fixed), ("selected", best)):
            heads = saved[key]
            metrics[key] = score(fold, data["Y"], args, lookup, heads[:, 0], heads[:, 1:], fold_index)
            assert abs(metrics[key]["validation"]["aupr"] - history[epoch]) < 1e-12
    write_json(
        path.with_suffix(".json"),
        {
            "arm": arm,
            "release": revision,
            "anchor_loss": anchor["existence_loss"],
            "anchor_negatives": ANCHOR_IDS,
            "parameters": parameters,
            "hgt_layers": hgt,
            "fit": info,
            "fit_negatives": len(neg),
            "negative_ids": array_hash(neg),
            "split_sha256": meta["scores_sha256"],
            "views": views,
            "knn_input_hashes": knn_hashes,
            "graph_builds": graph_epochs,
            "seed": cfg.seed,
            "validation_aupr": history,
            "selected_epoch": best,
            "stop_epoch": stop,
            "fixed_epoch": fixed,
            "trained": steps,
            "metrics": metrics,
            "scores_sha256": digest(path),
        },
    )


def components(heads, lookup, triples):
    i, j, k = triples.T
    rows = lookup[i, j]
    assert rows.min() >= 0
    existence, types = heads[rows, 0], heads[rows, 1 + k]
    return np.stack([existence, types, existence * types])


def verify(fold_index=0, arms=None):
    data, args, fold, meta = inputs(fold_index)
    native = native_draws(fold_index, fold["test"], data["Y"].shape)
    expected_pairs = evaluation_pairs(fold_index, fold, data["Y"].shape)
    if arms is None:
        control = archive_path("r4_views", fold_index)
        has_control = fold_index == 0 or control.exists() or control.with_suffix(".json").exists()
        arms = ("bundled", "r4_views") if has_control else ("bundled",)
    for arm in arms:
        path = archive_path(arm, fold_index)
        row = read_json(path.with_suffix(".json"))
        assert row["scores_sha256"] == digest(path)
        trajectory = {int(k): v for k, v in row["validation_aupr"].items() if int(k) <= row["stop_epoch"]}
        assert max(trajectory, key=trajectory.get) == row["selected_epoch"]
        assert row["split_sha256"] == meta["scores_sha256"] and row["seed"] == args.seed + fold_index
        np.testing.assert_array_equal(list(trajectory), np.arange(10, row["stop_epoch"] + 1, 10))
        for epoch in trajectory:
            best = max((e for e in trajectory if e <= epoch), key=trajectory.get)
            assert (epoch - best >= 100 or epoch == 650) == (epoch == row["stop_epoch"])
        with np.load(path) as z:
            np.testing.assert_array_equal(z["pairs"], expected_pairs)
            lookup = np.full(data["Y"].shape[:2], -1)
            lookup[tuple(z["pairs"].T)] = np.arange(len(z["pairs"]))
            for key in ("fixed", "selected"):
                heads = z[key]

                pos = components(heads, lookup, fold["test"])[2]
                threshold = row["metrics"][key]["validation"]["threshold"]
                val = np.vstack([fold["val"], fold["val_neg"]])
                val_scores = components(heads, lookup, val)[2]
                truth = np.repeat([True, False], len(fold["val"]))
                val_metrics = binary(truth, val_scores, drop_intermediate=False)
                assert val_metrics == row["metrics"][key]["validation"]
                for pool, draws in (("r4_draws", fold["test_negs"]), ("native_draws", native)):
                    results = []
                    for ids in draws:
                        neg = components(heads, lookup, ids)[2]
                        credits = (pos[:, None] > neg) + 0.5 * (pos[:, None] == neg)
                        scores = np.r_[pos, neg]
                        order = np.argsort(-scores, kind="stable")
                        ends = np.r_[np.flatnonzero(np.diff(scores[order])), len(scores) - 1]
                        tp = np.cumsum(order < len(pos))[ends]
                        precision = np.r_[1.0, tp / (ends + 1)]
                        recall = np.r_[0.0, tp / len(pos)]
                        f1 = 2 * (pos >= threshold).sum() / (len(pos) + (scores >= threshold).sum())
                        results.append([credits.mean(), np.trapz(precision, recall), f1])
                    stats = row["metrics"][key][pool]
                    np.testing.assert_allclose(
                        np.mean(results, axis=0),
                        [stats["auc"], stats["aupr"], stats["f1_validation"]],
                        atol=1e-12,
                        rtol=0,
                    )
        print(f"{arm} fold {fold_index}: verified selection and both checkpoints on 20 test draws")


def head_comparison():
    data, _, fold, _ = inputs()
    shape = data["Y"].shape[:2]
    pos = fold["test"]
    neg = fold["test_negs"]
    counts = np.bincount(pos[:, 2], minlength=4)
    results = {}
    for name, path in (
        ("r4", DIRECTORY / "multi-selected.npz"),
        ("bundled", OUT / "bundled.npz"),
        ("r4_views", OUT / "r4_views.npz"),
    ):
        with np.load(path) as z:
            heads = np.column_stack([z["existence"], z["types"]]) if name == "r4" else z["selected"]
            lookup = np.full(shape, -1)
            lookup[tuple(z["pairs"].T)] = np.arange(len(z["pairs"]))

            pp = components(heads, lookup, pos)
            credits = []
            for draw in neg:
                a, b = pp[:, :, None], components(heads, lookup, draw)[:, None, :]
                credits.append(((a > b) + 0.5 * (a == b)).mean((1, 2)))
            avg = np.mean(credits, axis=0)
            record = read_json(path.with_suffix(".json"))["metrics"]
            if name != "r4":
                record = record["selected"]
            assert abs(avg[-1] - record["r4_draws"]["auc"]) < 1e-12
            prediction = heads[lookup[tuple(pos[:, :2].T)], 1:].argmax(1)
            confusion = np.zeros((4, 4), int)
            np.add.at(confusion, (pos[:, 2], prediction), 1)
            np.testing.assert_array_equal(confusion.sum(1), counts)
            results[name] = {
                "auc_existence": float(avg[0]),
                "auc_type": float(avg[1]),
                "auc_joint": float(avg[2]),
                "type_confusion_by_test_triple": confusion.tolist(),
                "scores_sha256": digest(path),
            }
    write_json(
        OUT / "head-comparison.json",
        {
            "test_triples": len(pos),
            "test_support": counts.tolist(),
            "pool": "ten R4 draws, validation-selected epochs",
            "results": results,
        },
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("arm", choices=["bundled", "r4_views", "verify", "native-prefix"])
    parser.add_argument("--fold", type=int, choices=range(5), default=0)
    options = parser.parse_args()
    arm = options.arm
    if options.fold and arm == "native-prefix":
        parser.error("The native-prefix check belongs to fold zero.")
    sys.argv = sys.argv[:1]
    if arm == "verify":
        verify(options.fold)
        if options.fold == 0:
            head_comparison()
    elif arm == "native-prefix":
        run("bundled", native_prefix=True)
    else:
        run(arm, fold_index=options.fold)
