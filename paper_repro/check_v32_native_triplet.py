"""Run the five-type release port on the triplet folds with HMDD scalar targets and R4 inputs."""
import argparse
import hashlib
import io
import os
import random
import subprocess
import sys
from contextlib import chdir, nullcontext, redirect_stdout
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from torch_geometric.nn import HGTConv

import prepare_v32 as prep
from check_r4_tdrc_v32_axes import DATA, HISTORY, OUT
from check_table4_test_draw_mask import sample_pairs
from check_v20_release_loss import draw_metrics, r4, score
from check_v20_release_triplet import Finished, array_hash
from check_v32_label_order_lineage import collapse
from research_score import binary, digest, read_json, write_json


STEM = OUT / "native-triplet-fold0"
FORK_REV = "eaa25003cb14d7230e801dd15c19aec7380bbdc9"


def effective_weights(counts, beta):
    take = [prep.SOURCE_TYPES.index(k) for k in prep.RELEASE_TYPES]
    source_counts = np.asarray(counts, dtype=np.float32)[np.argsort(take)]
    w = (1 - beta) / (1 - beta ** np.maximum(source_counts, 1))
    return (w * len(w) / w.sum())[take].tolist()


def inputs(fold_index=0, split_seed=None, include_validation=False):
    lineage = read_json(OUT / "scalar-label-order-lineage.json")["v32"]["fit_folds"][fold_index]
    scalar = read_json(OUT / "historical-scalar-fold0.json")
    split = OUT / f"r4-fold{fold_index}-seed1234.npz"
    meta = read_json(split.with_suffix(".json"))
    assert lineage["fold"] == fold_index and digest(split) == lineage["split_sha256"] == meta["scores_sha256"]
    assert digest(DATA) == meta["input_sha256"]
    assert digest(HISTORY) == meta["historical_sha256"] and digest(Path(r4.__file__)) == meta["code_sha256"]
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    with np.load(DATA) as z:
        labels = z["Y"].astype(bool)
        fold = r4.make_splits(z["Y"], args, np.random.default_rng(args.seed if split_seed is None else split_seed))[fold_index]
        if split_seed is None:
            with np.load(split) as s:
                for key, ids in fold.items():
                    np.testing.assert_array_equal(ids, s[key])
        original_split = fold
        if include_validation:
            assert split_seed is not None
            fold = dict(fold, train=np.vstack((fold["train"], fold["val"])))
        fit = np.zeros_like(labels)
        fit[tuple(fold["train"].T)] = True
        assert fit.sum() == len(fold["train"])
        mask = fit.any(2).astype(np.float32)
        views = [r4.gip(mask), z["sim_m2"], r4.gip(mask.T), z["sim_d2"]]
        assert str(z["sim_m1"].item()).lower() == str(z["sim_d1"].item()).lower() == "gip"
    take = [prep.SOURCE_TYPES.index(k) for k in prep.RELEASE_TYPES]
    priority = [prep.RELEASE_TYPES.index(k) for k in scalar["order_first_to_last"]]
    target = torch.from_numpy(collapse(fit[:, :, take], priority)).float()
    for key in (("test",) if include_validation else ("val", "test")):
        m, d, k = fold[key].T
        assert not fit[m, d, k].any() and labels[m, d, k].all()
        assert not (target[m, d].numpy() == 1 + np.argsort(take)[k]).any()
    counts = np.bincount(target.numpy().astype(int).ravel())[1:].tolist()
    assert np.array_equal(target.numpy() > 0, mask)
    if split_seed is None:
        assert counts == lineage["supports"]["historical_names_tissue_5"]
    weights = effective_weights(counts, args.beta)
    path = OUT / "tdrc-triplet-v32-scores.npz"
    assert digest(path) == scalar["native_sha256"]
    with np.load(path) as z:
        if split_seed is None:
            np.testing.assert_array_equal(z[f"b7_{fold_index}_pos"], np.ravel_multi_index(fold["test"].T, labels.shape))
        native = np.stack(np.unravel_index(z[f"b7_{fold_index}_native_neg"], labels.shape), axis=-1)
        assert native.shape == (10, len(fold["test"]), 3) and not labels[tuple(native.reshape(-1, 3).T)].any()
    pairs = np.unique(np.vstack([ids.reshape(-1, 3)[:, :2] for ids in
                                 (fold["val"], fold["val_neg"], fold["test"], fold["test_negs"], native)]), axis=0)
    lookup = np.full(mask.shape, -1)
    lookup[tuple(pairs.T)] = np.arange(len(pairs))
    contract = dict(fit_counts=counts, weights=weights, split_sha256=lineage["split_sha256"], native_sha256=scalar["native_sha256"])
    if split_seed is not None:
        parts = {k: array_hash(original_split[k]) for k in sorted(original_split)}
        split_digest = hashlib.sha256(repr(sorted(parts.items())).encode("ascii")).hexdigest()
        contract.update(split_sha256=split_digest, split_seed=split_seed, split_arrays_sha256=parts)
    return args, labels, fold, views, target, native, pairs, lookup, contract


def packaged_views(views, labels, condition):
    files = ("M_GSM.txt", "M_FSM.txt", "D_SSM2.txt", "D_SSM1.txt")
    if condition == "historical_fork":
        result = []
        for name in files:
            blob = subprocess.check_output(["git", "show", f"{FORK_REV}:v3.2_spld_paper_pipeline/{name}"],
                                           cwd=prep.ROOT)
            result.append(np.loadtxt(io.BytesIO(blob)).astype(np.float32))
        for index in (1, 3):
            np.testing.assert_array_equal(result[index - 1], result[index])
            np.testing.assert_allclose(result[index], views[index], rtol=0, atol=1e-7)
        return result
    manifest = read_json(prep.DATA / "manifest.json")["data"]["variants"]["standard"]
    packaged = []
    for name in files:
        path = prep.DATA / "standard" / prep.DATASET / name
        assert digest(path) == manifest[name]
        packaged.append(np.loadtxt(path))
    np.testing.assert_array_equal(packaged[0], prep.gip(labels.any(2).astype(float)))
    np.testing.assert_array_equal(packaged[2], packaged[3])
    packaged = [v.astype(np.float32) for v in packaged]
    for index in (1, 3):
        np.testing.assert_array_equal(packaged[index], views[index])
    indices = {"full_mirna": (0,), "semantic_disease": (2,), "both": (0, 2)}[condition]
    result = list(views)
    for index in indices:
        assert np.any(views[index] != packaged[index])
        result[index] = packaged[index]
    return result


def train(author, cfg, batch, weights, val_ids, val_rows, val_truth, prefix_epochs=None, fixed_epochs=False,
          knn_probe=None, knn_refresh=None, reference_heads=None, type_loss_weights=None, population_epoch=None,
          readout_epoch=None, selection_anchor=None):
    active_weights = weights if type_loss_weights is None else type_loss_weights
    target = batch[4]
    pos, neg = batch[2]
    author.seed_torch(cfg.seed)
    author.hypergraph_builder.cache.clear()
    author.hypergraph_builder.access_count.clear()
    model = author.HeterogenousGraphCLAMIR(cfg.mi_num, cfg.dis_num, [256, 256], 64, cfg)
    hgt = sum(isinstance(m, HGTConv) for m in model.modules())
    assert hgt == 2
    params = sum(p.numel() for p in model.parameters())
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0001, weight_decay=1e-5)
    graph_builder, knn = author.create_hetero_data_optimized, author.constructHW_knn
    loss = author.SimplifiedMultiTypeAssociationLoss.forward
    expected = [array_hash(torch.cat((a, batch[i]), dim=1)) for a, i in
                ((target, 9), (target, 1), (target.T, 8), (target.T, 0))]
    graph = prefix = reconstructed = None
    steps = best = loss_calls = 0
    edges_at, knn_hashes, history, captures = [], [], {}, {}

    def check_graph(items, *extra):
        nonlocal graph, reconstructed
        graph = graph_builder(items, *extra)
        for src, dst, ids in (("miRNA", "disease", pos), ("disease", "miRNA", pos.flip([1]))):
            edge = graph[src, "associates", dst]
            assert torch.equal(edge.edge_index.T, ids) and torch.equal(edge.edge_attr.ravel(), target[tuple(pos.T)])
        edges_at.append(steps + (1 if extra else 0))
        if knn_probe and edges_at[-1] == 10:
            reconstructed = tuple(x.detach().clone() for x in extra)
        return graph

    def check_knn(x, *args, **kw):
        knn_hashes.append(array_hash(x))
        assert knn_hashes[-1] == expected[len(knn_hashes) - 1]
        return knn(x, *args, **kw)

    def check_loss(criterion, p, n, pred, gold):
        nonlocal loss_calls
        assert torch.equal(p, pos) and torch.equal(n, neg) and torch.equal(gold, target)
        if not loss_calls:
            torch.testing.assert_close(criterion.class_weights, weights, rtol=1e-4, atol=1e-6)
            criterion.class_weights.copy_(active_weights)
        assert torch.equal(criterion.class_weights, active_weights) and pred.shape == (*target.shape, 6)
        loss_calls += 1
        return loss(criterion, p, n, pred, gold)

    def before(module, xs):
        nonlocal prefix
        if module is model:
            prefix = xs[:-1]
            assert xs[-1] is graph
            if knn_refresh:
                knn_refresh.observe(steps + 1, prefix[2:])

    def collect_population(module, xs, result):
        assert not module.training and "population" not in captures
        captures["population"] = result[0].detach().cpu().numpy().copy()

    def after(*_):
        nonlocal steps, best
        steps += 1
        if readout_epoch is not None:
            if steps == readout_epoch:
                evaluation = (*prefix[:2], *knn_refresh.active)
                _, _, scores, _ = author.test_optimized(deepcopy(model), batch, *evaluation, graph.clone().detach())
                captures["readout"] = scores.numpy().copy()
                raise Finished
            return
        if steps % 10 or prefix_epochs:
            return
        prng, nrng = random.getstate(), np.random.get_state()
        try:
            with torch.random.fork_rng(devices=[]):
                evaluation = (*prefix[:2], *knn_refresh.active) if knn_refresh else prefix
                if knn_refresh:
                    eval_rng = torch.get_rng_state()
                eval_model = deepcopy(model)
                hook = eval_model.register_forward_hook(collect_population) if steps == population_epoch else nullcontext()
                with hook:
                    _, _, scores, _ = author.test_optimized(eval_model, batch, *evaluation, graph.clone().detach())
                del eval_model
                if knn_refresh and steps in (10, 30):
                    # Keep the same RNG, trained weights, HGT and query IDs when replacing the inference KNN.
                    with torch.random.fork_rng(devices=[]):
                        torch.set_rng_state(eval_rng)
                        random.setstate(prng)
                        np.random.set_state(nrng)
                        _, _, static, _ = author.test_optimized(deepcopy(model), batch, *prefix[:2],
                                                               *knn_refresh.original, graph.clone().detach())
                    captures[f"static_eval{steps}"] = static.numpy().copy()
        finally:
            random.setstate(prng)
            np.random.set_state(nrng)
        heads = scores.numpy().copy()
        if selection_anchor is not None and steps == selection_anchor[0]:
            np.testing.assert_array_equal(heads, selection_anchor[1])
            print(f"Verified fixed-epoch predictions at epoch {steps}", file=sys.stderr, flush=True)
        assert heads.shape == (len(batch[3][0]), 6) and np.isfinite(heads).all()
        np.testing.assert_allclose(heads[:, 1:].sum(1), 1, atol=2e-6, rtol=0)
        val_scores = heads[val_rows, 0] * heads[val_rows, 1 + val_ids]
        history[steps] = binary(val_truth, val_scores)["aupr"]
        if reference_heads is not None and steps in (10, 30):
            np.testing.assert_array_equal(heads, reference_heads[f"epoch{steps}"])
            np.testing.assert_array_equal(captures[f"static_eval{steps}"], reference_heads[f"static_eval{steps}"])
            print(f"Verified epoch {steps} scores against fixed run", file=sys.stderr, flush=True)
        if knn_probe and steps == 10:
            assert edges_at == [0, 5, 10] and len(reconstructed) == 2
            with torch.random.fork_rng(devices=[]):
                try:
                    audit_probe = knn_probe(author, model, batch, prefix, graph, reconstructed, val_rows,
                                            val_ids, val_truth, heads)
                    captures["knn_probe"] = audit_probe
                finally:
                    random.setstate(prng)
                    np.random.set_state(nrng)
        if not best or history[steps] > history[best]:
            best = steps
            if not fixed_epochs:
                captures["selected"] = heads
        if fixed_epochs and steps == 10:
            captures["epoch10"] = heads
        if steps == 30:
            captures["epoch30"] = heads
        if steps % 50 == 0:
            print(f"epoch {steps}, best validation epoch {best}", file=sys.stderr, flush=True)
        if steps - best >= 100 or steps == cfg.epoch or steps == population_epoch:
            raise Finished

    if prefix_epochs:
        cfg.epoch = prefix_epochs
    with (patch.object(author, "create_hetero_data_optimized", check_graph),
          patch.object(author, "constructHW_knn", check_knn),
          patch.object(author.SimplifiedMultiTypeAssociationLoss, "forward", check_loss),
          model.register_forward_pre_hook(before), optimizer.register_step_post_hook(after)):
        try:
            result = author.train_epoch_optimized(model, batch, optimizer, cfg)
        except Finished:
            expected_keys = {"epoch10" if fixed_epochs else "selected", "epoch30"}
            if knn_probe:
                expected_keys.add("knn_probe")
            if knn_refresh:
                expected_keys.update(("static_eval10", "static_eval30"))
            if population_epoch is not None:
                assert steps == best == population_epoch
                expected_keys.add("population")
                if steps < 30:
                    expected_keys -= {"epoch30", "static_eval30"}
            if readout_epoch is not None:
                assert steps == readout_epoch and set(captures) == {"readout"}
            else:
                assert not prefix_epochs and set(captures) == expected_keys
        else:
            assert prefix_epochs and steps == prefix_epochs
            captures["prefix"] = result[2].numpy()
    assert expected == knn_hashes and loss_calls == steps
    return captures, dict(parameters=params, hgt_layers=hgt, fit_pairs=len(pos), fit_negatives=len(neg),
                          fit_negative_ids=array_hash(neg), graph_epochs=edges_at, knn_input_sha256=knn_hashes,
                          best_epoch=best, stop_epoch=steps, validation_aupr=history)


def fixed_hgt_cadence(path):
    before = path.read_text(encoding="utf-8")
    start = "            if last_mi_sim_recon is None or last_dis_sim_recon is None:"
    end = "            if update_graph:"
    assert before.count(start) == 1
    condition = before[before.index(start):before.index(end, before.index(start))]
    assert "if mi_diff > similarity_change_threshold or dis_diff > similarity_change_threshold:" in condition
    after = prep.replace_once(before, condition, "            update_graph = (epoch % 5 == 0)\n\n")
    path.write_text(after, encoding="utf-8")


def direct_log_source(source):
    old = """        return F.cross_entropy(
            type_logits, valid_type_indices,
            weight=self.class_weights,
            label_smoothing=self.label_smoothing,
            reduction='mean'
        )"""
    new = """        assert self.label_smoothing == 0
        selected = type_logits.gather(1, valid_type_indices[:, None]).flatten()
        assert torch.all(torch.isfinite(selected) & (selected > 0))
        weights = self.class_weights[valid_type_indices]
        return -(weights * selected.log()).sum() / weights.sum()"""
    return prep.replace_once(source, old, new)


def run(prefix_only, fold_index=0, view_condition=None, fixed_hgt=False, release_snapshots=False, knn_probe=None,
        knn_refresh=None, without_type_smoothing=False, direct_log=False, select_knn=False, all_fit_types=False,
        full_weight_denominator=False, recount_type_weights=False, split_seed=None, fit_only_negatives=False,
        capture_population=False, readout_epoch=None, include_validation=False, selection_anchor=None,
        preserve_scalar_mass=False, preserve_full_mass=False):
    stem = OUT / f"native-triplet-fold{fold_index}"
    if include_validation:
        assert readout_epoch is not None
        data = inputs(fold_index, split_seed, include_validation=True)
    else:
        data = inputs(fold_index, split_seed)
    args, labels, fold, views, target, native, pairs, lookup, prev = data
    if readout_epoch is not None:
        assert fit_only_negatives and knn_refresh and recount_type_weights and not capture_population
        assert readout_epoch > 0 and readout_epoch % 10 == 0
    if selection_anchor is not None:
        assert readout_epoch is None and select_knn and fit_only_negatives and recount_type_weights
        assert not capture_population and not prefix_only
    if split_seed is not None:
        assert select_knn and split_seed != args.seed
    if fit_only_negatives:
        assert split_seed is not None
    if capture_population:
        assert fit_only_negatives and select_knn and not prefix_only
    config = prep.HERE / "evidence/cpu-plan/v32-K_star-1234-cpu/config.json"
    cfg = SimpleNamespace(**read_json(config)["args"])
    assert (cfg.epoch, cfg.seed, cfg.n_head) == (650, 1234, 8)
    assert (args.eval_every, args.patience, args.epochs) == (10, 10, cfg.epoch)
    fixed_snapshots = bool(view_condition or fixed_hgt or release_snapshots)
    if without_type_smoothing:
        assert fixed_hgt and knn_refresh and not knn_refresh.hold_first
    if direct_log:
        assert without_type_smoothing
    if all_fit_types:
        assert direct_log
    if full_weight_denominator:
        assert all_fit_types
    if recount_type_weights:
        assert direct_log and (not all_fit_types or full_weight_denominator)
    if preserve_scalar_mass or preserve_full_mass:
        assert recount_type_weights and fixed_hgt and not select_knn and split_seed is None
        assert not (preserve_scalar_mass and preserve_full_mass)
        assert all_fit_types == preserve_scalar_mass
    reference_heads = None
    if select_knn:
        assert without_type_smoothing and not knn_probe
    if fixed_snapshots:
        assert not prefix_only
        if fixed_hgt:
            stem = OUT / f"native-hgt-five-fold{fold_index}"
            if knn_refresh:
                stem = OUT / f"{knn_refresh.run_name}-fold{fold_index}"
                if without_type_smoothing:
                    stem = OUT / f"native-knn-no-smoothing-fold{fold_index}"
                if direct_log:
                    stem = OUT / f"native-knn-direct-log-fold{fold_index}"
                if all_fit_types:
                    stem = OUT / f"native-knn-all-fit-types-fold{fold_index}"
                if full_weight_denominator:
                    stem = OUT / f"native-knn-all-fit-weight-sum-fold{fold_index}"
                if recount_type_weights:
                    name = "native-knn-full-count-weights" if all_fit_types else "native-knn-scalar-full-count-weights"
                    if preserve_scalar_mass:
                        name = "native-knn-preserve-scalar-mass"
                    elif preserve_full_mass:
                        name = "native-knn-preserve-full-mass"
                    stem = OUT / f"{name}-fold{fold_index}"
        elif release_snapshots:
            stem = OUT / f"native-release-fixed-epochs-fold{fold_index}"
        else:
            assert fold_index == 0
            stem = OUT / f"native-view-fold0-{view_condition}"
            views = packaged_views(views, labels, view_condition)
        if split_seed is not None:
            stem = stem.with_name(f"{stem.name}-split{split_seed}-selected")
            if fit_only_negatives:
                stem = stem.with_name(stem.name + "-fit-only-negatives")
            fixed_snapshots = False
        elif select_knn:
            path = stem.with_suffix(".npz")
            old_run = read_json(stem.with_suffix(".json"))
            assert digest(path) == old_run["scores_sha256"] and old_run["split_sha256"] == prev["split_sha256"]
            with np.load(path) as saved:
                np.testing.assert_array_equal(saved["pairs"], pairs)
                reference_heads = {k: saved[k] for k in ("epoch10", "static_eval10", "epoch30", "static_eval30")}
            stem = stem.with_name(stem.name + "-selected")
            fixed_snapshots = False
        else:
            cfg.epoch = 30
    cfg.seed = args.seed + fold_index
    counts = prev["fit_counts"]
    cfg.class_weights = prev["weights"]
    weights = torch.tensor(cfg.class_weights)
    pos = torch.nonzero(target)
    sampler_inputs = {"train": fold["train"]} if fit_only_negatives else fold
    neg = torch.from_numpy(sample_pairs(sampler_inputs, target.shape, args, fit_only=fit_only_negatives)[1])
    assert not target[tuple(neg.T)].any()
    m1, m2, d1, d2 = map(torch.from_numpy, views)
    batch = [d2, m2, (pos, neg), (torch.from_numpy(pairs), pos[:0]), target, target, None, None, d1, m1]
    val = np.vstack((fold["val"], fold["val_neg"]))
    val_rows = lookup[tuple(val[:, :2].T)]
    to_port = np.array([prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])
    truth = np.arange(len(val)) < len(fold["val"])
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    prefix_epochs = read_json(stem.with_suffix(".json"))["best_epoch"] if prefix_only else None
    with TemporaryDirectory(prefix="dhg32-triplet-") as tmp, chdir(tmp), open(os.devnull, "w", encoding="utf8") as quiet, redirect_stdout(quiet):
        scratch = Path(tmp)
        (scratch / "release_manifest.json").write_bytes((prep.HERE / "release_manifest.json").read_bytes())
        with patch.multiple(prep, HERE=scratch, PORT=scratch / "port"):
            generated = prep.materialize_port(counts)
        if fixed_hgt:
            name = "main_experiments_hetero1.py"
            main_file = scratch / "port" / name
            fixed_hgt_cadence(main_file)
            if without_type_smoothing:
                source = prep.replace_once(main_file.read_text(encoding="utf-8"),
                                           "self.label_smoothing = 0.1", "self.label_smoothing = 0.0")
                if direct_log:
                    source = direct_log_source(source)
                if all_fit_types:
                    start = "        selected = type_logits.gather(1, valid_type_indices[:, None]).flatten()"
                    end = "        return -(weights * selected.log()).sum() / weights.sum()"
                    assert source.count(start) == source.count(end) == 1
                    old = source[source.index(start):source.index(end) + len(end)]
                    new = """        labels = fit_type_mask[valid_indices[:, 0], valid_indices[:, 1]]
        assert labels.gather(1, valid_type_indices[:, None]).all()
        row, channel = torch.where(labels)
        selected = type_logits[row, channel]
        assert torch.all(torch.isfinite(selected) & (selected > 0))
        denominator = self.class_weights[valid_type_indices].sum()
        return -(self.class_weights[channel] * selected.log()).sum() / denominator"""
                    if full_weight_denominator:
                        new = prep.replace_once(new, "denominator = self.class_weights[valid_type_indices].sum()",
                                                "denominator = self.class_weights[channel].sum()")
                    source = prep.replace_once(source, old, new)
                main_file.write_text(source, encoding="utf-8")
            if knn_refresh:
                old = "                last_mi_sim_recon = mi_sim_recon.clone()"
                update = ("                G_mi_view1, G_mi_view2, G_dis_view1, G_dis_view2 = refresh_knn("
                          "epoch, association_matrix, mi_sim_recon, dis_sim_recon, hypergraph_construct_KNN)")
                main_file.write_text(prep.replace_once(main_file.read_text(encoding="utf-8"), old, update + "\n" + old),
                                     encoding="utf-8")
            generated[name] = prep.sha(main_file)
        sys.path.insert(0, str(scratch / "port"))
        import main_experiments_hetero1 as author
        for name in ("main_experiments_hetero1", "hetero_model", "hypergraph_construct_KNN"):
            assert Path(sys.modules[name].__file__).resolve().parent == scratch / "port"
        assert author.device.type == "cpu"
        type_loss_weights = None
        if all_fit_types:
            mask = torch.zeros(labels.shape, dtype=torch.bool)
            m, d, k = fold["train"].T
            mask[m, d, to_port[k]] = True
            assert mask.sum() == len(k) and torch.equal(mask.any(2), target > 0)
            for split in ("val", "test"):
                m, d, k = fold[split].T
                assert not mask[m, d, to_port[k]].any()
            author.fit_type_mask = mask
        if recount_type_weights:
            loss_counts = np.bincount(to_port[fold["train"][:, 2]], minlength=len(to_port)).tolist()
            if all_fit_types:
                assert loss_counts == mask.sum(dim=(0, 1)).tolist()
            type_loss_weights = torch.tensor(effective_weights(loss_counts, args.beta))
            if preserve_scalar_mass or preserve_full_mass:
                desired, active = (counts, loss_counts) if preserve_scalar_mass else (loss_counts, counts)
                original_mass = type_loss_weights.double() * torch.tensor(desired)
                type_loss_weights = (original_mass / torch.tensor(active)).float()
                torch.testing.assert_close(type_loss_weights.double() * torch.tensor(active),
                                           original_mass, rtol=1e-7, atol=0)
        if knn_refresh:
            author.refresh_knn = knn_refresh.rebuild
        reference = read_json(stem.with_suffix(".json")) if capture_population else None
        captures, audit = train(author, cfg, batch, weights, to_port[val[:, 2]], val_rows, truth,
                                prefix_epochs, fixed_epochs=fixed_snapshots, knn_probe=knn_probe,
                                knn_refresh=knn_refresh, reference_heads=reference_heads, type_loss_weights=type_loss_weights,
                                population_epoch=reference["best_epoch"] if capture_population else None,
                                **({"selection_anchor": selection_anchor} if selection_anchor is not None else {}),
                                **({"readout_epoch": readout_epoch} if readout_epoch is not None else {}))
        if selection_anchor is not None:
            assert selection_anchor[0] in audit["validation_aupr"]
            assert audit["graph_epochs"] == list(range(0, audit["stop_epoch"] + 1, 5))
            audit.update(seed=cfg.seed, split_sha256=prev["split_sha256"], fit_target_sha256=array_hash(target),
                         fit_triples_sha256=array_hash(fold["train"]), type_loss_counts=loss_counts,
                         view_sha256=list(map(array_hash, views)), code_sha256=generated,
                         verified_epoch=selection_anchor[0], verified_heads_sha256=array_hash(selection_anchor[1]))
            return pairs, captures["selected"], audit
        if readout_epoch is not None:
            assert audit["graph_epochs"] == list(range(0, readout_epoch + 1, 5))
            assert not audit["validation_aupr"]
            return pairs, captures["readout"], dict(epoch=readout_epoch, seed=cfg.seed, split_sha256=prev["split_sha256"],
                        fit_target_sha256=array_hash(target), fit_triples_sha256=array_hash(fold["train"]),
                        fit_triplets=len(fold["train"]), fit_pairs=audit["fit_pairs"], fit_negatives=audit["fit_negatives"],
                        fit_negative_ids=audit["fit_negative_ids"], type_loss_counts=loss_counts,
                        view_sha256=list(map(array_hash, views)), code_sha256=generated)
        if capture_population:
            path = stem.with_suffix(".npz")
            assert reference["code_sha256"] == generated and reference["scores_sha256"] == digest(path)
            assert reference["split_sha256"] == prev["split_sha256"] and reference["fit_negative_ids"] == audit["fit_negative_ids"]
            population = captures["population"]
            assert population.shape == (*target.shape, 6) and np.isfinite(population).all()
            assert np.all((0 <= population) & (population <= 1))
            np.testing.assert_allclose(population[:, :, 1:].sum(2), 1, rtol=0, atol=2e-6)
            with np.load(path) as archive:
                np.testing.assert_array_equal(archive["pairs"], pairs)
                np.testing.assert_array_equal(population[tuple(pairs.T)], archive["selected"])
                np.testing.assert_array_equal(captures["selected"], archive["selected"])
            return population
        if knn_refresh:
            audit["knn_refresh"] = knn_refresh.audit(audit["stop_epoch"])
        if split_seed is not None:
            audit.update(split_seed=split_seed, split_arrays_sha256=prev["split_arrays_sha256"])
            if fit_only_negatives:
                audit["negative_sampler"] = "pairs with no positive in train; train IDs only"
        elif select_knn:
            assert old_run["code_sha256"] == generated
            assert all(audit["validation_aupr"][int(e)] == v for e, v in old_run["validation_aupr"].items())
            audit["verified_prefix_scores_sha256"] = old_run["scores_sha256"]
        if fixed_hgt:
            assert audit["graph_epochs"] == list(range(0, audit["stop_epoch"] + 1, 5))
        if all_fit_types:
            audit["fit_type_mask_sha256"] = array_hash(mask)
        if recount_type_weights:
            audit.update(type_loss_counts=loss_counts, type_loss_weights=type_loss_weights.tolist())
    path = stem.with_suffix(".npz")
    if knn_probe:
        assert fixed_hgt and fixed_snapshots and fold_index == 0
        old = read_json(stem.with_suffix(".json"))
        assert digest(path) == old["scores_sha256"] and generated == old["code_sha256"]
        with np.load(path) as z:
            for key in ("epoch10", "epoch30"):
                np.testing.assert_array_equal(captures[key], z[key])
            np.testing.assert_array_equal(pairs, z["pairs"])
        write_json(OUT / "native-knn-interpretations-fold0.json", dict(fold=fold_index, epoch=10,
                   baseline_sha256=digest(path), split_sha256=prev["split_sha256"], **captures["knn_probe"]))
        return
    if prefix_only:
        assert digest(path) == read_json(stem.with_suffix(".json"))["scores_sha256"]
        with np.load(path) as z:
            np.testing.assert_array_equal(pairs, z["pairs"])
            np.testing.assert_array_equal(captures["prefix"], z["selected"])
        write_json(OUT / f"native-triplet-fold{fold_index}-prefix.json", dict(epoch=prefix_epochs, pairs=len(pairs), heads=6,
                   heads_sha256=array_hash(captures["prefix"]), scores_sha256=digest(path)))
        return
    np.savez_compressed(path, pairs=pairs, **captures)
    metrics = {}
    with np.load(path) as z:
        first = ("epoch10", 10) if fixed_snapshots else ("selected", audit["best_epoch"])
        for key, epoch in (first, ("epoch30", 30)):
            heads = z[key]
            metrics[key] = score(fold, labels, args, lookup, heads[:, 0], heads[:, 1 + to_port], native=native,
                                 fit_only_negatives=fit_only_negatives)
            np.testing.assert_allclose(metrics[key]["validation"]["aupr"], audit["validation_aupr"][epoch], atol=1e-12, rtol=0)
    write_json(stem.with_suffix(".json"), dict(**audit, release=prep.REVISION, code_sha256=generated,
               split_sha256=prev["split_sha256"], native_sha256=prev["native_sha256"], config_sha256=digest(config),
               seed=cfg.seed, fit_counts=counts, fit_weights=cfg.class_weights, release_channels=prep.RELEASE_TYPES,
               source_channels=prep.SOURCE_TYPES, fit_target_sha256=array_hash(target), view_sha256=list(map(array_hash, views)),
               view_order=["sim_m1", "sim_m2", "sim_d1", "sim_d2"], metrics=metrics, scores_sha256=digest(path)))


def compare():
    _, labels, fold, _, _, native, pairs, lookup, _ = inputs()
    selected = read_json(OUT / "historical-release-loss-fold0-selected.json")
    port = read_json(STEM.with_suffix(".json"))
    history = {int(k): v for k, v in port["validation_aupr"].items()}
    assert list(history) == list(range(10, port["stop_epoch"] + 1, 10))
    assert max(history, key=history.get) == port["best_epoch"]
    for epoch in history:
        prefix = [e for e in history if e <= epoch]
        best = max(prefix, key=history.get)
        assert (epoch - best >= 100 or epoch == 650) == (epoch == port["stop_epoch"])
    fixed = read_json(OUT / "historical-release-loss-fold0.json")
    val = np.vstack((fold["val"], fold["val_neg"]))
    val_truth = np.arange(len(val)) < len(fold["val"])
    val_neg = np.ravel_multi_index(fold["val_neg"].T, labels.shape)
    excluded = np.isin(np.ravel_multi_index(native.transpose(2, 0, 1), labels.shape), val_neg)
    pos = fold["test"]
    to_port = [prep.RELEASE_TYPES.index(k) + 1 for k in prep.SOURCE_TYPES]

    def measure(index, ex, tp):
        def points(ids):
            m, d, k = np.moveaxis(ids, -1, 0)
            ix = index[m, d]
            assert ix.min() >= 0
            return ex[ix] * tp[ix, k]
        validation = binary(val_truth, points(val), drop_intermediate=False)
        p, n = points(pos), points(native)
        metrics = draw_metrics(p, n, validation["threshold"])
        ordered = np.sort(p)
        wins = 2 * len(p) - np.searchsorted(ordered, n, "right") - np.searchsorted(ordered, n, "left")
        credit = wins / (2 * len(p))
        np.testing.assert_allclose(credit.mean(1).mean(), metrics["auc"], atol=1e-12, rtol=0)
        return dict(**metrics, draw_auc=credit.mean(1).tolist(), validation_aupr=validation["aupr"],
                    auc_without_validation_negatives=float(np.mean([c[~e].mean() for c, e in zip(credit, excluded, strict=True)])))

    def r4_result(file, expected, key):
        assert digest(file) == expected
        with np.load(file) as z:
            index = np.full(labels.shape[:2], -1)
            index[tuple(z["pairs"].T)] = np.arange(len(z["pairs"]))
            return measure(index, z[key + "existence"], z[key + "type"])

    path = STEM.with_suffix(".npz")
    assert digest(path) == port["scores_sha256"]
    rows = {}
    with np.load(path) as z:
        np.testing.assert_array_equal(z["pairs"], pairs)
        for checkpoint in ("selected", "epoch30"):
            heads = z[checkpoint]
            observed = measure(lookup, heads[:, 0], heads[:, to_port])
            expected = port["metrics"][checkpoint]["native_draws"]
            for metric, value in expected.items():
                np.testing.assert_allclose(observed[metric], value, atol=1e-12, rtol=0)
            rows[checkpoint] = {"port": observed}
    selection_path = OUT / "historical-release-loss-fold0-selected-scores.npz"
    for arm in ("scalar", "release_association"):
        chosen = r4_result(selection_path, selected["scores_sha256"], arm + "_")
        np.testing.assert_allclose(chosen["draw_auc"], selected["arms"][arm]["draw_auc"], atol=1e-12, rtol=0)
        rows["selected"][arm] = chosen
    rows["epoch30"]["scalar"] = r4_result(OUT / "historical-scalar-fold0-scores.npz", fixed["control_score_sha256"], "")
    rows["epoch30"]["release_association"] = r4_result(OUT / "historical-release-loss-fold0-scores.npz",
                                                        fixed["scores_sha256"], "release_association_")
    for arm in ("scalar", "release_association"):
        np.testing.assert_allclose(rows["epoch30"][arm]["draw_auc"], fixed["arms"][arm]["draw_auc"], atol=1e-12, rtol=0)
    write_json(OUT / "native-triplet-fold0-comparison.json", dict(
        selected_epochs={"port": port["best_epoch"], **{arm: selected["arms"][arm]["selection"]["best_epoch"]
                         for arm in ("scalar", "release_association")}}, metrics=rows,
        repeated_validation_negatives=excluded.sum(1).tolist(), split_sha256=port["split_sha256"],
        port_scores_sha256=port["scores_sha256"], r4_selected_scores_sha256=selected["scores_sha256"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5), default=0)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--verify-prefix", action="store_true")
    options.add_argument("--compare", action="store_true")
    options.add_argument("--view-condition", choices=("full_mirna", "semantic_disease", "both", "historical_fork"))
    options.add_argument("--fixed-hgt", action="store_true", help="refresh HGT every five epochs and capture epochs 10 and 30")
    options.add_argument("--release-snapshots", action="store_true", help="capture release checkpoints at epochs 10 and 30")
    cli = parser.parse_args()
    if cli.compare:
        if cli.fold:
            parser.error("--compare uses the three archived fold-0 comparison arms")
        compare()
    else:
        if cli.view_condition and cli.fold:
            parser.error("the input-view pilot is defined on fold 0")
        run(cli.verify_prefix, cli.fold, cli.view_condition, cli.fixed_hgt, cli.release_snapshots)
