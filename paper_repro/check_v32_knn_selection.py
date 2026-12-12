"""Compare the two unsmoothed type losses at validation-selected checkpoints."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir

import numpy as np
from filelock import FileLock

from check_v32_hgt_cadence import load_run
from check_v32_knn_training import AugmentedKNN
from check_v32_native_triplet import DATA, OUT, array_hash, inputs, prep, run
from check_v32_tdrc_scalar_fit import evaluate
from research_score import digest, mean, read_json, write_json


ARMS = {"control": "native-knn-no-smoothing", "direct": "native-knn-direct-log"}


def compare_fold(index):
    _, labels, fold, _, target, native, pairs, _, contract = inputs(index)
    channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    results = {}
    for name, stem in ARMS.items():
        key = f"{stem}-fold{index}"
        fixed = read_json(OUT / (key + ".json"))
        meta, archive = load_run(key + "-selected")
        assert meta["verified_prefix_scores_sha256"] == fixed["scores_sha256"]
        for field in ("seed", "code_sha256", "config_sha256", "fit_target_sha256", "fit_negative_ids",
                      "view_sha256", "knn_input_sha256", "split_sha256", "native_sha256", "fit_weights"):
            assert meta[field] == fixed[field], field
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
        measured = evaluate(tensor, fold, dict(native_draws=native, r4_draws=fold["test_negs"]), target.numpy() > 0)
        assert measured["validation"] == meta["metrics"]["selected"]["validation"]
        assert abs(history[best] - measured["validation"]["aupr"]) < 1e-12
        pools = {pool: values["mean"] for pool, values in measured["pools"].items()}
        for pool, values in pools.items():
            for m in ("auc", "aupr", "f1_validation"):
                np.testing.assert_allclose(values[m], meta["metrics"]["selected"][pool][m], rtol=0, atol=1e-12)
        results[name] = dict(best=best, stop=stop, validation_aupr=history[best], scores_sha256=meta["scores_sha256"],
                             pools=pools)
    return results, np.ravel_multi_index(fold["test"].T, labels.shape)


def summarize():
    rows, test_ids = zip(*(compare_fold(i) for i in range(5)))
    with np.load(DATA) as z:
        observed = np.sort(np.concatenate(test_ids))
        np.testing.assert_array_equal(observed, np.flatnonzero(z["Y"]))
    summary = {}
    fixed = read_json(OUT / "native-knn-direct-log-cv.json")["groups"]["all_five"]["epoch30"]
    tdrc = read_json(OUT / "tdrc-scalar-fit-comparison.json")
    assert tdrc["test_triplets"] == len(observed)
    for pool in ("native_draws", "r4_draws"):
        control, direct = ([r[name]["pools"][pool] for r in rows] for name in ARMS)
        delta = [{m: d[m] - c[m] for m in c} for c, d in zip(control, direct, strict=True)]
        summary[pool] = dict(control=mean(control), direct=mean(direct), direct_minus_control=mean(delta),
                             direct_higher_folds={m: sum(r[m] > 0 for r in delta) for m in delta[0]})
        for arm in ARMS:
            selected = summary[pool][arm]
            summary[pool][arm + "_minus_epoch30"] = {m: v - fixed[pool][arm][m] for m, v in selected.items()}
            matched = tdrc["summary"][pool]["scalar"]
            summary[pool][arm + "_minus_scalar_tdrc"] = {m: v - matched[m] for m, v in selected.items()}
    return dict(folds=rows, test_positives=len(observed), summary=summary,
                selection="First highest validation AUPR; every 10 epochs, patience 100 epochs, maximum 650.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--fold", type=int, choices=range(5))
    cli = parser.parse_args()
    if (cli.arm is None) != (cli.fold is None):
        parser.error("provide both --arm and --fold, or neither to summarize all ten runs")
    if cli.arm is None:
        write_json(OUT / "native-knn-validation-selected-cv.json", summarize())
    else:
        key = f"{ARMS[cli.arm]}-fold{cli.fold}"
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
                run(False, fold_index=cli.fold, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
                    direct_log=cli.arm == "direct", select_knn=True)
