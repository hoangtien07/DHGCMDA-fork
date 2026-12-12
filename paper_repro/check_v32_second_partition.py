"""Test the locked scalar/full-count configuration on a second triplet partition."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir

import numpy as np
from filelock import FileLock
from sklearn.metrics import auc, precision_recall_curve, roc_auc_score

from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import SCALAR_FULL_COUNTS, checked_selection
from check_v32_knn_training import AugmentedKNN
from check_v32_native_triplet import DATA, OUT, array_hash, effective_weights, inputs, prep, run
from check_v32_tdrc_scalar_fit import evaluate
from research_score import mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS


SPLIT_SEED = 42


def verify_partition():
    with np.load(DATA) as z:
        labels = z["Y"].astype(bool)
    observed = set(np.flatnonzero(labels))
    # TDRC shuffles zero IDs using the draw number then takes as many as there are test positives.
    zeros = np.flatnonzero(~labels)
    max_size = (len(observed) + 4) // 5
    native_ids = []
    for draw in range(10):
        shuffled = zeros.copy()
        np.random.RandomState(draw).shuffle(shuffled)
        native_ids.append(shuffled[:max_size].copy())
    locked_draws = np.stack(native_ids)
    assignments = []
    val_neg_overlap = {}
    for seed in (None, SPLIT_SEED):
        fold_tests = []
        overlaps = []
        for i in range(5):
            _, _, fold, _, _, native, _, _, _ = inputs(i, seed)
            parts = [np.ravel_multi_index(fold[k].T, labels.shape) for k in ("train", "val", "test")]
            combined = np.concatenate(parts)
            assert len(combined) == len(observed) and set(combined) == observed
            assert len(fold["val_neg"]) == len(fold["val"]) and not labels[tuple(fold["val_neg"].T)].any()
            assert not labels[tuple(fold["test_negs"].reshape(-1, 3).T)].any()
            np.testing.assert_array_equal(np.ravel_multi_index(native.transpose(2, 0, 1), labels.shape),
                                          locked_draws[:, :len(fold["test"])])
            val_neg = np.ravel_multi_index(fold["val_neg"].T, labels.shape)
            overlaps.append({pool: int(np.intersect1d(val_neg, np.ravel_multi_index(draws.reshape(-1, 3).T, labels.shape)).size)
                             for pool, draws in (("native_draws", native), ("r4_draws", fold["test_negs"]))})
            fold_tests.append(parts[2])
        all_test = np.concatenate(fold_tests)
        assert len(all_test) == len(observed) and set(all_test) == observed
        assignments.append(fold_tests)
        val_neg_overlap[str(1234 if seed is None else seed)] = overlaps
    overlap = [[len(np.intersect1d(a, b)) for b in assignments[1]] for a in assignments[0]]
    assert np.all(np.array(overlap) > 0)
    return dict(test_positives=len(observed), old_by_new_test_overlap=overlap,
                distinct_validation_negatives_in_any_test_draw=val_neg_overlap)


def run_fold(index, fit_only_negatives=False):
    key = f"{SCALAR_FULL_COUNTS}-fold{index}-split{SPLIT_SEED}-selected"
    if fit_only_negatives:
        key += "-fit-only-negatives"
    path = OUT / (key + ".json")
    lock_id = sha256(str(path.resolve()).encode()).hexdigest()
    with FileLock(Path(gettempdir()) / f"dhgcmda-{lock_id}.lock"):
        if path.is_file():
            meta, _ = load_run(key)
            assert meta["split_seed"] == SPLIT_SEED and meta["split_sha256"] == inputs(index, SPLIT_SEED)[-1]["split_sha256"]
            print(f"Verified saved fold {index}", flush=True)
            return
        run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
            direct_log=True, select_knn=True, recount_type_weights=True, split_seed=SPLIT_SEED,
            fit_only_negatives=fit_only_negatives)


def balanced_metrics(positive, negative, threshold):
    # Restore the original total negative mass after removing validation IDs.
    weights = np.r_[np.ones(len(positive)), np.full(len(negative), len(positive) / len(negative))]
    truth = np.arange(len(weights)) < len(positive)
    scores = np.r_[positive, negative]
    precision, recall, _ = precision_recall_curve(truth, scores, sample_weight=weights)
    tp = (positive >= threshold).sum()
    return dict(auc=float(roc_auc_score(truth, scores, sample_weight=weights)), aupr=float(auc(recall, precision)),
                f1_validation=float(2 * tp / (len(positive) + weights[scores >= threshold].sum())))


def exclude_validation_negatives(tensor, fold, pools, checked):
    val_neg = np.ravel_multi_index(fold["val_neg"].T, tensor.shape)
    positive = tensor[tuple(fold["test"].T)]
    threshold = checked["validation"]["threshold"]
    clean = {}
    for pool, draws in pools.items():
        values = []
        for ids, original in zip(draws, checked["pools"][pool]["draws"], strict=True):
            flat = np.ravel_multi_index(ids.T, tensor.shape)
            negative = tensor.ravel()[flat]
            base = balanced_metrics(positive, negative, threshold)
            np.testing.assert_allclose([base[m] for m in PAPER], [original[m] for m in PAPER], atol=1e-12, rtol=0)
            keep = ~np.isin(flat, val_neg)
            assert keep.any()
            values.append(balanced_metrics(positive, negative[keep], threshold))
        clean[pool] = mean(values)
    return clean


def score_heads(heads, pairs, labels, fold, target, pools):
    np.testing.assert_allclose(heads[:, 1:].sum(1), 1, atol=2e-6, rtol=0)
    tensor = np.full(labels.shape, np.nan, dtype=heads.dtype)
    channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    tensor[tuple(pairs.T)] = heads[:, [0]] * heads[:, channels]
    return tensor, evaluate(tensor, fold, pools, target.numpy() > 0)


def original_exclusion(index, reference):
    _, labels, fold, _, target, native, pairs, _, _ = inputs(index)
    meta, archive = load_run(f"{SCALAR_FULL_COUNTS}-fold{index}-selected")
    assert meta["scores_sha256"] == reference["scores_sha256"]
    np.testing.assert_array_equal(archive["pairs"], pairs)
    pools = dict(native_draws=native, r4_draws=fold["test_negs"])
    tensor, checked = score_heads(archive["selected"], pairs, labels, fold, target, pools)
    for pool in POOLS:
        assert checked["pools"][pool]["mean"] == reference["pools"][pool]
    return exclude_validation_negatives(tensor, fold, pools, checked)


def score_fold(index):
    args, labels, fold, views, target, native, pairs, _, contract = inputs(index, SPLIT_SEED)
    stem = f"{SCALAR_FULL_COUNTS}-fold{index}"
    old = read_json(OUT / f"{stem}-selected.json")
    meta, archive = load_run(f"{stem}-split{SPLIT_SEED}-selected")
    assert meta["seed"] == old["seed"] == args.seed + index and meta["split_seed"] == SPLIT_SEED
    assert meta["split_sha256"] == contract["split_sha256"] and meta["split_arrays_sha256"] == contract["split_arrays_sha256"]
    for key in ("release", "config_sha256", "parameters", "hgt_layers", "view_order", "native_sha256"):
        assert meta[key] == old[key]
    assert meta["fit_target_sha256"] == array_hash(target) and meta["view_sha256"] == list(map(array_hash, views))
    counts = np.bincount(fold["train"][:, 2], minlength=len(prep.SOURCE_TYPES))
    channels = [prep.SOURCE_TYPES.index(k) for k in prep.RELEASE_TYPES]
    assert meta["type_loss_counts"] == counts[channels].tolist()
    assert meta["type_loss_weights"] == effective_weights(counts[channels], args.beta)
    assert "fit_type_mask_sha256" not in meta and meta["fit_weights"] == contract["weights"]
    np.testing.assert_array_equal(archive["pairs"], pairs)
    best, stop, history = checked_selection(meta)
    if best == 30:
        np.testing.assert_array_equal(archive["selected"], archive["epoch30"])
    scores = {}
    pools = dict(native_draws=native, r4_draws=fold["test_negs"])
    for snapshot, epoch in (("selected", best), ("epoch30", 30)):
        tensor, checked = score_heads(archive[snapshot], pairs, labels, fold, target, pools)
        assert checked["validation"] == meta["metrics"][snapshot]["validation"]
        np.testing.assert_allclose(checked["validation"]["aupr"], history[epoch], rtol=0, atol=1e-12)
        scores[snapshot] = {pool: checked["pools"][pool]["mean"] for pool in POOLS}
        for pool in POOLS:
            for key in PAPER:
                np.testing.assert_allclose(scores[snapshot][pool][key], meta["metrics"][snapshot][pool][key], rtol=0, atol=1e-12)
        if snapshot == "selected":
            scores["selected_without_validation_negatives"] = exclude_validation_negatives(tensor, fold, pools, checked)
    return dict(fold=index, seed=meta["seed"], best=best, stop=stop, scores=scores, split_sha256=meta["split_sha256"],
                scores_sha256=meta["scores_sha256"], validation_aupr=history[best])


def summarize():
    coverage = verify_partition()
    prior = read_json(OUT / "native-scalar-full-count-selected-cv.json")
    assert coverage["test_positives"] == prior["test_positives"]
    folds = [score_fold(i) for i in range(5)]
    original_clean = [original_exclusion(i, f["scalar_full_counts"]) for i, f in enumerate(prior["folds"])]
    output = {}
    for pool in POOLS:
        earlier = prior["summary"][pool]["selected"]["scalar_full_counts"]
        first = {k: earlier[k] for k in PAPER}
        selected, epoch30 = (mean([f["scores"][s][pool] for f in folds]) for s in ("selected", "epoch30"))
        gap = {k: abs(PAPER[k] - selected[k]) for k in PAPER}
        clean = mean([f["scores"]["selected_without_validation_negatives"][pool] for f in folds])
        first_clean = mean([f[pool] for f in original_clean])
        output[pool] = dict(original_selected=first, repeat_selected=selected, repeat_epoch30=epoch30,
                            repeat_minus_original={k: selected[k] - first[k] for k in PAPER},
                            original_excluding_validation_negatives=first_clean,
                            excluding_validation_negatives=clean,
                            exclusion_minus_primary={k: clean[k] - selected[k] for k in PAPER},
                            absolute_paper_gap=gap, within_tolerance=all(v <= 0.1 for v in gap.values()))
    return dict(original_split_seed=1234, repeat_split_seed=SPLIT_SEED, tolerance=0.1, paper=PAPER,
                selection=prior["selection"], coverage=coverage, folds=folds, summary=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--fold", type=int, choices=range(5))
    action.add_argument("--check-split", action="store_true")
    args = parser.parse_args()
    if args.fold is not None:
        run_fold(args.fold)
    elif args.check_split:
        print(verify_partition())
    else:
        write_json(OUT / "native-scalar-full-count-second-partition.json", summarize())
