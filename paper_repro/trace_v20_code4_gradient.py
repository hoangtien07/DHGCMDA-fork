"""Trace scaled logits and actual type-loss gradients during the native fold-zero prefix."""

import random
import sys
from copy import deepcopy
from unittest.mock import patch

import numpy as np
import torch
from check_v20_release_triplet import OUT, archive_path, array_hash, run
from research_score import binary, digest, read_json, write_json
from torch.nn import functional as F

STEPS = (*range(11), 20, 30, 50, 100)


class PrefixComplete(Exception):
    """All requested pre-forward states have been observed."""


def groups(logits, codes):
    rows = []
    for code in range(1, 5):
        z = logits[codes == code]
        gap = z[:, 3] - z[:, 1]
        assert len(z) > 0
        rows.append(
            {
                "n": len(z),
                "mean_z4_minus_z2": float(gap.mean()),
                "median_z4_minus_z2": float(np.median(gap)),
                "code4_above_code2": int((gap > 0).sum()),
                "top1": np.bincount(z.argmax(1), minlength=4).tolist(),
            }
        )
    return rows


def gradient_summary(gradient, labels):
    # The negative derivative for a shared additive direction (+1 on 4, -1 on 2).
    descent = gradient[:, 1] - gradient[:, 3]
    return {
        "descent_by_label": [float(descent[labels == k].double().sum()) for k in range(4)],
        "mean_descent_per_pair_by_label": [float(descent[labels == k].double().mean()) for k in range(4)],
        "total_descent": float(descent.double().sum()),
    }


def compact_gradient(z, labels, weights, smoothing, scale):
    compact = z.detach().clone().requires_grad_()
    loss = F.cross_entropy(compact.softmax(1), labels, weight=weights, label_smoothing=smoothing)
    (grad,) = torch.autograd.grad(scale * loss, compact)
    # CE receives probabilities as its input; propagate through both softmax operations.
    p = z.detach().double().softmax(1)
    w = weights.double()
    weighted_targets = w * ((1 - smoothing) * F.one_hot(labels, 4).double() + smoothing / 4)
    gp = scale * (p.softmax(1) * weighted_targets.sum(1, keepdim=True) - weighted_targets) / w[labels].sum()
    analytical = p * (gp - (p * gp).sum(1, keepdim=True))
    torch.testing.assert_close(grad.double(), analytical, rtol=1e-5, atol=2e-9)
    return loss.detach(), grad


def trace(arm, author, model, batch, optimizer, cfg, fold, info):
    path = archive_path(arm, 0)
    reference = read_json(path.with_suffix(".json"))
    assert digest(path) == reference["scores_sha256"] and reference["fit"] == info
    assert reference["selected_epoch"] == max(STEPS) and reference["seed"] == cfg.seed == 1234
    pos, neg = batch[2]
    target = batch[4]
    fit_codes = target[tuple(pos.T)].long()
    labels = fit_codes - 1
    assert torch.bincount(labels).tolist() == info["scalar_fit_counts"]
    assert array_hash(neg) == reference["negative_ids"]
    val = fold["val"]
    val_ids = np.vstack([val[:, :2], fold["val_neg"][:, :2]])
    val_k = np.r_[val[:, 2], fold["val_neg"][:, 2]]
    val_y = np.repeat([True, False], len(val))
    assert (target[tuple(val[:, :2].T)].numpy() != val[:, 2] + 1).all()
    steps = 0
    observations = {}
    active_z = None
    weights = torch.tensor(info["release_weights"])
    softmax = F.softmax
    head_class = type(model.association_predictor)
    head_forward = head_class.forward
    type_loss = author.SimplifiedMultiTypeAssociationLoss._compute_type_loss

    def head(self, *args):
        nonlocal active_z
        if steps not in STEPS:
            return head_forward(self, *args)

        def capture(z, *a, **kw):
            nonlocal active_z
            assert z.shape == (*target.shape, 4) and kw["dim"] == 2
            active_z = z
            return softmax(z, *a, **kw)

        with patch.object(F, "softmax", capture):
            return head_forward(self, *args)

    def observe(live, xs):
        nonlocal active_z
        if live is not model or steps not in STEPS:
            return
        py_state, np_state = random.getstate(), np.random.get_state()
        try:
            with torch.random.fork_rng(devices=[]), torch.no_grad():
                snap = deepcopy(live).eval()
                scores = snap(*xs[:-1], xs[-1].clone().detach())[0]
                z = active_z
                assert z is not None
                torch.testing.assert_close(z.softmax(2), scores[:, :, 1:], rtol=0, atol=0)
                fit_z = z[tuple(pos.T)].numpy()
                val_z = z[tuple(val[:, :2].T)].numpy()
                heads = scores[tuple(val_ids.T)].numpy()
                val_aupr = binary(val_y, heads[:, 0] * heads[np.arange(len(heads)), 1 + val_k])["aupr"]
                if steps and steps % 10 == 0:
                    assert abs(val_aupr - reference["validation_aupr"][str(steps)]) < 1e-12
                if steps == reference["selected_epoch"]:
                    with np.load(path) as saved:
                        lookup = np.full(target.shape, -1)
                        lookup[tuple(saved["pairs"].T)] = np.arange(len(saved["pairs"]))
                        indices = lookup[tuple(val_ids.T)]
                        assert np.all(indices >= 0)
                        np.testing.assert_array_equal(heads, saved["selected"][indices])
                observations[steps] = {
                    "eval_fit": groups(fit_z, fit_codes.numpy()),
                    "eval_validation": groups(val_z, val[:, 2] + 1),
                    "temperature": float(snap.association_predictor.temperature),
                    "validation_aupr": val_aupr,
                }
                active_z = None
        finally:
            random.setstate(py_state)
            np.random.set_state(np_state)
        if steps == max(STEPS):
            raise PrefixComplete

    def observe_loss(self, ids, probs, actual_target):
        loss = type_loss(self, ids, probs, actual_target)
        if steps not in STEPS:
            return loss
        assert torch.equal(ids, pos) and torch.equal(target, actual_target)
        assert (
            torch.equal(self.class_weights, weights)
            and self.label_smoothing == 0.1
            and self.type_weight == 0.7
        )
        z = active_z
        ix = tuple(ids.T)
        compact = z[ix].detach()
        torch.testing.assert_close(compact.softmax(1), probs[ix], atol=2e-7, rtol=0)
        duplicate, weighted = compact_gradient(
            compact, labels, weights, self.label_smoothing, self.type_weight
        )
        torch.testing.assert_close(duplicate, loss.detach(), atol=2e-6, rtol=0)
        _, uniform = compact_gradient(
            compact, labels, torch.ones_like(weights), self.label_smoothing, self.type_weight
        )
        entry = observations[steps]
        entry["train_fit"] = groups(compact.numpy(), fit_codes.numpy())
        entry["native_type_loss"] = float(loss.detach())
        entry["unit_weights_same_forward"] = gradient_summary(uniform, labels)
        for name, w in (
            ("release_weights_no_smoothing", weights),
            ("unit_weights_no_smoothing", torch.ones_like(weights)),
        ):
            _, no_smoothing = compact_gradient(compact, labels, w, 0, self.type_weight)
            entry[name] = gradient_summary(no_smoothing, labels)

        def backward(g):
            actual = g[ix]
            torch.testing.assert_close(actual, weighted, atol=2e-9, rtol=1e-5)
            assert torch.count_nonzero(g) == torch.count_nonzero(actual)
            entry["native_backward"] = gradient_summary(actual, labels)

        z.register_hook(backward)
        return loss

    def advance(*_):
        nonlocal steps, active_z
        steps += 1
        active_z = None

    with (
        patch.object(head_class, "forward", head),
        patch.object(author.SimplifiedMultiTypeAssociationLoss, "_compute_type_loss", observe_loss),
        model.register_forward_pre_hook(observe),
        optimizer.register_step_post_hook(advance),
    ):
        try:
            author.train_epoch_optimized(model, batch, optimizer, cfg)
        except PrefixComplete:
            pass
    assert list(observations) == list(STEPS)
    assert all("native_backward" in observations[s] for s in STEPS[:-1])
    return {
        "arm": arm,
        "fold": 0,
        "seed": cfg.seed,
        "release": reference["release"],
        "split_sha256": reference["split_sha256"],
        "reference_scores_sha256": digest(path),
        "codes_in_array_order": [1, 2, 3, 4],
        "validation_counts": np.bincount(val[:, 2]).tolist(),
        "fit": info,
        "loss_type_scale": 0.7,
        "label_smoothing": 0.1,
        "gradient_direction": "negative directional derivative for adding t to scaled logit 4 and subtracting t from scaled logit 2 on every fit pair",
        "steps_before_forward": observations,
    }


def main(arm):
    def callback(*args):
        return trace(arm, *args)

    result = run(arm, trace_training=callback)
    write_json(OUT / f"{arm}-code4-gradient.json", result)


if __name__ == "__main__":
    (arm,) = sys.argv[1:]
    sys.argv = sys.argv[:1]
    main(arm)
