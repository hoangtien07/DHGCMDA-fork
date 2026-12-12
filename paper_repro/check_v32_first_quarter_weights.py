"""Isolate the role of Eq. 34 class counts in early precision at matched epochs."""
import argparse

import numpy as np

from check_v32_early_precision import by_group, first_quarter
from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import ARMS, FULL_COUNTS, aupr_quarters
from check_v32_knn_training import AugmentedKNN
from check_v32_native_triplet import OUT, inputs, prep, run
from check_v32_tdrc_scalar_fit import evaluate
from research_score import read_json, write_json


STEMS = {"scalar": ARMS["direct"], "scalar_full_counts": "native-knn-scalar-full-count-weights",
         "full_weight_sum": "native-knn-all-fit-weight-sum", "full_counts": FULL_COUNTS}


def compare_draw(ids_pos, ids_neg, lookup, seen, scores):
    pos = (lookup[tuple(ids_pos[:, :2].T)], ids_pos[:, 2])
    neg = (lookup[tuple(ids_neg[:, :2].T)], ids_neg[:, 2])
    assert pos[0].min() >= 0 and neg[0].min() >= 0
    groups, areas = {}, {}
    for arm, score in scores.items():
        positive, negative = score[pos], score[neg]
        deficit, _ = first_quarter(positive, negative)
        groups[arm] = by_group(ids_neg, seen, deficit)
        if arm in STEMS:
            areas[arm] = aupr_quarters(positive, negative)
    # Change one output at a time for the two models that both learned all fit labels.
    old, new = groups["full_weight_sum"], groups["full_counts"]
    type_first = groups["new_type"] - old
    type_last = new - groups["new_existence"]
    existence_first = groups["new_existence"] - old
    existence_last = new - groups["new_type"]
    return dict(quarter_area=np.array([areas[a] for a in STEMS]),
                deficit_by_group=np.array([groups[a] for a in STEMS]),
                type_first=type_first, type_last=type_last, existence_first=existence_first, existence_last=existence_last)


def compare_fold(index, prior, fit):
    _, labels, fold, _, target, native, pairs, lookup, contract = inputs(index)
    assert fit["split_sha256"] == contract["split_sha256"] and prior["fold"] == fit["fold"] == index
    heads, metadata = {}, {}
    for arm, stem in STEMS.items():
        meta, archive = load_run(f"{stem}-fold{index}")
        assert meta["split_sha256"] == fit["split_sha256"]
        if arm != "scalar_full_counts":
            assert meta["scores_sha256"] == prior["scores_sha256"][arm]
        np.testing.assert_array_equal(archive["pairs"], pairs)
        heads[arm] = {key: archive[key] for key in ("epoch10", "epoch30")}
        metadata[arm] = meta
    old, new = metadata["full_weight_sum"], metadata["full_counts"]
    scalar, scalar_new = metadata["scalar"], metadata["scalar_full_counts"]
    for key in ("seed", "fit_target_sha256", "fit_negative_ids", "config_sha256", "view_sha256",
                "knn_input_sha256", "graph_epochs", "fit_weights", "release_channels", "source_channels"):
        assert all(meta[key] == old[key] for meta in metadata.values())
    assert all(meta["knn_refresh"]["initial_graphs"] == old["knn_refresh"]["initial_graphs"] for meta in metadata.values())
    assert scalar["code_sha256"] == scalar_new["code_sha256"] and "fit_type_mask_sha256" not in scalar_new
    assert old["code_sha256"] == new["code_sha256"] and old["fit_type_mask_sha256"] == new["fit_type_mask_sha256"]
    assert old["fit_weights"] == fit["arms"]["scalar_counts"]["weights"]
    assert scalar_new["type_loss_weights"] == new["type_loss_weights"] == fit["arms"]["full_counts"]["weights"]
    assert scalar_new["type_loss_counts"] == new["type_loss_counts"] == fit["full_counts"]
    src = [1 + prep.RELEASE_TYPES.index(t) for t in prep.SOURCE_TYPES]
    pos = fold["test"]
    seen = target.numpy() > 0
    assert labels[tuple(pos.T)].all()
    results = {}
    pools = dict(native_draws=native, r4_draws=fold["test_negs"])
    for epoch in ("epoch10", "epoch30"):
        h = {arm: heads[arm][epoch] for arm in STEMS}
        scores = {arm: a[:, [0]] * a[:, src] for arm, a in h.items()}
        scores["new_type"] = h["full_weight_sum"][:, [0]] * h["full_counts"][:, src]
        scores["new_existence"] = h["full_counts"][:, [0]] * h["full_weight_sum"][:, src]
        tensor = np.full(labels.shape, np.nan, dtype=h["scalar_full_counts"].dtype)
        tensor[tuple(pairs.T)] = scores["scalar_full_counts"]
        measured = evaluate(tensor, fold, pools, seen)
        assert measured["validation"] == scalar_new["metrics"][epoch]["validation"]
        results[epoch] = {}
        for pool, draws in pools.items():
            assert not labels[tuple(draws.reshape(-1, 3).T)].any() and len(draws) == 10
            rows = [compare_draw(pos, neg, lookup, seen, scores) for neg in draws]
            avg = {k: np.mean([r[k] for r in rows], axis=0) for k in rows[0]}
            q, deficit = avg["quarter_area"], avg["deficit_by_group"]
            auprs = [meta["metrics"][epoch][pool]["aupr"] for meta in metadata.values()]
            np.testing.assert_allclose(q.sum(1), auprs, rtol=0, atol=1e-12)
            np.testing.assert_allclose(q[:, 0] + deficit.sum(1), 0.25, rtol=0, atol=1e-12)
            for first, last in (("type_first", "existence_last"), ("existence_first", "type_last")):
                np.testing.assert_allclose(avg[first] + avg[last], deficit[3] - deficit[2], rtol=0, atol=1e-12)
            # Both differences are full-count weights minus scalar-count weights, in units of PR area.
            avg["count_effect_scalar_labels"] = q[1] - q[0]
            avg["count_effect_full_labels"] = q[3] - q[2]
            avg["interaction"] = avg["count_effect_full_labels"] - avg["count_effect_scalar_labels"]
            for metric in ("auc", "aupr", "f1_validation"):
                saved = [metadata[a]["metrics"][epoch][pool][metric] for a in STEMS]
                checked = [measured["pools"][pool]["mean"][metric] if a == "scalar_full_counts"
                           else prior["epochs"][epoch][a][pool][metric] for a in STEMS]
                np.testing.assert_allclose(saved, checked, atol=1e-12, rtol=0)
                avg[metric] = np.array(checked)
            results[epoch][pool] = {k: v.tolist() for k, v in avg.items()}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-fold", type=int, choices=range(5))
    cli = parser.parse_args()
    if cli.train_fold is not None:
        run(False, fold_index=cli.train_fold, fixed_hgt=True, knn_refresh=AugmentedKNN(),
            without_type_smoothing=True, direct_log=True, recount_type_weights=True)
        raise SystemExit(0)
    prior = read_json(OUT / "native-fit-weight-recount-cv.json")
    fit = read_json(OUT / "native-fit-weight-recount.json")
    folds = [compare_fold(i, prior["folds"][i], fit["folds"][i]) for i in range(5)]
    means = {epoch: {pool: {k: np.mean([f[epoch][pool][k] for f in folds], axis=0).tolist() for k in row}
                     for pool, row in pools.items()} for epoch, pools in folds[0].items()}
    groups = [f"{t}/{s}" for t in prep.SOURCE_TYPES for s in ("unseen", "seen")]
    write_json(OUT / "native-first-quarter-fixed-weight-contrast.json",
               dict(arms=list(STEMS), groups=groups, recall_edges=[0, .25, .5, .75, 1], folds=folds, mean=means))
