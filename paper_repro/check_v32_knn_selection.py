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
from summarize_v32_native_triplet import PAPER, POOLS


ARMS = {"control": "native-knn-no-smoothing", "direct": "native-knn-direct-log"}
FULL_COUNTS = "native-knn-full-count-weights"
SCALAR_FULL_COUNTS = "native-knn-scalar-full-count-weights"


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


def checked_selection(meta):
    history = {int(e): v for e, v in meta["validation_aupr"].items()}
    best, stop = meta["best_epoch"], meta["stop_epoch"]
    assert best == max(history, key=history.get) and list(history) == list(range(10, stop + 1, 10))
    earlier = {}
    for e, aupr in history.items():
        earlier[e] = aupr
        should_stop = e - max(earlier, key=earlier.get) >= 100 or e == 650
        assert should_stop == (e == stop)
    return best, stop, history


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
        if stem in (FULL_COUNTS, SCALAR_FULL_COUNTS):
            for field in ("type_loss_weights", "type_loss_counts"):
                assert meta[field] == fixed[field]
            assert meta.get("fit_type_mask_sha256") == fixed.get("fit_type_mask_sha256")
            assert ("fit_type_mask_sha256" in meta) == (stem == FULL_COUNTS)
        assert meta["fit_target_sha256"] == array_hash(target) and meta["split_sha256"] == contract["split_sha256"]
        np.testing.assert_array_equal(archive["pairs"], pairs)
        best, stop, history = checked_selection(meta)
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
        if any(stem in arms.values() for stem in (FULL_COUNTS, SCALAR_FULL_COUNTS)):
            positive = tensor[tuple(fold["test"].T)]
            areas = {}
            for pool, samples in draws.items():
                quarters = np.array([aupr_quarters(positive, tensor[tuple(ids.T)]) for ids in samples])
                expected = [r["aupr"] for r in measured["pools"][pool]["draws"]]
                np.testing.assert_allclose(quarters.sum(1), expected, atol=1e-12, rtol=0)
                areas[pool] = quarters.mean(0).tolist()
            results[name]["aupr_by_recall_quarter"] = areas
    return results, np.ravel_multi_index(fold["test"].T, labels.shape)


def checked_folds(arms):
    rows, test_ids = zip(*(compare_fold(i, arms) for i in range(5)))
    with np.load(DATA) as z:
        observed = np.sort(np.concatenate(test_ids))
        np.testing.assert_array_equal(observed, np.flatnonzero(z["Y"]))
    return rows, len(observed)


def summarize(full_counts=False):
    arms = {"scalar": ARMS["direct"], "full_counts": FULL_COUNTS} if full_counts else ARMS
    rows, positives = checked_folds(arms)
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
    assert tdrc["test_triplets"] == positives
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
    return dict(folds=rows, test_positives=positives, summary=summary,
                selection="First highest validation AUPR; every 10 epochs, patience 100 epochs, maximum 650.")


def summarize_scalar_recount():
    candidate = "scalar_full_counts"
    arms = {"scalar": ARMS["direct"], candidate: SCALAR_FULL_COUNTS, "full_counts": FULL_COUNTS}
    rows, positives = checked_folds(arms)
    prior = read_json(OUT / "native-fit-weight-recount-selected-cv.json")
    fixed = read_json(OUT / "native-first-quarter-fixed-weight-contrast.json")
    ix = fixed["arms"].index(candidate)
    for i, (row, previous) in enumerate(zip(rows, prior["folds"], strict=True)):
        assert all(row[a] == previous[a] for a in ("scalar", "full_counts"))
        fixed_run = read_json(OUT / f"{SCALAR_FULL_COUNTS}-fold{i}.json")
        before = fixed_run["validation_aupr"]["30"]
        assert row[candidate]["validation_aupr"] >= before
        row[candidate]["validation_aupr_at_epoch30"] = before
        selected_run = read_json(OUT / f"{SCALAR_FULL_COUNTS}-fold{i}-selected.json")
        row[candidate]["zero_feature_updates"] = [
            dict(epoch=event["epoch"], axis=axis, rows=event[axis]["zero_feature_rows"])
            for event in selected_run["knn_refresh"]["updates"] for axis in ("mirna", "disease")
            if "zero_feature_rows" in event[axis]
        ]
    assert positives == prior["test_positives"]
    summary = {}
    for pool in POOLS:
        scores = {}
        for arm in arms:
            scores[arm] = [dict(**row[arm]["pools"][pool],
                                precision_first_quarter=4 * row[arm]["aupr_by_recall_quarter"][pool][0]) for row in rows]
        average = {arm: mean(values) for arm, values in scores.items()}
        comparisons = {}
        baseline30 = []
        for f in fixed["folds"]:
            metrics = f["epoch30"][pool]
            baseline30.append({**{m: metrics[m][ix] for m in PAPER},
                               "precision_first_quarter": 4 * metrics["quarter_area"][ix][0]})
        for name, reference in (("scalar_selected", scores["scalar"]), ("full_counts_selected", scores["full_counts"]),
                                ("same_arm_epoch30", baseline30)):
            delta = [{m: v[m] - b[m] for m in b} for v, b in zip(scores[candidate], reference, strict=True)]
            comparisons[name] = dict(mean=mean(delta), per_fold=delta,
                                     higher_folds={m: sum(d[m] > 1e-12 for d in delta) for m in delta[0]})
        summary[pool] = dict(selected=average, candidate_minus_reference=comparisons,
                             paper_minus_candidate={m: v - average[candidate][m] for m, v in PAPER.items()})
    return dict(folds=rows, test_positives=positives, selection=prior["selection"], summary=summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    available = dict(**ARMS, full_counts=FULL_COUNTS, scalar_full_counts=SCALAR_FULL_COUNTS)
    parser.add_argument("--arm", choices=available)
    comparison = parser.add_mutually_exclusive_group()
    comparison.add_argument("--compare-full-counts", action="store_true", help="summarize full-label and scalar direct-log runs")
    comparison.add_argument("--compare-scalar-recount", action="store_true", help="compare the scalar full-count run to its controls")
    parser.add_argument("--fold", type=int, choices=range(5))
    cli = parser.parse_args()
    if (cli.compare_full_counts or cli.compare_scalar_recount) and cli.arm is not None:
        parser.error("use the comparison option by itself to score all five folds")
    if (cli.arm is None) != (cli.fold is None):
        parser.error("provide both --arm and --fold, or neither to summarize all ten runs")
    if cli.compare_scalar_recount:
        write_json(OUT / "native-scalar-full-count-selected-cv.json", summarize_scalar_recount())
    elif cli.arm is None:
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
                    full_weight_denominator=full_counts, recount_type_weights=cli.arm in ("full_counts", "scalar_full_counts"))
