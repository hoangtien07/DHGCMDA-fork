"""Summarize the three seed-tagged H-2 runs from their original fold logs."""
import json
from pathlib import Path
import re
from statistics import mean

from parse_metrics import _read_log, parse_log


def read_run(path, seed, mode, weight, *, seeded_cache=True):
    log = _read_log(path)
    if re.findall(r"^Random Seed: (\d+)\s*$", log, re.MULTILINE) != [str(seed)]:
        raise ValueError(f"Seed mismatch in {path}")
    cache = f"Loaded indices from cache (seed={seed})" if seeded_cache else "Loaded indices from cache"
    if cache not in log.splitlines():
        raise ValueError(f"Split provenance mismatch in {path}")
    modes = re.findall(r"\[ABLATION\] Running with mode = (\w+)", log)
    expected = [] if mode == "baseline" else [mode] * 5
    if modes != expected or log.count(f"exist_weight={weight:.3f}, type_weight={1-weight:.3f}") != 5:
        raise ValueError(f"Ablation or loss configuration mismatch in {path}")
    folds = re.findall(r"Fold (\d+) completed - AUC: [\d.]+, Top-1 F1: ([\d.]+)", log)
    if [int(i) for i, _ in folds] != [1, 2, 3, 4, 5] or "FINAL COMPREHENSIVE RESULTS" not in log:
        raise ValueError(f"Incomplete fold results in {path}")
    values = [float(value) for _, value in folds]
    metrics = parse_log(path)
    if abs(mean(values) - metrics["top1_f1"]) > 0.000101:
        raise ValueError(f"Fold mean differs from final F1 in {path}")
    return metrics, values


def main():
    seeds = [0, 42, 1234]
    summary = {"config": "exist_weight=0.1", "seeds": seeds, "data": {}}
    for mode in ("baseline", "no_cl", "no_hgt"):
        scores = {}
        for seed in seeds:
            path = Path(f"logs/ms_{mode}_seed{seed}.log")
            metrics, _ = read_run(path, seed, mode, .1)
            scores[seed] = metrics["top1_f1"]
        summary["data"][mode] = scores
        if mode != "baseline":
            delta = [scores[s] - summary["data"]["baseline"][s] for s in seeds]
            summary[f"delta_{mode}"] = delta
            print(f"{mode}: mean F1 difference {mean(delta):+.5f} across seeds {seeds}")
    output = Path("results/multiseed_ablation_verify.json")
    output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
