"""Score matched triplet runs at independently validation-selected checkpoints."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir

import numpy as np
from filelock import FileLock
from sklearn.metrics import precision_recall_curve

from check_v32_hgt_cadence import load_run
from check_v32_knn_training import AugmentedKNN
from check_v32_native_triplet import DATA, OUT, array_hash, inputs, prep, run
from check_v32_tdrc_scalar_fit import evaluate
from research_score import digest, mean, read_json, write_json


ARMS = {"control": "native-knn-no-smoothing", "direct": "native-knn-direct-log"}
FULL_COUNTS = "native-knn-full-count-weights"


def aupr_quarters(positive, negative):
    truth = np.r_[np.ones(len(positive)), np.zeros(len(negative))]
    precision, recall, _ = precision_recall_curve(truth, np.r_[positive, negative])
    x, y = recall[::-1], precision[::-1]
    # Split each trapezoid at recall boundaries; vertical segments have zero area.
    dx = np.diff(x)
    active = dx > 0
    dx, start, height = dx[active], x[:-1][active], y[:-1][active]
    slope = np.diff(y)[active] / dx
    areas = []
    for left in (0.0, 0.25, 0.5, 0.75):
        lo, hi = np.clip(left - start, 0, dx), np.clip(left + 0.25 - start, 0, dx)
        areas.append(float(np.sum((hi - lo) * (height + 0.5 * (lo + hi) * slope))))
    return areas


def compare_fold(index, arms=None):
    if arms is None:
        arms = ARMS
    _, labels, fold, _, target, native, pairs, _, contract = inputs(index)
    channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    results = {}
    for name, stem in arms.items():
        key = f"{stem}-fold{index}"
        fixed = read_json(OUT / (key + ".json"))
        meta, archive = load_run(key + "-selected")
        assert meta["verified_prefix_scores_sha256"] == fixed["scores_sha256"]
        for field in ("seed", "code_sha256", "config_sha256", "fit_target_sha256", "fit_negative_ids",
                      "view_sha256", "knn_input_sha256", "split_sha256", "native_sha256", "fit_weights"):
            assert meta[field] == fixed[field], field
        if stem == FULL_COUNTS:
            for field in ("fit_type_mask_sha256", "type_loss_weights", "type_loss_counts"):
                assert meta[field] == fixed[field]
        assert meta["fit_target_sha256"] == array_hash(target) and meta["split_sha256"] == contract["split_sha256"]
        np.testing.assert_array_equal(archive["pairs"], pairs)
        history = {int(e): v for e, v in meta["validation_aupr"].items()}
        best, stop = meta["best_epoch"], meta["stop_epoch"]
        assert best == max(history, key=history.get) and list(history) == list(range(10, stop + 1, 10))
        earlier = {}
        for e, aupr in history.items():
            earlier[e] = aupr
            should_stop = e - max(earlier, key=earlier.get) >= 100 or e == 650
            assert should_stop == (e == stop)
        scores = archive["selected"]
        if best in (10, 30):
            with np.load(OUT / (key + ".npz")) as reference:
                np.testing.assert_array_equal(scores, reference[f"epoch{best}"])
        tensor = np.full(labels.shape, np.nan, dtype=scores.dtype)
        tensor[tuple(pairs.T)] = scores[:, [0]] * scores[:, channels]
        draws = dict(native_draws=native, r4_draws=fold["test_negs"])
        measured = evaluate(tensor, fold, draws, target.numpy() > 0)
        assert measured["validation"] == meta["metrics"]["selected"]["validation"]
        assert abs(history[best] - measured["validation"]["aupr"]) < 1e-12
        pools = {pool: values["mean"] for pool, values in measured["pools"].items()}
        for pool, values in pools.items():
            for m in ("auc", "aupr", "f1_validation"):
                np.testing.assert_allclose(values[m], meta["metrics"]["selected"][pool][m], rtol=0, atol=1e-12)
        results[name] = dict(best=best, stop=stop, validation_aupr=history[best], scores_sha256=meta["scores_sha256"],
                             pools=pools)
        if FULL_COUNTS in arms.values():
            positive = tensor[tuple(fold["test"].T)]
            areas = {}
            for pool, samples in draws.items():
                quarters = np.array([aupr_quarters(positive, tensor[tuple(ids.T)]) for ids in samples])
                expected = [r["aupr"] for r in measured["pools"][pool]["draws"]]
                np.testing.assert_allclose(quarters.sum(1), expected, atol=1e-12, rtol=0)
                areas[pool] = quarters.mean(0).tolist()
            results[name]["aupr_by_recall_quarter"] = areas
    return results, np.ravel_multi_index(fold["test"].T, labels.shape)


def summarize(full_counts=False):
    arms = {"scalar": ARMS["direct"], "full_counts": FULL_COUNTS} if full_counts else ARMS
    rows, test_ids = zip(*(compare_fold(i, arms) for i in range(5)))
    with np.load(DATA) as z:
        observed = np.sort(np.concatenate(test_ids))
        np.testing.assert_array_equal(observed, np.flatnonzero(z["Y"]))
    summary = {}
    if full_counts:
        prior = read_json(OUT / "native-knn-validation-selected-cv.json")
        for row, previous in zip(rows, prior["folds"], strict=True):
            assert all(row["scalar"][k] == v for k, v in previous["direct"].items())
        epoch30 = read_json(OUT / "native-fit-weight-recount-cv.json")["mean"]["epoch30"]
        fixed = {pool: {arm: epoch30[arm][pool] for arm in arms} for pool in ("native_draws", "r4_draws")}
    else:
        fixed = read_json(OUT / "native-knn-direct-log-cv.json")["groups"]["all_five"]["epoch30"]
    tdrc = read_json(OUT / "tdrc-scalar-fit-comparison.json")
    assert tdrc["test_triplets"] == len(observed)
    for pool in ("native_draws", "r4_draws"):
        base, candidate = arms
        scores = {arm: [r[arm]["pools"][pool] for r in rows] for arm in arms}
        delta = [{m: d[m] - c[m] for m in c} for c, d in zip(scores[base], scores[candidate], strict=True)]
        summary[pool] = {arm: mean(values) for arm, values in scores.items()}
        summary[pool][f"{candidate}_minus_{base}"] = mean(delta)
        summary[pool][f"{candidate}_higher_folds"] = {m: sum(r[m] > 0 for r in delta) for m in delta[0]}
        if full_counts:
            quarters = {arm: np.mean([r[arm]["aupr_by_recall_quarter"][pool] for r in rows], axis=0) for arm in arms}
            changes = quarters[candidate] - quarters[base]
            np.testing.assert_allclose(changes.sum(), mean(delta)["aupr"], rtol=0, atol=1e-12)
            summary[pool]["aupr_by_recall_quarter"] = {arm: a.tolist() for arm, a in quarters.items()}
            summary[pool]["aupr_by_recall_quarter"]["full_counts_minus_scalar"] = changes.tolist()
        for arm in arms:
            selected = summary[pool][arm]
            summary[pool][arm + "_minus_epoch30"] = {m: v - fixed[pool][arm][m] for m, v in selected.items()}
            target = "full" if arm == "full_counts" else "scalar"
            matched = tdrc["summary"][pool][target]
            summary[pool][f"{arm}_minus_{target}_tdrc"] = {m: v - matched[m] for m, v in selected.items()}
    return dict(folds=rows, test_positives=len(observed), summary=summary,
                selection="First highest validation AUPR; every 10 epochs, patience 100 epochs, maximum 650.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    available = dict(**ARMS, full_counts=FULL_COUNTS)
    parser.add_argument("--arm", choices=available)
    parser.add_argument("--compare-full-counts", action="store_true", help="summarize full-label and scalar direct-log runs")
    parser.add_argument("--fold", type=int, choices=range(5))
    cli = parser.parse_args()
    if cli.compare_full_counts and cli.arm is not None:
        parser.error("use --compare-full-counts by itself to score all five folds")
    if (cli.arm is None) != (cli.fold is None):
        parser.error("provide both --arm and --fold, or neither to summarize all ten runs")
    if cli.arm is None:
        filename = "native-fit-weight-recount-selected-cv.json" if cli.compare_full_counts else "native-knn-validation-selected-cv.json"
        write_json(OUT / filename, summarize(cli.compare_full_counts))
    else:
        key = f"{available[cli.arm]}-fold{cli.fold}"
        selected = OUT / (key + "-selected.json")
        lock_id = sha256(str(selected.resolve()).encode()).hexdigest()
        with FileLock(Path(gettempdir()) / f"dhgcmda-{lock_id}.lock"):
            if selected.is_file():
                meta, _ = load_run(key + "-selected")
                fixed = read_json(OUT / (key + ".json"))
                assert meta["verified_prefix_scores_sha256"] == digest(OUT / (key + ".npz"))
                assert meta["code_sha256"] == fixed["code_sha256"] and meta["split_sha256"] == fixed["split_sha256"]
                print(f"Verified saved result for {key}", flush=True)
            else:
                full_counts = cli.arm == "full_counts"
                run(False, fold_index=cli.fold, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
                    direct_log=cli.arm != "control", select_knn=True, all_fit_types=full_counts,
                    full_weight_denominator=full_counts, recount_type_weights=full_counts)
