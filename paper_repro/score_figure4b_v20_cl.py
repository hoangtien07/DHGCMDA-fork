"""Compare the paired full and no-CL R4 replays with Figure 4b on HMDD v2.0."""
import argparse
from pathlib import Path

import numpy as np

from r4_score_audit import verify_replay
from research_score import digest, mean, read_json, write_json


HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--train-seed", type=int, default=1234)
train_seed = parser.parse_args().train_seed
training_suffix = "" if train_seed == 1234 else f"-train{train_seed}"
OUT = HERE / "evidence/table4-v20"
HISTORY = HERE.parent / "faithful_repro"
source = HISTORY / "data/v2.0.npz"
record = HISTORY / "results_r4/v2.0_triplet_none_s1234.json"
with np.load(source) as data:
    labels = data["Y"].astype(bool)
reference = read_json(record)
assert reference["args"]["ablation"] == "none"
coverage = np.zeros(labels.shape, dtype=int)
figure = {
    "full": dict(auc=.9669, aupr=.9738, f1_val_threshold=.9278),
    "no_cl": dict(auc=.9542, aupr=.9615, f1_val_threshold=.9123),
}
folds = []
for fold in range(5):
    stem = f"r4-fold{fold}-seed1234"
    metrics, epochs, thresholds = {}, {}, {}
    draw_zero = {}
    counts = {}
    baseline = OUT / (stem + ".npz")
    with np.load(baseline) as full:
        np.add.at(coverage, tuple(full["test"].T), 1)
        for arm, suffix in (("full", ""), ("no_cl", "-no-cl")):
            path = OUT / (stem + training_suffix + suffix + ".npz")
            meta = read_json(path.with_suffix(".json"))
            if training_suffix:
                assert meta["split_seed"] == meta["fit_negative_seed"] == reference["args"]["seed"]
                assert meta["training_seed"] == train_seed + fold
            assert meta.get("ablation", "none") == ("none" if arm == "full" else "no_cl")
            assert meta["historical_fold"] == reference["folds"][fold]
            for key, file in (("input", source), ("historical", record), ("scores", path),
                              ("code", HISTORY / "code/faithful_r4.py")):
                assert meta[key + "_sha256"] == digest(file)
            with np.load(path) as scores:
                for part in ("train", "val", "test", "val_neg", "test_neg", "test_negs"):
                    np.testing.assert_array_equal(scores[part], full[part])
                n = len(full["test"])
                assert scores["test_scores"].shape == (11, 2 * n)
                np.testing.assert_array_equal(scores["test_scores"][:, :n],
                                              np.tile(scores["test_scores"][0, :n], (11, 1)))
                metrics[arm] = verify_replay(fold, scores, meta, labels)
                predicted = scores["test_scores"][1:] >= meta["val_threshold"]
                counts[arm] = dict(tp_per_draw=float(predicted[:, :n].sum(1).mean()),
                                   fp_per_draw=float(predicted[:, n:].sum(1).mean()))
            epochs[arm] = meta["selected_epoch"]
            thresholds[arm] = meta["val_threshold"]
            draw_zero[arm] = meta["test_draws"][0]
    delta = {key: metrics["no_cl"][key] - value for key, value in metrics["full"].items()}
    folds.append(dict(fold=fold, positives=n, selected_epochs=epochs, thresholds=thresholds,
                      full=metrics["full"], no_cl=metrics["no_cl"], delta=delta,
                      validation_threshold_test_counts=counts,
                      draw0_delta={k: draw_zero["no_cl"][k] - v for k, v in draw_zero["full"].items()}))

np.testing.assert_array_equal(coverage, labels)
summary = {key: mean([row[key] for row in folds]) for key in ("full", "no_cl", "delta", "draw0_delta")}
figure_delta = {k: figure["no_cl"][k] - v for k, v in figure["full"].items()}
write_json(OUT / f"fig4b-cl-paired{training_suffix}.json", dict(
    split_seed=1234, training_seed=f"{train_seed} + fold index", positive_triplets=int(coverage.sum()),
    draws_per_fold=10, figure4b=figure, figure_delta=figure_delta, folds=folds, mean=summary,
    f1_rules={"f1_val_threshold": "threshold of maximum validation F1, separately in each arm and fold",
              "f1": "test maximum for each draw; sensitivity analysis"},
    delta_minus_figure={k: summary["delta"][k] - v for k, v in figure_delta.items()}))
