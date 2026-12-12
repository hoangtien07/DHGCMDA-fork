"""Compare the scalar R4 and ported release losses on the same HMDD-derived fit targets."""
import argparse
from contextlib import redirect_stdout
from copy import copy
from hashlib import sha256
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from sklearn.metrics import roc_auc_score
from torch.nn import functional as F

from audit_release import HERE, REVISION, git
from check_r4_tdrc_v32_axes import DATA, HISTORY, OUT
from check_table4_test_draw_mask import sample_pairs
from check_v20_release_loss import training_function
from check_v32_label_order_lineage import collapse
from check_v32_release_r4_contract import compare_scores, definition
from check_v32_scalar_target_pilot import fit, r4, scalar_training
from check_v32_validation_checkpoint import check_validation_overlap, select_checkpoint
from prepare_v32 import PORT, RELEASE_TYPES, SOURCE_TYPES
from research_score import digest, read_json, write_json


def first_step(probs, labels, weights, smoothing):
    # Gradients in the space of temperature-scaled logits, before the model's softmax.
    z = probs.detach().double().log().requires_grad_()
    p = z.softmax(1)
    weights = weights.double()
    target = F.one_hot(labels, len(weights))
    scalar = -(weights * target * (p + 1e-9).log()).sum(1).mean()
    soft_target = (1 - smoothing) * target + smoothing / len(weights)
    manual = -(weights * soft_target * p.log_softmax(1)).sum() / weights[labels].sum()
    ce = F.cross_entropy(p, labels, weight=weights, label_smoothing=smoothing)
    g_scalar, g_ce, g_manual = [torch.autograd.grad(x, z, retain_graph=True)[0] for x in (scalar, ce, manual)]
    torch.testing.assert_close(manual, ce)
    torch.testing.assert_close(g_manual, g_ce)
    return dict(scalar_loss=scalar.item(), release_type_loss=ce.item(),
                gradient_norm_ratio=(g_ce.norm() / g_scalar.norm()).item(),
                gradient_cosine=F.cosine_similarity(g_scalar.flatten(), g_ce.flatten(), dim=0).item())


def paired_readout(arrays, pairs, shape, positives, draws, rows):
    lookup = np.full(shape[:2], -1)
    lookup[tuple(pairs.T)] = np.arange(len(pairs))
    baseline_ex, baseline_tp = arrays["scalar"]
    for arm, (ex, tp) in arrays.items():
        own, new_type, new_existence = [], [], []
        for neg in draws:
            m, d, k = np.unravel_index(np.r_[positives, neg], shape)
            ix = lookup[m, d]
            assert ix.min() >= 0
            truth = np.arange(len(k)) < len(positives)
            own.append(float(roc_auc_score(truth, ex[ix] * tp[ix, k])))
            if arm != "scalar":
                new_type.append(float(roc_auc_score(truth, baseline_ex[ix] * tp[ix, k])))
                new_existence.append(float(roc_auc_score(truth, ex[ix] * baseline_tp[ix, k])))
        np.testing.assert_allclose(np.mean(own), rows[arm]["scores"]["mean"]["joint_exact_auc"], atol=1e-12, rtol=0)
        rows[arm]["draw_auc"] = own
        if arm != "scalar":
            rows[arm]["crossed_auc"] = dict(scalar_existence_arm_type=new_type, arm_existence_scalar_type=new_existence)


def match_scalar_epochs(data, fold, args, control, pairs, selected_arrays, rows, positives, draws):
    """Compare each release loss against scalar R4 at the epoch selected for that loss."""
    scalar_epoch = rows["scalar"]["selection"]["best_epoch"]
    epochs = {arm: row["selection"]["best_epoch"] for arm, row in rows.items() if arm != "scalar"}
    priority = [SOURCE_TYPES.index(k) for k in reversed(control["order_first_to_last"])]
    comparisons, extra = {}, {}
    for epoch in sorted(set(epochs.values()) - {scalar_epoch}):
        limit = copy(args)
        limit.epochs = epoch
        ex, tp, obs = fit(data, fold, limit, priority, recount=True)
        assert obs["first_prediction_sha256"] == control["first_prediction_sha256"]
        assert obs["retained_by_type"] == control["retained_by_type"]
        m, d, k = np.vstack((fold["val"], fold["val_neg"])).T
        truth = np.arange(len(m)) < len(fold["val"])
        observed_val = r4.binary(truth, ex[m, d] * tp[m, d, k])["aupr"]
        expected_val = rows["scalar"]["selection"]["validation_aupr"]
        # On a rerun from saved JSON the epoch keys are strings.
        np.testing.assert_allclose(observed_val, expected_val.get(epoch, expected_val.get(str(epoch))), atol=1e-12, rtol=0)
        arrays = {arm: selected_arrays[arm] for arm in epochs if epochs[arm] == epoch}
        matched = {arm: {"scores": rows[arm]["scores"]} for arm in arrays}
        matched["scalar"] = {"scores": compare_scores(ex, tp, fold["test"], archived=False)}
        arrays["scalar"] = ex[tuple(pairs.T)], tp[tuple(pairs.T)]
        paired_readout(arrays, pairs, data["Y"].shape, positives, draws, matched)
        comparisons[str(epoch)] = matched
        extra[f"scalar_epoch{epoch}_existence"], extra[f"scalar_epoch{epoch}_type"] = arrays["scalar"]
    return comparisons, extra


def run(validation_selected=False):
    control = read_json(OUT / "historical-scalar-fold0.json")
    split = OUT / "r4-fold0-seed1234.npz"
    meta = read_json(split.with_suffix(".json"))
    assert digest(split) == control["split_sha256"] and digest(DATA) == meta["input_sha256"]
    assert digest(Path(r4.__file__)) == meta["code_sha256"] and digest(HISTORY) == meta["historical_sha256"]
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    if validation_selected:
        assert (args.epochs, args.eval_every, args.patience, args.early_stop) == (650, 10, 10, 1)
    else:
        args.epochs = control["epoch"]
    assert control["epoch"] == 30 and args.seed == control["seed"]
    torch.set_num_threads(args.threads)
    with np.load(DATA) as z:
        data = {k: z[k] for k in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
    fold = r4.make_splits(data["Y"], args, np.random.default_rng(args.seed))[0]
    with np.load(split) as z:
        for name, ids in fold.items():
            np.testing.assert_array_equal(ids, z[name])
    y_fit = np.zeros_like(data["Y"], dtype=bool)
    y_fit[tuple(fold["train"].T)] = True
    take = [SOURCE_TYPES.index(name) for name in RELEASE_TYPES]
    priority = [RELEASE_TYPES.index(name) for name in control["order_first_to_last"]]
    targets = torch.tensor(collapse(y_fit[:, :, take], priority), dtype=torch.long)
    pos = torch.nonzero(targets)
    chosen = targets[tuple(pos.T)] - 1
    # Compute in R4 channel order and original float dtype, including its normalization.
    counts = np.array(control["retained_by_type"], dtype=data["Y"].dtype)
    np.testing.assert_array_equal(torch.bincount(chosen), counts[take])
    weights = (1 - args.beta) / (1 - args.beta ** np.maximum(counts, 1))
    weights = torch.tensor((weights * len(weights) / weights.sum())[take], dtype=torch.float32)
    _, negative_ids = sample_pairs(fold, targets.shape, args)
    trainer = "main_experiments_hetero1.py"
    port_file = PORT / trainer
    port_sha = sha256(port_file.read_bytes()).hexdigest()
    assert port_sha == read_json(HERE / "data/manifest.json")["code_sha256"][trainer]
    native = git("show", f"{REVISION}:{trainer}").decode("utf-8")
    port = port_file.read_text(encoding="utf-8")
    # Verify that only handling label 5 differs in the type-loss method.
    def type_method(code):
        return code.split("    def _compute_type_loss(", 1)[1].split("    def ", 1)[0].splitlines()
    method = type_method(port)
    method.remove("        type_indices[pos_targets == 5] = 4")
    assert method == type_method(native)
    with redirect_stdout(StringIO()):
        criterion = definition(port, "SimplifiedMultiTypeAssociationLoss")(SimpleNamespace(alpha=args.neg_w))
    criterion.class_weights.copy_(weights)
    assert criterion.label_smoothing == .1 and criterion.type_weight == .7 and criterion.exist_weight == args.exist_w
    model_type_loss = criterion._compute_type_loss
    checks = {}
    calls = 0

    def checked_type(ids, predictions, gold):
        nonlocal calls
        calls += 1
        assert torch.equal(ids, pos) and torch.equal(gold.long(), targets)
        ordered = predictions[:, :, take]
        value = model_type_loss(ids, ordered, gold)
        if calls == 1:
            checks.update(first_step(ordered[tuple(pos.T)], chosen, weights, criterion.label_smoothing))
            np.testing.assert_allclose(value.item(), checks["release_type_loss"], rtol=2e-6)
        return value

    def check_joint(module, inputs, value):
        ids, neg, pred, gold = inputs
        assert torch.equal(neg, torch.from_numpy(negative_ids))
        if calls == 1:
            p, n = pred[tuple(ids.T)][:, 0], pred[tuple(neg.T)][:, 0]
            positive = -((1 - p) ** 2 * (p + 1e-7).log()).sum()
            negative = -(n ** 2 * (1 - n + 1e-7).log()).sum()
            exist = (positive + args.neg_w * negative) / (len(p) + len(n))
            expected = module.exist_weight * exist + module.type_weight * checks["release_type_loss"]
            torch.testing.assert_close(value, expected)
            checks["existence_loss"] = exist.item()
            checks["release_association_loss"] = value.item()

    stored = OUT / "historical-scalar-fold0-scores.npz"
    assert digest(stored) == control["scores_sha256"]
    with np.load(stored) as z:
        pairs = z["pairs"]
        arrays = {"scalar": (z["existence"], z["type"])}
    native_path = OUT / "tdrc-triplet-v32-scores.npz"
    assert digest(native_path) == control["native_sha256"]
    rows = {}
    if validation_selected:
        reference_path = OUT / "historical-release-loss-fold0-scores.npz"
        fixed = read_json(OUT / "historical-release-loss-fold0.json")
        assert digest(reference_path) == fixed["scores_sha256"]
        assert fixed["first_prediction_sha256"] == control["first_prediction_sha256"]
        references = dict(arrays)
        with np.load(reference_path) as z:
            np.testing.assert_array_equal(pairs, z["pairs"])
            for arm in ("release_type", "release_association"):
                references[arm] = z[arm + "_existence"], z[arm + "_type"]
        first_hash = control["first_prediction_sha256"]
        observed = {}
        indices = [SOURCE_TYPES.index(kind) for kind in reversed(control["order_first_to_last"])]
        train = scalar_training(r4.run_fold, indices, None, True, observed)
        ex, tp, selection = select_checkpoint(train, data, fold, args, pairs, references["scalar"], first_hash, "scalar")
        assert observed["retained_by_type"] == control["retained_by_type"]
        arrays["scalar"] = ex[tuple(pairs.T)], tp[tuple(pairs.T)]
        rows["scalar"] = dict(selection=selection, scores=compare_scores(ex, tp, fold["test"], archived=False))
    hook = criterion.register_forward_hook(check_joint)
    with patch.object(criterion, "_compute_type_loss", checked_type):
        for arm in ("release_type", "release_association"):
            checks, calls = {}, 0
            train = training_function(arm, criterion, targets)
            if validation_selected:
                ex, tp, selection = select_checkpoint(train, data, fold, args, pairs, references[arm], first_hash, arm)
                assert calls == selection["epochs_run"]
            else:
                ex, tp, observed = fit(data, fold, args, None, run=train)
                assert calls == args.epochs and observed["first_prediction_sha256"] == control["first_prediction_sha256"]
            arrays[arm] = (ex[tuple(pairs.T)], tp[tuple(pairs.T)])
            rows[arm] = dict(first_step=checks, scores=compare_scores(ex, tp, fold["test"], archived=False))
            if validation_selected:
                rows[arm]["selection"] = selection
    hook.remove()
    if not validation_selected:
        rows["scalar"] = {"scores": control["scores"]}
    with np.load(native_path) as z:
        positives, draws = z["b7_0_pos"], z["b7_0_native_neg"]
    np.testing.assert_array_equal(positives, np.ravel_multi_index(fold["test"].T, y_fit.shape))
    paired_readout(arrays, pairs, y_fit.shape, positives, draws, rows)
    result_arrays = dict(pairs=pairs)
    for arm, (ex, tp) in arrays.items():
        if validation_selected or arm != "scalar":
            result_arrays[arm + "_existence"], result_arrays[arm + "_type"] = ex, tp
    if validation_selected:
        matched, extra = match_scalar_epochs(data, fold, args, control, pairs, arrays, rows, positives, draws)
        result_arrays.update(extra)
    stem = "historical-release-loss-fold0-selected" if validation_selected else "historical-release-loss-fold0"
    path = OUT / (stem + "-scores.npz")
    np.savez_compressed(path, **result_arrays)
    rule = dict(max_epochs=args.epochs, validation_every=args.eval_every, patience=args.patience,
                fixed_epoch_scores_sha256=digest(reference_path)) if validation_selected else dict(epoch=args.epochs)
    report = dict(fold=0, **rule, seed=args.seed, release=REVISION, port_sha256=port_sha,
                control_score_sha256=digest(stored), split_sha256=digest(split), native_sha256=digest(native_path),
                first_prediction_sha256=control["first_prediction_sha256"], class_order=RELEASE_TYPES,
                weights=weights.tolist(), fit_counts=counts[take].astype(int).tolist(), scores_sha256=digest(path), arms=rows)
    if validation_selected:
        report["matched_epoch"] = matched
        report["validation_test_overlap"] = check_validation_overlap(OUT, report, y_fit.shape)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validation-selected", action="store_true")
    selected = parser.parse_args().validation_selected
    filename = "historical-release-loss-fold0-selected.json" if selected else "historical-release-loss-fold0.json"
    write_json(OUT / filename, run(selected))
