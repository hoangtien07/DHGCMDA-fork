"""Matched interventions on the release type loss for a single fold."""

import argparse
import random
import sys
from copy import deepcopy
from functools import partial
from unittest.mock import patch

import numpy as np
import torch
from check_v20_release_triplet import OUT, archive_path, array_hash, run
from research_score import binary, digest, read_json, write_json
from trace_v20_code4_gradient import PrefixComplete


def experiment(author, model, batch, optimizer, cfg, fold, info, fold_index, selected_epoch=False):
    archive = archive_path("bundled", fold_index)
    reference_path = archive.with_suffix(".json") if fold_index else OUT / "bundled-code4-gradient.json"
    original = read_json(reference_path)
    assert original["fit"] == info and original["seed"] == cfg.seed
    if fold_index:
        assert digest(archive) == original["scores_sha256"]
        assert array_hash(batch[2][1]) == original["negative_ids"]
    val = fold["val"]
    ids = tuple(val[:, :2].T)
    code4 = val[:, 2] == 3
    endpoint = original["selected_epoch"] if selected_epoch else 10
    val_triples = np.vstack((val, fold["val_neg"]))
    if selected_epoch:
        prefix_path = archive.with_name(archive.stem + "-code4-first-updates.json")
        early = read_json(prefix_path)
        assert early["reference_sha256"] == digest(reference_path) and endpoint >= 10
        with np.load(archive) as saved:
            lookup = {tuple(pair): i for i, pair in enumerate(saved["pairs"])}
            expected = saved["selected"][[lookup[tuple(pair)] for pair in val_triples[:, :2]]]
    py_state, np_state, torch_state = random.getstate(), np.random.get_state(), torch.get_rng_state()
    base_loss = author.SimplifiedMultiTypeAssociationLoss._compute_type_loss

    def run_arm(name, uniform, smoothing):
        clone = deepcopy(model)
        opt = torch.optim.AdamW(clone.parameters(), **optimizer.defaults)
        random.setstate(py_state)
        np.random.set_state(np_state)
        torch.set_rng_state(torch_state)
        author.hypergraph_builder.cache.clear()
        author.hypergraph_builder.access_count.clear()
        steps = 0
        history = []
        training_rng = []

        def loss(self, positives, probs, target):
            assert torch.equal(positives, batch[2][0]) and torch.equal(target, batch[4])
            if uniform:
                self.class_weights.fill_(1.0)
            self.label_smoothing = smoothing
            return base_loss(self, positives, probs, target)

        def probe(live, xs):
            if live is not clone:
                return
            rng_np, rng_py = np.random.get_state(), random.getstate()
            try:
                with torch.random.fork_rng(devices=[]), torch.no_grad():
                    heads = deepcopy(live).eval()(*xs[:-1], xs[-1].clone().detach())[0]
                    scores = heads[ids]
            finally:
                np.random.set_state(rng_np)
                random.setstate(rng_py)
            z = scores[code4, 1:].double().log()
            gap = float((z[:, 3] - z[:, 1]).mean())
            counts = torch.bincount(z.argmax(1), minlength=4).tolist()
            winners = scores[:, 1:].argmax(1).numpy()
            confusion = np.zeros((4, 4), int)
            np.add.at(confusion, (val[:, 2], winners), 1)
            assert confusion[3].tolist() == counts
            if name == "release" and fold_index == 0:
                ref = original["steps_before_forward"][str(steps)]["eval_validation"][3]
                np.testing.assert_allclose(gap, ref["mean_z4_minus_z2"], rtol=0, atol=1e-7)
                assert counts == ref["top1"]
            record = {
                "step": steps,
                "code4_validation_mean_gap": gap,
                "code4_validation_top1": counts,
                "validation_scores_sha256": array_hash(scores),
                "validation_confusion": confusion.tolist(),
            }
            if (fold_index and name == "release" and steps == 10) or (selected_epoch and steps % 10 == 0):
                i, j, k = val_triples.T
                val_heads = heads[i, j].numpy()
                joint = val_heads[:, 0] * val_heads[np.arange(len(i)), k + 1]
                truth = np.arange(len(i)) < len(val)
                aupr = binary(truth, joint)["aupr"]
                if steps and name == "release":
                    np.testing.assert_allclose(aupr, original["validation_aupr"][str(steps)], atol=1e-12, rtol=0)
                record["validation_aupr"] = aupr
                if selected_epoch and steps == endpoint:
                    if name == "release":
                        np.testing.assert_array_equal(val_heads, expected)
                    record["all_validation_heads_sha256"] = array_hash(val_heads)
            history.append(record)
            training_rng.append(array_hash(torch.get_rng_state()))
            if steps == endpoint:
                raise PrefixComplete

        def advance(*_):
            nonlocal steps
            steps += 1

        with (
            patch.object(author.SimplifiedMultiTypeAssociationLoss, "_compute_type_loss", loss),
            clone.register_forward_pre_hook(probe),
            opt.register_step_post_hook(advance),
        ):
            try:
                author.train_epoch_optimized(clone, batch, opt, cfg)
            except PrefixComplete:
                pass
        assert steps == endpoint and len(history) == endpoint + 1
        return {"trajectory": history, "training_rng": training_rng}

    arms = {}
    conditions = (
        ("release", False, 0.1),
        ("release_no_smoothing", False, 0.0),
        ("unit_weights", True, 0.1),
        ("unit_weights_no_smoothing", True, 0.0),
    )
    for name, uniform, smoothing in conditions:
        if selected_epoch and smoothing == 0:
            continue
        arms[name] = run_arm(name, uniform, smoothing)
        assert arms[name]["training_rng"] == arms["release"]["training_rng"]
        assert arms[name]["trajectory"][0] == arms["release"]["trajectory"][0]
        if selected_epoch:
            prior = early["arms"][name]
            assert arms[name]["training_rng"][:11] == prior["training_rng"]
            for current, previous in zip(arms[name]["trajectory"][:11], prior["trajectory"], strict=True):
                assert all(current[key] == value for key, value in previous.items())
    return {
        "fold": fold_index,
        "seed": cfg.seed,
        "arm": "bundled",
        "validation_code4": int(code4.sum()),
        "reference_sha256": digest(reference_path),
        "arms": arms,
        **({"epoch": endpoint, "prefix_sha256": digest(prefix_path),
            "archive_validation_heads_sha256": array_hash(expected)} if selected_epoch else {}),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5), default=0)
    parser.add_argument("--selected-epoch", action="store_true",
                        help="Compare only class weighting through the archived validation-selected epoch (folds 1-4).")
    options = parser.parse_args()
    index = options.fold
    if options.selected_epoch and index == 0:
        parser.error("--selected-epoch requires a CV archive from folds 1-4")
    sys.argv = sys.argv[:1]  # The pinned release parses argv on import.
    callback = partial(experiment, fold_index=index, selected_epoch=options.selected_epoch)
    result = run("bundled", fold_index=index, trace_training=callback)
    archive = archive_path("bundled", index)
    suffix = "-code4-selected-weights.json" if options.selected_epoch else "-code4-first-updates.json"
    write_json(archive.with_name(archive.stem + suffix), result)
