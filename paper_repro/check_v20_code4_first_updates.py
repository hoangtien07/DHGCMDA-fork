"""Matched ten-step interventions on the release type loss for a single fold."""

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


def experiment(author, model, batch, optimizer, cfg, fold, info, fold_index):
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
            if fold_index and name == "release" and steps == 10:
                i, j, k = np.vstack((val, fold["val_neg"])).T
                joint = (heads[i, j, 0] * heads[i, j, k + 1]).numpy()
                truth = np.arange(len(i)) < len(val)
                aupr = binary(truth, joint)["aupr"]
                np.testing.assert_allclose(aupr, original["validation_aupr"]["10"], atol=1e-12, rtol=0)
                record["validation_aupr"] = aupr
            history.append(record)
            training_rng.append(array_hash(torch.get_rng_state()))
            if steps == 10:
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
        assert steps == 10 and len(history) == 11
        return {"trajectory": history, "training_rng": training_rng}

    arms = {}
    for name, uniform, smoothing in (
        ("release", False, 0.1),
        ("release_no_smoothing", False, 0.0),
        ("unit_weights", True, 0.1),
        ("unit_weights_no_smoothing", True, 0.0),
    ):
        arms[name] = run_arm(name, uniform, smoothing)
        assert arms[name]["training_rng"] == arms["release"]["training_rng"]
        assert arms[name]["trajectory"][0] == arms["release"]["trajectory"][0]
    return {
        "fold": fold_index,
        "seed": cfg.seed,
        "arm": "bundled",
        "validation_code4": int(code4.sum()),
        "reference_sha256": digest(reference_path),
        "arms": arms,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5), default=0)
    index = parser.parse_args().fold
    sys.argv = sys.argv[:1]  # The pinned release parses argv on import.
    result = run("bundled", fold_index=index, trace_training=partial(experiment, fold_index=index))
    archive = archive_path("bundled", index)
    write_json(archive.with_name(archive.stem + "-code4-first-updates.json"), result)
