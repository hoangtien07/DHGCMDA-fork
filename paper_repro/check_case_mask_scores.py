"""Frozen-weight v2 sensitivity to the binary GIP in the case-study input."""
import hashlib
import io
import json
import os
import sys
from contextlib import chdir, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
import torch
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits
from torch.optim.optimizer import register_optimizer_step_post_hook

from audit_release import DATASET, HERE, REVISION, git
from check_release_anchors import release_file
from prepare_v32 import gip


def digest(value):
    return hashlib.sha256(value.tobytes()).hexdigest()


def compare(reference, scores, binary):
    result = {}
    for disease in (50, 236, 59):
        base = reference[:, disease - 1, 1:]
        probe = scores[:, disease - 1, 1:]
        ranks = []
        for values in (base, probe):
            confidence = values.max(1)
            order = np.lexsort((np.arange(len(confidence)), -confidence))
            ranks.append(order[:15])
        common = np.intersect1d(*ranks)
        result[disease] = dict(
            same_mirna=int(common.size),
            same_mirna_and_type=int((base[common].argmax(1) == probe[common].argmax(1)).sum()),
            max_abs_type_delta=float(np.abs(base - probe).max()),
            top15=[[int(i + 1), int(probe[i].argmax() + 1)] for i in ranks[1]],
        )
        if disease in (50, 236):
            result[disease]["binary_existence_auc"] = float(
                roc_auc_score(binary[:, disease - 1], scores[:, disease - 1, 0])
            )
    return result


def run(case, author, cfg, kernel, rebuilt, binary):
    captured = []
    steps = 0

    def count_step(optimizer, args, kwargs):
        nonlocal steps
        assert isinstance(optimizer, torch.optim.AdamW)
        steps += 1

    def capture(module, args, output):
        if isinstance(module, author.HeterogenousGraphCLAMIR) and not module.training:
            captured.append((module, args))

    with register_optimizer_step_post_hook(count_step), torch.nn.modules.module.register_module_forward_hook(capture):
        baseline = case.train_full_data(cfg)
    assert steps == cfg.epoch
    (model, inputs), = captured
    assert type(model.hgt_layers[0].hgt).__module__.startswith("torch_geometric.")
    original_x, _, original_g, *_ = inputs
    typed = original_x[:, :383]
    assert typed.count_nonzero() == 1314 and not typed[:, [49, 235]].any()
    assert torch.equal(original_x[:, 383:], kernel)
    new_x = torch.cat((typed, rebuilt), 1)
    new_g = author.constructHW_knn(new_x.numpy(), [13], False)
    assert not torch.equal(original_g, new_g)
    state = {name: tensor.clone() for name, tensor in model.state_dict().items()}
    result = {}
    for label, x, graph in [
        ("original", original_x, original_g), ("features", new_x, original_g),
        ("knn", original_x, new_g), ("both", new_x, new_g),
        ("original_replay", original_x, original_g),
    ]:
        with torch.no_grad():
            scores = model(x, inputs[1], graph, *inputs[3:])[0].numpy()
        assert scores.shape == (495, 383, 5) and np.isfinite(scores).all()
        np.testing.assert_allclose(scores[..., 1:].sum(2), 1, atol=1e-6)
        if label.startswith("original"):
            np.testing.assert_array_equal(scores, baseline)
        if label != "original_replay":
            result[label] = dict(sha256=digest(scores), diseases=compare(baseline, scores, binary))
    assert all(torch.equal(state[name], tensor) for name, tensor in model.state_dict().items())
    return result


def main():
    torch.set_num_threads(1)
    cfg = json.loads((HERE / "evidence/cpu-plan/c1-cpu/config.json").read_text())["args"]
    raw = np.loadtxt(io.BytesIO(release_file("all_mirna_disease_pairs.csv")), delimiter=",", dtype=int)
    binary = np.zeros((495, 383), dtype=int)
    binary[raw[:, 0] - 1, raw[:, 1] - 1] = raw[:, 2]
    kernel = torch.tensor(gip(binary), dtype=torch.float32)
    retained = binary.copy()
    retained[:, [49, 235]] = 0
    rebuilt = torch.tensor(gip(retained), dtype=torch.float32)
    harness = "e7be314"
    with TemporaryDirectory() as directory, chdir(directory):
        for name in git("ls-tree", "--name-only", REVISION).decode().splitlines():
            if name.endswith(".py"):
                Path(name).write_bytes(git("show", f"{REVISION}:{name}"))
        Path("case_probe_harness.py").write_bytes(git("show", f"{harness}:case_study.py"))
        data = Path(DATASET)
        data.mkdir()
        for name in ("M_GSM.txt", "M_FSM.txt", "D_SSM1.txt", "D_SSM2.txt"):
            (data / name).write_bytes(release_file(name))
        stem = "multi_all_mirna_disease_pairs_without_negative"
        (data / (stem + ".csv")).write_bytes(release_file(stem + "_forcasestudy.csv"))
        sys.path.insert(0, directory)
        import case_probe_harness as case
        import main_experiments_hetero1 as author

        assert author.device.type == "cpu"
        runs = {}
        for seed in (1234, 42, 2025):
            # Each fit gets a fresh loader cache, including its random CV indices.
            Path(str(seed)).mkdir()
            with chdir(str(seed)):
                args = SimpleNamespace(**{**cfg, "seed": seed, "epoch": 5, "data_path": directory})
                runs[seed] = run(case, author, args, kernel, rebuilt, binary)
        return dict(release=REVISION, case_harness=harness, steps=5, runs=runs)


if __name__ == "__main__":
    with open(os.devnull, "w", encoding="utf-8") as sink, redirect_stdout(sink), threadpool_limits(1):
        report = main()
    print(json.dumps(report, indent=2))
