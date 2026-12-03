"""Check v2.0 Figure 4a contrasts against two complete five-ablation archives."""
import json
from pathlib import Path
import sys

import numpy as np

from check_harmonic import LABELS, PANEL

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from summarize_multiseed_ablation import read_run

MODES = ("baseline", "no_cl", "no_hgcn", "no_avf", "no_hgt", "no_dv")
KEYS = ("top1_precision", "top1_recall", "top1_f1")


def independent():
    directory = ROOT / "faithful_repro"
    with np.load(directory / "data/v2.0.npz") as archive:
        y = archive["Y"]
        types = archive["type_names"].tolist()
    pairs = np.argwhere(y.any(2))
    assert len(pairs) == 1498 and y.sum() == 1679
    np.random.default_rng(1234).shuffle(pairs)
    parts = np.array_split(pairs, 5)
    output = []
    for mode in ("none", *MODES[1:]):
        path = directory / f"results/v2.0_type_{mode}_s1234.json"
        run = json.loads(path.read_text())
        args = {"recon_reduction": "sum", "diag_leak": 0, **run["args"]}
        assert args.pop("ablation") == mode and args["seed"] == 1234
        if mode == "none":
            reference = args
        assert args == reference
        metrics = []
        class_hits = []
        for i, (ids, row) in enumerate(zip(parts, run["folds"], strict=True)):
            assert row["fold"] == i and row["n"] == len(ids)
            support = y[tuple(ids.T)].sum(0).astype(int)
            recalled = np.asarray(row["per_type_recall"]) * support
            tp = np.rint(recalled).astype(int)
            np.testing.assert_allclose(recalled, tp, atol=1e-10, rtol=0)
            class_hits.append(tp)
            assert sum(row["pred_hist"]) == len(ids) and np.all(tp <= row["pred_hist"])
            p, r = tp.sum() / len(ids), (tp / support).mean()
            metrics.append([p, r, 2*p*r/(p+r)])
            np.testing.assert_allclose(metrics[-1], [row[k] for k in KEYS], atol=1e-12, rtol=0)
        avg = np.mean(metrics, axis=0)
        np.testing.assert_allclose(avg, [run["summary"][k][0] for k in KEYS], atol=1e-12, rtol=0)
        if mode in ("none", "no_avf"):
            predictions = np.sum([r["pred_hist"] for r in run["folds"]], axis=0)
            for name, guessed, correct in zip(types, predictions, np.sum(class_hits, axis=0), strict=True):
                print(mode, name, "predicted/correct", guessed, correct)
        output.append((avg, np.array(metrics)[:, 2]))
    return output


def main():
    logs = ROOT / "logs"
    fork = []
    for mode in MODES:
        stem = "k_sweep_K7_seed1" if mode == "baseline" else f"fig4_verify_{mode}"
        metrics, folds = read_run(logs / f"{stem}.log", 1, mode, .3)
        fork.append((np.array([metrics[k] for k in KEYS]), np.array(folds)))
    paper = np.array(PANEL["v2.0"]) / 10000
    for archive, runs in (("fork", fork), ("independent", independent())):
        full, full_folds = runs[0]
        print(archive, "baseline P/R/F1", *full)
        for i, (averages, folds) in enumerate(runs[1:], 1):
            diff = folds - full_folds
            print(LABELS[i], "paper P/R/F1", np.round(paper[i]-paper[0], 5),
                  "observed P/R/F1", np.round(averages-full, 5),
                  "fold F1 deltas", np.round(diff, 5))
    for mode, stem in (("baseline", "sweep_w0.1"), ("no_cl", "abl_w0.1_no_cl"),
                       ("no_hgt", "abl_w0.1_no_hgt")):
        metrics, _ = read_run(logs / f"{stem}.log", 1234, mode, .1, seeded_cache=False)
        print("Plan C | legacy cache | seed 1234", mode, metrics["top1_f1"])
    for seed in (0, 42, 1234):
        base, full = read_run(logs / f"ms_baseline_seed{seed}.log", seed, "baseline", .1)
        for mode in ("no_cl", "no_hgt"):
            metrics, folds = read_run(logs / f"ms_{mode}_seed{seed}.log", seed, mode, .1)
            print("H-2", seed, mode, "mean F1 delta", round(metrics["top1_f1"]-base["top1_f1"], 5),
                  "fold F1 deltas", np.round(np.array(folds)-full, 5))


if __name__ == "__main__":
    main()
