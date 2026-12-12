"""Compare the release and five-epoch HGT refresh schedules at matched epochs."""
import numpy as np

from check_v32_native_triplet import OUT, array_hash, inputs
from research_score import digest, mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS, score_checkpoint


def load_run(stem):
    path = OUT / (stem + ".npz")
    row = read_json(path.with_suffix(".json"))
    assert digest(path) == row["scores_sha256"]
    with np.load(path) as archive:
        return row, {key: archive[key] for key in archive.files}


def compare_fold(index):
    _, labels, fold, views, target, native, pairs, lookup, contract = inputs(index)
    release, original = load_run(f"native-triplet-fold{index}")
    fixed, changed = load_run(f"native-hgt-five-fold{index}")
    for field in ("seed", "parameters", "release", "split_sha256", "native_sha256", "fit_target_sha256",
                  "fit_pairs", "fit_negatives", "fit_counts", "fit_weights", "fit_negative_ids", "view_sha256",
                  "knn_input_sha256", "config_sha256", "source_channels", "release_channels", "hgt_layers"):
        assert fixed[field] == release[field], field
    assert release["split_sha256"] == contract["split_sha256"] and release["seed"] == 1234 + index
    assert release["fit_target_sha256"] == array_hash(target) and release["view_sha256"] == list(map(array_hash, views))
    assert fixed["graph_epochs"] == list(range(0, 31, 5)) and fixed["stop_epoch"] == 30
    assert fixed["code_sha256"].keys() == release["code_sha256"].keys()
    assert [k for k, v in fixed["code_sha256"].items() if release["code_sha256"][k] != v] == ["main_experiments_hetero1.py"]
    np.testing.assert_array_equal(original["pairs"], pairs)
    np.testing.assert_array_equal(changed["pairs"], pairs)
    archive = original
    control = release
    first = "selected"
    if release["best_epoch"] != 10:
        control, archive = load_run(f"native-release-fixed-epochs-fold{index}")
        assert control["code_sha256"] == release["code_sha256"]
        assert control["fit_negative_ids"] == release["fit_negative_ids"]
        assert control["graph_epochs"] == [e for e in release["graph_epochs"] if e <= 30]
        for e in (10, 20, 30):
            assert control["validation_aupr"][str(e)] == release["validation_aupr"][str(e)]
        np.testing.assert_array_equal(archive["pairs"], original["pairs"])
        np.testing.assert_array_equal(archive["epoch30"], original["epoch30"])
        first = "epoch10"
    test = fold["test"]
    assert labels[tuple(test.T)].all()
    for draws in (native, fold["test_negs"]):
        assert draws.shape == (10, len(test), 3) and not labels[tuple(draws.reshape(-1, 3).T)].any()
    epochs = {}
    for epoch, key in ((10, first), (30, "epoch30")):
        conditions = {}
        for arm, scores, meta, snapshot in (("release", archive, control, key), ("fixed", changed, fixed, f"epoch{epoch}")):
            val, pools = score_checkpoint(scores[snapshot], pairs, lookup, fold, native)
            stored = meta["metrics"][snapshot]
            assert val == stored["validation"] and val["aupr"] == meta["validation_aupr"][str(epoch)]
            conditions[arm] = {}
            for pool in POOLS:
                conditions[arm][pool] = {k: pools[pool][k] for k in PAPER}
                np.testing.assert_allclose(list(conditions[arm][pool].values()), [stored[pool][k] for k in PAPER],
                                           atol=1e-12, rtol=0)
        conditions["difference"] = {pool: {k: conditions["fixed"][pool][k] - conditions["release"][pool][k]
                                           for k in PAPER} for pool in POOLS}
        epochs[epoch] = conditions
    return np.ravel_multi_index(test.T, labels.shape), dict(
        fold=index, split_sha256=contract["split_sha256"], release_scores_sha256=control["scores_sha256"],
        fixed_scores_sha256=fixed["scores_sha256"], test_positives=len(test), epochs=epochs)


def run():
    folds, ids = [], []
    for i in range(5):
        test_ids, row = compare_fold(i)
        ids.extend(test_ids)
        folds.append(row)
    assert len(set(ids)) == len(ids) == 11748
    summaries = {}
    for label, group in (("all_five", folds), ("follow_up_four", folds[1:])):
        summaries[label] = {e: {arm: {pool: mean([f["epochs"][e][arm][pool] for f in group]) for pool in POOLS}
                                for arm in ("release", "fixed", "difference")} for e in (10, 30)}
    return dict(test_positives=len(ids), aggregation="Ten draws within fold, equal weights across folds. "
                "Difference = fixed five-epoch HGT refresh minus release. F1 threshold chosen on validation.",
                summaries=summaries, folds=folds)


if __name__ == "__main__":
    write_json(OUT / "native-hgt-five-cv.json", run())
