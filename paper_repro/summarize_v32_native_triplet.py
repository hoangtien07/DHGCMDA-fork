"""Score the five saved release-port checkpoints against Table 4 on the two locked draw sets."""
import numpy as np

from check_r4_tdrc_v32_axes import DATA
from check_r4_score_heads import max_test_f1
from check_v32_native_triplet import OUT, array_hash, inputs, prep, sample_pairs
from research_score import binary, digest, mean, read_json, write_json


PAPER = dict(auc=.9181, aupr=.9271, f1_validation=.8674)
POOLS = ("native_draws", "r4_draws")


def rank_metrics(pos, neg, threshold):
    ordered = np.sort(pos)
    wins = 2 * len(pos) - np.searchsorted(ordered, neg, "right") - np.searchsorted(ordered, neg, "left")
    scores = np.r_[pos, neg]
    rank = np.argsort(-scores, kind="stable")
    ends = np.r_[np.flatnonzero(np.diff(scores[rank])), len(scores) - 1]
    tp = np.cumsum(rank < len(pos))[ends]
    precision = np.r_[1., tp / (ends + 1)]
    recall = np.r_[0., tp / len(pos)]
    f1 = 2 * (pos >= threshold).sum() / (len(pos) + (scores >= threshold).sum())
    return dict(auc=float(wins.mean() / (2 * len(pos))), aupr=float(np.trapz(precision, recall)),
                f1_validation=float(f1), f1_test_ceiling=max_test_f1(pos, neg))


def score_checkpoint(heads, pairs, lookup, fold, native):
    channels = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])
    assert np.isfinite(heads).all() and heads.shape == (len(pairs), 6)
    np.testing.assert_allclose(heads[:, 1:].sum(1), 1, rtol=0, atol=2e-6)

    def points(triples):
        m, d, k = np.moveaxis(triples, -1, 0)
        ix = lookup[m, d]
        assert ix.min() >= 0
        return heads[ix, 0] * heads[ix, channels[k]]

    val = np.vstack((fold["val"], fold["val_neg"]))
    val_y = np.arange(len(val)) < len(fold["val"])
    validation = binary(val_y, points(val), drop_intermediate=False)
    pos = points(fold["test"])
    metrics = {pool: mean([rank_metrics(pos, neg, validation["threshold"]) for neg in points(draws)])
               for pool, draws in zip(POOLS, (native, fold["test_negs"]), strict=True)}
    return validation, metrics


def verify_fold(index):
    args, labels, fold, views, target, native, pairs, lookup, contract = inputs(index)
    stem = OUT / f"native-triplet-fold{index}"
    row = read_json(stem.with_suffix(".json"))
    assert row["scores_sha256"] == digest(stem.with_suffix(".npz")) and row["release"] == prep.REVISION
    assert row["seed"] == args.seed + index and row["parameters"] == 2347461 and row["hgt_layers"] == 2
    assert row["fit_counts"] == contract["fit_counts"] and row["fit_weights"] == contract["weights"]
    assert row["split_sha256"] == contract["split_sha256"] and row["native_sha256"] == contract["native_sha256"]
    assert row["view_sha256"] == list(map(array_hash, views)) and row["fit_target_sha256"] == array_hash(target)
    assert row["fit_negative_ids"] == array_hash(sample_pairs(fold, target.shape, args)[1])
    assert row["release_channels"] == list(prep.RELEASE_TYPES) and row["source_channels"] == list(prep.SOURCE_TYPES)
    trajectory = {int(k): v for k, v in row["validation_aupr"].items()}
    assert list(trajectory) == list(range(args.eval_every, row["stop_epoch"] + 1, args.eval_every))
    assert max(trajectory, key=trajectory.get) == row["best_epoch"]
    for epoch in trajectory:
        best = max((e for e in trajectory if e <= epoch), key=trajectory.get)
        assert (epoch - best >= args.eval_every * args.patience or epoch == args.epochs) == (epoch == row["stop_epoch"])
    test = fold["test"]
    assert len(native) == len(fold["test_negs"]) == 10
    for draws in (native, fold["test_negs"]):
        assert not labels[tuple(draws.reshape(-1, 3).T)].any()
    metrics = {}
    with np.load(stem.with_suffix(".npz")) as archive:
        np.testing.assert_array_equal(archive["pairs"], pairs)
        for key, epoch in (("selected", row["best_epoch"]), ("epoch30", 30)):
            validation, metrics[key] = score_checkpoint(archive[key], pairs, lookup, fold, native)
            assert validation == row["metrics"][key]["validation"]
            np.testing.assert_allclose(validation["aupr"], trajectory[epoch], atol=1e-12, rtol=0)
            for pool, measured in metrics[key].items():
                for metric in PAPER:
                    np.testing.assert_allclose(measured[metric], row["metrics"][key][pool][metric], atol=1e-12, rtol=0)
    return np.ravel_multi_index(test.T, labels.shape), dict(
        fold=index, init_seed=row["seed"], best_epoch=row["best_epoch"], stop_epoch=row["stop_epoch"],
        positives=len(test), fit_pairs=row["fit_pairs"], fit_negative_pairs=row["fit_negatives"],
        validation_threshold=row["metrics"]["selected"]["validation"]["threshold"], metrics=metrics,
        within_pair=row["metrics"]["selected"]["within_pair"],
        native_protected_auc=row["metrics"]["selected"]["native_protected_auc"], scores_sha256=row["scores_sha256"])


def summarize():
    folds, held_out = [], []
    for index in range(5):
        test, row = verify_fold(index)
        folds.append(row)
        held_out.append(test)
    with np.load(DATA) as z:
        expected = np.flatnonzero(z["Y"])
    np.testing.assert_array_equal(np.sort(np.concatenate(held_out)), expected)
    means = {key: {pool: mean([r["metrics"][key][pool] for r in folds]) for pool in POOLS}
             for key in ("selected", "epoch30")}
    differences = {pool: {k: means["selected"][pool][k] - v for k, v in PAPER.items()} for pool in POOLS}
    tdrc = read_json(OUT / "tdrc-r4-fit.json")
    for index, row in enumerate(tdrc["folds"]):
        assert row["fold"] == index and row["split_archive_sha256"] == digest(OUT / f"r4-fold{index}-seed1234.npz")
    baselines = {arm: mean([r["scores"][arm]["balanced_draw_mean"] for r in tdrc["folds"]])
                 for arm in ("r4", "tdrc")}
    return dict(paper=PAPER, tolerance=.1, pooled_out_of_fold_positives=len(expected),
                aggregation="Mean of ten balanced draws per fold, then equal mean over five folds. "
                            "Checkpoint chosen by validation AUPR and F1 threshold chosen on validation. "
                            "Test-label F1 ceilings are per-draw diagnostics.",
                means=means, selected_minus_paper=differences,
                within_tolerance={pool: {k: abs(v) <= .1 for k, v in delta.items()} for pool, delta in differences.items()},
                mean_within_pair=float(np.mean([r["within_pair"] for r in folds])),
                mean_native_protected_auc=float(np.mean([r["native_protected_auc"] for r in folds])),
                same_fit_r4_draw_baselines=baselines, folds=folds)


if __name__ == "__main__":
    write_json(OUT / "native-triplet-cv.json", summarize())
