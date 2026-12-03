"""Inspect saved sweep logs and run the pinned type criterion on fixed scores."""

import ast
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
import sys
from types import SimpleNamespace

import torch
from torch import nn
from torch.nn import functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from parse_metrics import _read_log, parse_log


sweep = json.loads(Path("results/lambda2_sweep_summary.json").read_text())
logs = {
    "0.1": "lambda2_sweep_l2_0.1",
    "0.3": "k_sweep_K7_seed1",
    "0.5": "lambda2_sweep_l2_0.5",
}
first_epoch = re.compile(
    r"Epoch 1, Total Loss: ([\d.]+), Recover Loss: ([\d.]+), "
    r"miRNA CL: ([\d.]+), Disease CL: ([\d.]+), "
    r"Inter-view \(est\): ([\d.]+), Recon Loss: ([\d.]+)"
)
rows = {}
for coefficient, name in logs.items():
    path = Path("logs") / f"{name}.log"
    log = _read_log(path)
    result = parse_log(path)
    saved = sweep["results"][coefficient]
    assert all(saved[key] == value for key, value in result.items())
    assert f"- Weight: {coefficient}" in log
    for expected in ("Random Seed: 1", "Attention Heads: 4", "Loaded indices from cache (seed=1)",
                     "- Temperature: 0.5", "loss_mode=two_head", "exist_weight=0.300, type_weight=0.700",
                     "['0.780', '1.822', '0.977', '0.421']"):
        assert expected in log, (path, expected)
    total, recover, mi, disease, estimate, recon = map(float, first_epoch.search(log).groups())
    assert abs(estimate - (mi + disease) * 0.3 / 1.3) < 0.00008
    rows[coefficient] = dict(path=path.as_posix(), sha256=sha256(path.read_bytes()).hexdigest(),
                             total=total, recover=recover, mi=mi, disease=disease,
                             estimate=estimate, recon=recon, top1_precision=result["top1_precision"])

low, high = rows["0.1"], rows["0.5"]
assert low["recover"] == high["recover"] and low["recon"] == high["recon"]
slopes = {key: (high[key] - low[key]) / 0.4 for key in ("total", "mi", "disease", "estimate")}
assert abs(slopes["total"] - slopes["mi"] - slopes["disease"]) < 0.001
assert abs(slopes["mi"] - slopes["disease"]) < 0.001

torch.set_num_threads(1)
probabilities = torch.tensor([[[0.55, 0.20, 0.15, 0.10], [0.15, 0.10, 0.20, 0.55]]])
labels = torch.tensor([[2, 4]])
indices = torch.tensor([[0, 0], [0, 1]])
counts = torch.tensor([367, 157, 293, 681], dtype=torch.float64)
fixture = {}
for revision in ("06f9ba3", "7eb302a"):
    source = subprocess.check_output(["git", "show", f"{revision}:main_experiments_hetero1.py"])
    cls = next(node for node in ast.parse(source).body if isinstance(node, ast.ClassDef)
               and node.name == "SimplifiedMultiTypeAssociationLoss")
    namespace = dict(torch=torch, nn=nn, F=F, device=torch.device("cpu"))
    exec(compile(ast.Module(body=[cls], type_ignores=[]), revision, "exec"), namespace)
    criterion = namespace[cls.name]
    weights = {"uniform": torch.ones(4), "inverse": counts.reciprocal(),
               "sqrt_inverse": counts.rsqrt()}
    results = {}
    for strategy, weight in weights.items():
        with redirect_stdout(StringIO()):
            loss = criterion(SimpleNamespace(alpha=0.5, class_weights=(weight / weight.mean()).tolist()))
        loss_value = loss._compute_type_loss(indices, probabilities, labels)
        live_weights = loss.class_weights.detach().clone()
        # Apply the requested weighting directly to the criterion buffer to test sensitivity.
        loss.class_weights.copy_(weight / weight.mean())
        override = loss._compute_type_loss(indices, probabilities, labels)
        results[strategy] = {"args_only_loss": loss_value.item(), "buffer_override_loss": override.item(),
                             "effective_buffer_from_args": live_weights.tolist()}
    assert len({p["args_only_loss"] for p in results.values()}) == 1
    assert len({p["buffer_override_loss"] for p in results.values()}) == 3
    fixture[revision] = {"source_sha256": sha256(source).hexdigest(), "strategies": results}

print(json.dumps({"first_fold_epoch_1": rows, "loss_slope_per_unit_lambda2": slopes,
                  "weights_fixture": fixture}, indent=2))
