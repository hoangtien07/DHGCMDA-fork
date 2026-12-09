"""Compare the fold-zero round-2 logs with a replay through validation at epoch 50."""
import ast
import json
import os
import re
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_info, threadpool_limits

from check_v20_direct_hgt import DEST, HISTORY, trainer
from check_avf_ties import probe
from trace_v20_avf import EPOCH, load_experiment


class PrefixComplete(Exception):
    pass


def epoch_record(line):
    fields = line.split()
    return {key: float(value) for key, value in zip(fields[:-1:2], fields[1:-1:2], strict=True)}


def audit(mode, pilot, check_saved_curve):
    suffix = "" if mode == "none" else "_ablation_no_hgt"
    lines = (HISTORY / f"logs/data_v2.0_protocol_type_seed_1234{suffix}.log").read_text().splitlines()
    logged_args = ast.literal_eval(lines[0].removeprefix("args "))
    defaults = {"diag_leak": 0, "recon_reduction": "sum"}
    args = SimpleNamespace(**(defaults | logged_args))
    ref = json.loads((HISTORY / f"results/v2.0_type_{mode}_s1234.json").read_bytes())
    assert vars(args) == defaults | ref["args"]
    archive = ref["folds"][0]
    fold_end = next(i for i, line in enumerate(lines) if line.startswith("FOLD 0 "))
    stop, best = map(int, re.fullmatch(
        r"  early stop at ep (\d+), best val top1_f1=[\d.]+ @ep (\d+)", lines[fold_end-1]).groups())
    interval, patience = args.eval_every, args.patience
    assert best == archive["best_epoch"] and stop == best + patience * interval
    logged = json.loads(lines[fold_end].removeprefix("FOLD 0 "))
    assert all(logged[k] == archive[k] for k in ("best_val", "best_epoch", "top1_f1", "n"))
    historical = {int(row["ep"]): row for line in lines[:fold_end] if line.startswith("  ep ")
                  for row in [epoch_record(line)]}
    with np.load(HISTORY / "data/v2.0.npz", allow_pickle=True) as z:
        data = dict(z)
    fold = trainer.make_splits(data["Y"], args, np.random.default_rng(args.seed))[0]
    with np.load(DEST / f"fold0-{pilot}.npz") as z:
        for key in ("train", "val", "test"):
            np.testing.assert_array_equal(fold[key], z[key])
        curve = z["validation_f1"]
    pilot_result = json.loads((DEST / f"fold0-{pilot}.json").read_bytes())
    best_i = int(np.argmax(curve))
    assert pilot_result["best_epoch"] == (best_i+1)*interval and pilot_result["best_val"] == curve[best_i]
    running_best = -1
    records = []
    for i, value in enumerate(curve, start=1):
        if value > running_best:
            records.append(i*interval)
            running_best = value
        if i*interval - records[-1] >= interval*patience:
            assert i == len(curve)
            break
    else:
        raise AssertionError("saved local curve ended before patience was exhausted")

    messages, validation = [], []
    scorer = trainer.top1

    def observe(y, p):
        np.testing.assert_array_equal(y, data["Y"][tuple(fold["val"].T)])
        metrics = scorer(y, p)
        validation.append(metrics["top1_f1"])
        if len(validation)*interval == 50:
            raise PrefixComplete
        return metrics

    torch.set_num_threads(args.threads)
    trainer.seed_all(args.seed)
    with patch.object(trainer, "top1", observe):
        try:
            trainer.run_fold(data, fold, args, torch.device("cpu"), messages.append)
        except PrefixComplete:
            pass
    if check_saved_curve:
        np.testing.assert_array_equal(validation, curve[:5])
    local = [epoch_record(line) for line in messages]
    assert [row["ep"] for row in local] == [1, 50]
    return {"historical": {"best_epoch": best, "stop_epoch": stop, "best_val": archive["best_val"],
                           "defaults_absent_from_header": sorted(defaults.keys() - logged_args.keys())},
            "saved_pilot": {"records": records, "stop_epoch": len(curve)*interval,
                            "best_val": running_best, "validation_prefix": curve[:5].tolist()},
            "replay_validation_prefix": validation,
            "training": [{"historical": historical[row["ep"]], "local": row} for row in local]}


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        kernels = {i["architecture"] for i in threadpool_info() if i["internal_api"] == "openblas"}
        kernel = os.environ["OPENBLAS_CORETYPE"]
        assert kernels == {kernel}
        results = {"openblas_coretype": kernel,
                   "fold0": {mode: audit(mode, pilot, kernel == "Prescott") for mode, pilot in
                             (("none", "full"), ("no_hgt", "archived_path"))}}
        data, historical, args, folds = load_experiment()
        args["no_hgt"] = SimpleNamespace(**(vars(args["none"]) | {"ablation": "no_hgt"}))
        hgt_log = HISTORY / "logs/data_v2.0_protocol_type_seed_1234_ablation_no_hgt.log"
        historical["no_hgt"] = np.array(EPOCH.findall(hgt_log.read_text()), dtype=float)
        first_steps = []
        for i, fold in enumerate(folds):
            for mode, cfg in args.items():
                _, hashes, loss = probe(data, fold, cfg, i, "native")
                first_steps.append({"fold": i, "mode": mode, "graph_sha256": hashes,
                                    "historical": historical[mode][i].tolist(), "local": loss.tolist()})
        results["first_step_fields"] = ["loss", "type", "ex", "intra", "inter", "rec"]
        results["first_steps"] = first_steps
    output = DEST / f"checkpoint-path-{kernel.lower()}.json"
    output.write_bytes((json.dumps(results, indent=2)+"\n").encode())
