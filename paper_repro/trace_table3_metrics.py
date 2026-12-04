"""Trace released metric outputs on a distinguishing fixture and one archived fold."""

import argparse
import ast
import contextlib
import hashlib
import io
import sys
import time
from pathlib import Path
from types import ModuleType, SimpleNamespace

import numpy as np
import torch

from audit_release import REVISION, git
from research_score import HISTORY, digest, read_json, read_npz, write_json

FIELDS = ("auc", "aupr", "f1", "accuracy", "recall", "specificity", "precision")
TOP1 = ("top1_precision", "top1_recall", "top1_f1")


def released_functions():
    files = {name: git("show", f"{REVISION}:{name}")
             for name in ("Calculate_Metrics.py", "main_experiments_hetero1.py")}
    metrics = ModuleType("Calculate_Metrics")
    exec(compile(files["Calculate_Metrics.py"], "06f9ba3:Calculate_Metrics.py", "exec"), vars(metrics))
    sys.modules[metrics.__name__] = metrics
    trainer_file = "06f9ba3:main_experiments_hetero1.py"
    nodes = ast.parse(files["main_experiments_hetero1.py"], filename=trainer_file)
    wanted = ("evaluate_optimized_with_comprehensive_metrics", "main_optimized")
    selected = [node for node in nodes.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    assert len(selected) == 2
    runtime = dict(np=np, torch=torch, Metric_fun=metrics.Metric_fun, time=time, device="cpu",
                   optim=torch.optim)
    exec(compile(ast.Module(body=selected, type_ignores=[]), trainer_file, "exec"), runtime)
    return runtime, {name: hashlib.sha256(content).hexdigest() for name, content in files.items()}


def fixture():
    types = torch.as_tensor([1., 1., 1., 2.])
    pos = torch.as_tensor([[.9, .9, .1, 0, 0], [.4, .9, .1, 0, 0], [.3, .9, .1, 0, 0], [.1, .9, .1, 0, 0]])
    neg = torch.zeros_like(pos)
    neg[:, 0] = torch.as_tensor([.8, .6, .2, .05])
    labels = torch.zeros(4)
    first = (types, labels, pos, neg)
    second = (torch.tensor([1., 2., 2.]), labels[:3],
              torch.tensor([[.9, 1., 0, 0, 0], [.8, 0, 1., 0, 0], [.7, 0, 1., 0, 0]]), neg[:3]/10)
    return first, second


def trace(runtime, points):
    evaluator = runtime["evaluate_optimized_with_comprehensive_metrics"]
    calls = []

    def dispatch(frame, event, result):
        if event != "call":
            return None
        names = {"_compute_binary_metrics_fast", "compute_top1_metrics", "compute_cv_type_style_metrics"}
        if frame.f_code.co_filename != "06f9ba3:Calculate_Metrics.py" or frame.f_code.co_name not in names:
            return None
        if frame.f_locals["self"].__class__.__name__ != "OptimizedMetricCalculator":
            return None
        frame.f_trace_lines = False

        def capture(frame, event, result):
            if event != "return":
                return capture
            name = frame.f_code.co_name
            caller = frame.f_back
            via = []
            while caller is not None and caller.f_code is not evaluator.__code__:
                via.append(caller.f_code.co_name)
                caller = caller.f_back
            assert caller is not None
            seed = caller.f_locals["seed"]
            if name == "_compute_binary_metrics_fast":
                values = frame.f_locals
                counts = {key: int(values[key]) for key in ("tp", "fp", "fn", "tn")}
                path = "cv_type" if "compute_cv_type_style_metrics" in via else "binary"
                calls.append(dict(seed=seed, kind=path, threshold=float(values["best_threshold"]), **counts))
            elif name == "compute_top1_metrics":
                if "type_statistics" in result:
                    result = {**result, "type_statistics": {
                        key: {int(label): int(value) for label, value in counts.items()}
                        for key, counts in result["type_statistics"].items()
                    }}
                calls.append(dict(seed=seed, kind="top1_counts", result=result))
            else:
                calls.append(dict(seed=seed, kind="cv_type_head", result=result[:2]))
            return None

        return capture

    sys.settrace(dispatch)
    try:
        binary, cv_type, top1, multiclass = evaluator(*points)
    finally:
        sys.settrace(None)
    np.testing.assert_array_equal(binary.ravel(), cv_type[2:])
    return dict(binary=dict(zip(FIELDS, binary.ravel())), cv_type_head=cv_type[:2].tolist(),
                cv_type_saved=dict(zip(FIELDS, cv_type[2:])), top1=top1, unused_multiclass=multiclass,
                calls=calls)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    runtime, source = released_functions()
    fold1, fold2 = fixture()
    four = trace(runtime, fold1)
    np.testing.assert_allclose([four["top1"][name] for name in TOP1], [.75, .5, .6])
    np.testing.assert_allclose([four["binary"][name] for name in ("precision", "recall", "f1")],
                               [4/7, 1, 8/11], atol=1e-7)
    unary = trace(runtime, (*fold1[:2], fold1[2][:, 0], fold1[3][:, 0]))
    np.testing.assert_allclose(unary["cv_type_head"], [1/8, 1/4])
    assert not any(unary["top1"].values())

    # The real source fold aggregation/printing, with a stub supplying fixed predictions.
    runtime.update(prepare_data=lambda _: [fold1, fold2], Dataset=lambda _, d: d,
                   HeterogenousGraphCLAMIR=lambda *args: torch.nn.Linear(1, 1),
                   train_epoch_optimized=lambda _m, data, _o, _a: data)
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        b, cv, top = runtime["main_optimized"](SimpleNamespace(validation=2, n_head=8, mi_num=1, dis_num=1))
    np.testing.assert_allclose([top[name] for name in TOP1], [.875, .75, .8])
    np.testing.assert_array_equal(b.ravel(), cv[2:])
    log = [line for line in captured.getvalue().splitlines()
           if line and "training time:" not in line and "dimensions:" not in line]

    run = HISTORY / "v32-K_star-1234-cpu"
    path = run / "fold_1.npz"
    data = read_npz(path)
    assert len(data["truth_pos"]) == 1571 and len(data["truth_neg"]) == 18475
    points = tuple(torch.from_numpy(data[name]) for name in ("truth_pos", "truth_neg", "score_pos", "score_neg"))
    assert points[2].shape[1] == 6
    local = trace(runtime, points)
    assert not any(local["top1"].values()) and local["cv_type_head"] == [0., 0.]
    direct_counts = [row for row in local["calls"] if row["kind"] == "binary"]
    assert [row["seed"] for row in direct_counts] == list(range(5))
    assert all(row["tp"] + row["fn"] == row["fp"] + row["tn"] == 1571 for row in direct_counts)
    for call in local["calls"]:
        if call["kind"] == "top1_counts":
            assert call["result"]["total_predictions"] == 0
    recorded = read_json(run / "completion.json")
    assert recorded["binary"] == recorded["cv_type"] and not any(recorded["top1"].values())
    write_json(args.output, dict(source_commit=REVISION, source_sha256=source,
                                 four_types_fixture=four, unary_fixture=unary,
                                 fixture_fold_average=dict(top1=top, log=log),
                                 local_kstar_fold1=dict(sha256=digest(path), **local),
                                 archived_kstar_completion_sha256=digest(run / "completion.json"),
                                 archive_fields={k: recorded[k]
                                                 for k in ("binary", "cv_type", "top1", "top1_five_types")}))


if __name__ == "__main__":
    main()
