"""Compare the projected and direct R4 HGT bypasses with Figure 4b, HMDD v2.0."""
import argparse
from pathlib import Path

import numpy as np

from r4_score_audit import verify_replay
from research_score import digest, mean, read_json, write_json


HERE = Path(__file__).resolve().parent
OUT = HERE / "evidence/table4-v20"
HISTORY = HERE.parent / "faithful_repro"
DATA = HISTORY / "data/v2.0.npz"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--train-seed", type=int, choices=(1234, 42), default=1234)
parser.add_argument("--common-epoch", action="store_true", help="Compare direct vs full at the earlier validation winner")
options = parser.parse_args()
seed = options.train_seed
seed_suffix = "" if seed == 1234 else f"-train{seed}"
routes = ("projected", "direct") if seed == 1234 and not options.common_epoch else ("direct",)
report = f"fig4b-hgt-paired{seed_suffix}"
selection = "maximum validation PR-AUC per arm"
if options.common_epoch:
    original = read_json(OUT / f"{report}.json")
    report += "-common"
    selection = "earlier of full and direct validation winners per fold"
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
    if options.common_epoch:
        prior = original["folds"][fold]
        assert prior["fold"] == fold
        row["original_epochs"] = {arm: prior["epochs"][arm] for arm in ("full", "direct")}
        target = min(row["original_epochs"].values())
    draws = {}
    with np.load(OUT / (stem + ".npz")) as split:
        np.add.at(coverage, tuple(split["test"].T), 1)
        for route in ("full", *routes):
            suffix = "" if route == "full" else f"-no-hgt-{route}"
            path = OUT / (stem + seed_suffix + suffix + ".npz")
            if options.common_epoch:
                assert path.name == prior["archives"][route]
                assert read_json(path.with_suffix(".json"))["selected_epoch"] == prior["epochs"][route]
                if prior["epochs"][route] > target:
                    path = path.with_stem(path.stem + f"-common{target}")
            meta = read_json(path.with_suffix(".json"))
            assert all(meta[k] == v for k, v in hashes.items()) and digest(path) == meta["scores_sha256"]
            if options.common_epoch:
                assert meta["selected_epoch"] == target
                if prior["epochs"][route] > target:
                    assert meta["common_epoch"] == target and meta["training_seed"] == seed + fold
                    assert meta["ablation"] == ("none" if route == "full" else "no_hgt")
            if seed != 1234:
                assert meta["split_seed"] == meta["fit_negative_seed"] == 1234
                assert meta["training_seed"] == seed + fold
                assert meta["ablation"] == ("none" if route == "full" else "no_hgt")
            if route != "full":
                assert meta["ablation"] == "no_hgt" and meta["predictor_input"] == route
                assert meta["train_seed"] == seed + fold
                assert meta["bypass_code_sha256"] == digest(HERE / "r4_hgt_bypass.py")
            with np.load(path) as scores:
                for key in ("train", "val", "test", "val_neg", "test_neg", "test_negs"):
                    np.testing.assert_array_equal(scores[key], split[key])
                assert scores["test_scores"].shape == (11, 2 * len(split["test"]))
                row[route] = verify_replay(fold, scores, meta, labels)
                if options.common_epoch and prior["epochs"][route] == target:
                    assert row[route] == prior[route]
            row["epochs"][route] = meta["selected_epoch"]
            row["thresholds"][route] = meta["val_threshold"]
            row["archives"][route] = path.name
            row["draw0"][route] = meta["test_draws"][0]
            draws[route] = meta["test_draws"]
        for route in routes:
            row[route + "_minus_full"] = {k: v - row["full"][k] for k, v in row[route].items()}
            differences = [{k: off[k] - full[k] for k in published_delta}
                           for off, full in zip(draws[route], draws["full"], strict=True)]
            row[route + "_draw_min"] = {k: min(x[k] for x in differences) for k in published_delta}
            row[route + "_draw_max"] = {k: max(x[k] for x in differences) for k in published_delta}
    if options.common_epoch:
        row["change_in_delta"] = {k: v - prior["direct_minus_full"][k] for k, v in row["direct_minus_full"].items()}
    rows.append(row)
np.testing.assert_array_equal(coverage, labels)
keys = ["full", *routes, *(r + "_minus_full" for r in routes)]
keys.extend(r + bound for r in routes for bound in ("_draw_min", "_draw_max"))
if options.common_epoch:
    keys.append("change_in_delta")
summary = {key: mean([r[key] for r in rows]) for key in keys}
write_json(OUT / f"{report}.json", dict(split_seed=1234, training_seed=f"{seed} + fold",
           positive_triplets=int(labels.sum()), draws_per_fold=10, figure=figure, published_delta=published_delta,
           fold_selection=selection, f1_rule="threshold of maximum validation F1",
           folds=rows, mean=summary))
