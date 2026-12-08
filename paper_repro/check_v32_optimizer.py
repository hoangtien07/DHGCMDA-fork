"""Paired Adam/AdamW check on the original eight-head, five-type K* port."""
import argparse
from copy import copy, deepcopy
import json
import os
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from unittest.mock import patch

from replay_v32_locked_fold import HERE, run
from check_v20_view_routing import digest, write_json
from score_type_graph import metrics
import numpy as np
import torch
from torch.nn.utils import parameters_to_vector

OUT = HERE / "evidence/v32-optimizer"
CONTROL = HERE / "evidence/type-graph"


def paired_scores(y, adam, adamw):
    for scores in (adam, adamw):
        assert scores.shape == (len(y), 6) and np.isfinite(scores).all()
    a, w = [s[:, 1:].argmax(1) + 1 for s in (adam, adamw)]
    return dict(adam=metrics(y, adam), adamw=metrics(y, adamw),
                changed=int((a != w).sum()), gained=int(((a == y) & (w != y)).sum()),
                lost=int(((a != y) & (w == y)).sum()),
                max_type_score_delta=float(np.abs(adam[:, 1:] - adamw[:, 1:]).max()))


def check(number, steps, scratch, verify_control=False):
    os.environ["DHGCMDA_RUN_ROOT"] = str(scratch)
    from run_v20 import train_full_fold

    ref = json.loads((CONTROL / f"fold{number}-A.json").read_bytes())
    trace = {}

    def train(trainer, model, fold, control, args):
        import main_experiments_hetero1 as author
        assert isinstance(control, torch.optim.AdamW) and not control.state
        group, = control.param_groups
        shared = {k: group[k] for k in ("lr", "weight_decay", "betas", "eps", "amsgrad",
                                         "foreach", "maximize", "fused", "capturable", "differentiable")}
        assert (shared["lr"], shared["weight_decay"]) == (1e-4, 1e-5)
        assert getattr(control, "scheduler", None) is None and args.n_head == 8
        adam = torch.optim.Adam(model.parameters(), **shared)
        assert {k: digest(v.detach()) for k,v in model.state_dict().items()} == ref["initial_state"]
        assert digest(torch.get_rng_state()) == ref["torch_rng"]
        assert [[digest(v) for v in x] if isinstance(x, (tuple, list)) else digest(x)
                for x in fold] == ref["fold_inputs"]
        prefix = copy(args)
        prefix.epoch = steps
        if verify_control:
            saved = json.loads((OUT / f"fold{number}-step1.json").read_bytes())
            outputs, count = train_full_fold(trainer, model, fold, control, prefix)
            assert digest(parameters_to_vector(model.parameters()).detach()) == saved["step"]["adamw_sha256"]
            assert digest(outputs[2]) == saved["scores"]["adamw_score_sha256"]
            return outputs, count
        if steps == 650:
            expected = json.loads((OUT / f"fold{number}-step1.json").read_bytes())["step"]
            def verify(*_):
                if not trace.get("first_update_verified"):
                    assert digest(parameters_to_vector(model.parameters()).detach()) == expected["adam_sha256"]
                    trace["first_update_verified"] = True
            adam.register_step_post_hook(verify)
            return train_full_fold(trainer, model, fold, adam, prefix)

        native = author.test_optimized
        with torch.random.fork_rng(devices=[]):
            shadow = deepcopy(model)
        trace["shared_optimizer_settings"] = shared

        def step_control(*_):
            # Both optimizers receive the very same clipped gradient from one backward pass.
            shadow.load_state_dict(model.state_dict())
            base = parameters_to_vector(model.parameters()).detach()
            for p, q in zip(model.parameters(), shadow.parameters(), strict=True):
                assert p.grad is not None
                q.grad = p.grad.detach().clone()
            grad = parameters_to_vector([p.grad for p in model.parameters()])
            assert torch.isfinite(grad).all() and grad.norm().item() <= 1.00001
            w = torch.optim.AdamW(shadow.parameters(), **shared)
            w.step()
            after_w = parameters_to_vector(shadow.parameters()).detach()
            trace["step"] = dict(gradient_sha256=digest(grad), gradient_norm=grad.double().norm().item(),
                                 before_sha256=digest(base), adamw_sha256=digest(after_w))

            def measure(*_):
                after_a = parameters_to_vector(model.parameters()).detach()
                difference = after_a.double() - after_w.double()
                trace["step"].update(adam_sha256=digest(after_a), elements=base.numel(),
                    unequal=int(difference.count_nonzero()), max_abs=difference.abs().max().item(),
                    relative_update_l2=(difference.norm() / (after_w.double() - base.double()).norm()).item())
                # Compare actual updated weights against the bias-corrected step-one formula.
                for coupled, actual in ((True, after_a), (False, after_w)):
                    g = grad.double()
                    weight = base.double()
                    if coupled:
                        g += shared["weight_decay"] * weight
                    else:
                        weight *= 1 - shared["lr"] * shared["weight_decay"]
                    analytical = weight - shared["lr"] * g / (g.abs() + shared["eps"])
                    torch.testing.assert_close(actual.double(), analytical, rtol=2e-7, atol=3e-9)
            adam.register_step_post_hook(measure)

        adam.register_step_pre_hook(step_control)
        def score(net, data, *inputs):
            a = native(net, data, *inputs)
            w = native(shadow, data, *inputs)
            assert torch.equal(a[0], w[0]) and torch.equal(a[1], w[1])
            trace["scores"] = paired_scores(a[0].numpy(), a[2].numpy(), w[2].numpy())
            trace["scores"]["adamw_score_sha256"] = digest(w[2])
            return a
        with patch.object(author, "test_optimized", score):
            return train_full_fold(trainer, model, fold, adam, prefix)

    boundary = None if number == 1 else HERE / "evidence/v32-misim-fold2/control-before-eval-1.npz"
    artifact = scratch / "predictions.npz"
    result = run("K_star", scratch, number=number, boundary=boundary, train_fold=train, fold_output=artifact)
    assert result["optimizer_steps"] == steps and result["input_manifest"] == ref["input_manifest"]
    assert all(result["arrays"][k]["byte_equal"] for k in ("truth_pos", "truth_neg", "test_pos", "test_neg"))
    if verify_control:
        print(f"Native AdamW weights and positive scores matched on fold {number}.")
        return
    if steps == 650:
        with np.load(artifact) as alt, np.load(HERE / f"evidence/cpu-plan/v32-K_star-1234-cpu/fold_{number}.npz") as base:
            trace["scores"] = paired_scores(alt["truth_pos"], alt["score_pos"], base["score_pos"])
            assert digest(base["score_pos"]) == ref["arrays"]["score_pos"]["sha256"]
        copyfile(artifact, OUT / f"fold{number}-adam.npz")
    write_json(OUT / f"fold{number}-step{steps}.json", dict(fold=number, seed=1234, steps=steps,
               reference_revision=result["archive_revision"], arrays=result["arrays"], **trace))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fold", type=int, choices=(1, 2))
    parser.add_argument("steps", type=int, choices=(1, 650))
    parser.add_argument("--verify-control", action="store_true")
    opts = parser.parse_args()
    if opts.verify_control and opts.steps != 1:
        parser.error("--verify-control requires one step")
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="dhg-adam-") as scratch:
        check(opts.fold, opts.steps, Path(scratch), opts.verify_control)
