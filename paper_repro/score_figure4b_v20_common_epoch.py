"""Figure 4b R4 comparison at the earlier of the two archived validation winners."""
from pathlib import Path

import numpy as np

from r4_score_audit import verify_replay
from research_score import digest, mean, read_json, write_json


HERE = Path(__file__).resolve().parent
OUT = HERE / "evidence/table4-v20"
HISTORY = HERE.parent / "faithful_repro"
source = HISTORY / "data/v2.0.npz"
with np.load(source) as arrays:
    labels = arrays["Y"].astype(bool)
hashes = dict(input_sha256=digest(source), code_sha256=digest(HISTORY / "code/faithful_r4.py"),
              historical_sha256=digest(HISTORY / "results_r4/v2.0_triplet_none_s1234.json"))
seeds = {}
for seed, suffix in ((1234, ""), (42, "-train42")):
    prior = read_json(OUT / f"fig4b-cl-paired{suffix}-matched.json")
    coverage = np.zeros(labels.shape, dtype=int)
    rows = []
    for fold, previous in enumerate(prior["folds"]):
        assert previous["fold"] == fold
        selected = previous["selected_epochs"]
        epoch = min(selected["full"], selected["matched"])
        stem = f"r4-fold{fold}-seed1234{suffix}"
        results, thresholds, files, draws, group_auc = {}, {}, {}, {}, {}
        with np.load(OUT / (stem + ".npz")) as split:
            np.add.at(coverage, tuple(split["test"].T), 1)
            train_pairs = {tuple(row) for row in split["train"][:, :2]}
            seen_pair = np.array([tuple(row) in train_pairs for row in split["test"][:, :2]])
            assert seen_pair.any() and not seen_pair.all()
            for arm, tail in (("full", ""), ("matched", "-no-cl-matched")):
                arm_stem = stem + tail
                original = read_json(OUT / (arm_stem + ".json"))
                assert original["selected_epoch"] == selected[arm]
                replayed = selected[arm] != epoch
                if replayed:
                    arm_stem += f"-common{epoch}"
                path = OUT / (arm_stem + ".npz")
                meta = read_json(path.with_suffix(".json"))
                assert meta["selected_epoch"] == epoch
                assert all(meta[k] == value for k, value in hashes.items())
                assert meta["scores_sha256"] == digest(path)
                assert meta.get("ablation", "none") == ("none" if arm == "full" else "no_cl")
                if replayed:
                    assert meta["source_epochs"] == [selected["full"], selected["matched"]]
                    assert meta["common_epoch"] == epoch and meta["training_seed"] == seed + fold
                    if arm == "matched":
                        assert meta["permutation_length"] == original["permutation_length"]
                        assert meta["matched_dropout_epochs"] == epoch
                with np.load(path) as data:
                    for part in ("train", "val", "test", "val_neg", "test_neg", "test_negs"):
                        np.testing.assert_array_equal(data[part], split[part])
                    n = len(split["test"])
                    assert data["test_scores"].shape == (11, 2 * n)
                    results[arm] = verify_replay(fold, data, meta, labels)
                    # Per-positive AUC credits against the same complete negative draws for both groups.
                    credit = np.zeros(n)
                    for scores in data["test_scores"][1:]:
                        negatives = np.sort(scores[n:])
                        left = negatives.searchsorted(scores[:n], side="left")
                        right = negatives.searchsorted(scores[:n], side="right")
                        credit += (left + right) / (2 * n)
                    credit /= len(data["test_scores"]) - 1
                    np.testing.assert_allclose(credit.mean(), results[arm]["auc"], atol=1e-12, rtol=0)
                    group_auc[arm] = dict(seen=float(credit[seen_pair].mean()),
                                          unseen=float(credit[~seen_pair].mean()))
                if not replayed:
                    assert results[arm] == previous[arm]
                thresholds[arm] = meta["val_threshold"]
                files[arm] = path.name
                draws[arm] = meta["test_draws"]
        delta = {k: v - results["full"][k] for k, v in results["matched"].items()}
        group_delta = {k: v - group_auc["full"][k] for k, v in group_auc["matched"].items()}
        paired_draws = [{k: b[k] - a[k] for k in b}
                        for a, b in zip(draws["full"], draws["matched"], strict=True)]
        rows.append(dict(fold=fold, common_epoch=epoch, selected_epochs={k: selected[k] for k in files},
                         score_files=files, thresholds=thresholds, **results, delta=delta,
                         positive_triplets=n, seen_pair_positives=int(seen_pair.sum()),
                         auc_by_positive_pair_status=group_auc, auc_delta_by_positive_pair_status=group_delta,
                         change_in_delta={k: v - previous["matched_minus_full"][k] for k, v in delta.items()},
                         draw0_delta=paired_draws[0],
                         archived_draw_min={k: min(d[k] for d in paired_draws) for k in paired_draws[0]},
                         archived_draw_max={k: max(d[k] for d in paired_draws) for k in paired_draws[0]}))
    np.testing.assert_array_equal(coverage, labels)
    summary = {key: mean([row[key] for row in rows])
               for key in ("full", "matched", "delta", "change_in_delta", "draw0_delta",
                           "auc_delta_by_positive_pair_status", "archived_draw_min", "archived_draw_max")}
    seeds[seed] = dict(folds=rows, mean=summary, prior_matched_delta=prior["mean"]["matched_minus_full"])
write_json(OUT / "fig4b-cl-common-epoch.json", dict(
    split_seed=1234, positive_triplets=int(labels.sum()), figure_delta=prior["figure_delta"], seeds=seeds,
    epoch_rule="earlier of full and dropout-matched no-CL validation winners within fold and training seed",
    f1_rule="threshold at maximum validation F1, separately for each arm at the common epoch"))
