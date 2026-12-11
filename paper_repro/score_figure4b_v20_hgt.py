"""Compare the projected and direct R4 HGT bypasses with Figure 4b, HMDD v2.0."""
from pathlib import Path

import numpy as np

from r4_score_audit import verify_replay
from research_score import digest, mean, read_json, write_json


HERE = Path(__file__).resolve().parent
OUT = HERE / "evidence/table4-v20"
HISTORY = HERE.parent / "faithful_repro"
DATA = HISTORY / "data/v2.0.npz"
figure = dict(full=dict(aupr=.9738, auc=.9669, f1_val_threshold=.9278),
              no_hgt=dict(aupr=.9354, auc=.9287, f1_val_threshold=.8896))
published_delta = {k: v - figure["full"][k] for k, v in figure["no_hgt"].items()}
hashes = dict(input_sha256=digest(DATA), code_sha256=digest(HISTORY / "code/faithful_r4.py"),
              historical_sha256=digest(HISTORY / "results_r4/v2.0_triplet_none_s1234.json"))
with np.load(DATA) as data:
    labels = data["Y"].astype(bool)
coverage = np.zeros(labels.shape, dtype=int)
rows = []
for fold in range(5):
    stem = f"r4-fold{fold}-seed1234"
    row = dict(fold=fold, epochs={}, thresholds={}, archives={}, draw0={})
    draws = {}
    with np.load(OUT / (stem + ".npz")) as split:
        np.add.at(coverage, tuple(split["test"].T), 1)
        for route in ("full", "projected", "direct"):
            suffix = "" if route == "full" else f"-no-hgt-{route}"
            path = OUT / (stem + suffix + ".npz")
            meta = read_json(path.with_suffix(".json"))
            assert all(meta[k] == v for k, v in hashes.items()) and digest(path) == meta["scores_sha256"]
            if route != "full":
                assert meta["ablation"] == "no_hgt" and meta["predictor_input"] == route
                assert meta["train_seed"] == 1234 + fold
                assert meta["bypass_code_sha256"] == digest(HERE / "r4_hgt_bypass.py")
            with np.load(path) as scores:
                for key in ("train", "val", "test", "val_neg", "test_neg", "test_negs"):
                    np.testing.assert_array_equal(scores[key], split[key])
                assert scores["test_scores"].shape == (11, 2 * len(split["test"]))
                row[route] = verify_replay(fold, scores, meta, labels)
            row["epochs"][route] = meta["selected_epoch"]
            row["thresholds"][route] = meta["val_threshold"]
            row["archives"][route] = path.name
            row["draw0"][route] = meta["test_draws"][0]
            draws[route] = meta["test_draws"]
        for route in ("projected", "direct"):
            row[route + "_minus_full"] = {k: v - row["full"][k] for k, v in row[route].items()}
            differences = [{k: off[k] - full[k] for k in published_delta}
                           for off, full in zip(draws[route], draws["full"], strict=True)]
            row[route + "_draw_min"] = {k: min(x[k] for x in differences) for k in published_delta}
            row[route + "_draw_max"] = {k: max(x[k] for x in differences) for k in published_delta}
    rows.append(row)
np.testing.assert_array_equal(coverage, labels)
keys = ("full", "projected", "direct", "projected_minus_full", "direct_minus_full",
        "projected_draw_min", "projected_draw_max", "direct_draw_min", "direct_draw_max")
summary = {key: mean([r[key] for r in rows]) for key in keys}
write_json(OUT / "fig4b-hgt-paired.json", dict(split_seed=1234, training_seed="1234 + fold",
           positive_triplets=int(labels.sum()), draws_per_fold=10, figure=figure, published_delta=published_delta,
           fold_selection="maximum validation PR-AUC per arm", f1_rule="threshold of maximum validation F1",
           folds=rows, mean=summary))
