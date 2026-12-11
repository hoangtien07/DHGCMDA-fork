"""Compare the five out-of-fold triplet results and class-specific rankings on the same test IDs."""

import numpy as np
from check_r4_score_heads import max_test_f1
from check_v20_release_loss import draw_metrics
from check_v20_release_triplet import CV, DIRECTORY, archive_path, components, inputs, verify
from check_v32_matched_within_pair import win_rate
from research_score import binary, digest, mean, read_json, write_json

NAMES = ("circulation", "epigenetics", "target", "genetics")
PUBLISHED = {"aupr": 0.9738, "auc": 0.9669, "f1": 0.9278}


def type_results(scores, test, labels):
    m, d, k = test.T
    assert np.isfinite(scores).all() and scores.shape == (len(test), len(NAMES))
    unknown = ~labels[m, d].astype(bool)
    rates = win_rate(scores, k, unknown)
    eligible = unknown.any(axis=1)
    confusion = np.zeros((4, 4), int)
    np.add.at(confusion, (k, scores.argmax(1)), 1)
    counts = {}
    for name, mask in [("all", eligible), *((name, eligible & (k == i)) for i, name in enumerate(NAMES))]:
        counts[name] = {
            "eligible_triples": int(mask.sum()),
            "eligible_comparisons": int(unknown[mask].sum()),
            "sum_triple_win_rates": float(rates[mask].sum()),
        }
    return {"confusion": confusion.tolist(), "within_pair": counts}


def summarize():
    rows, held_out = [], []
    tdrc_path = DIRECTORY.parent / "tdrc-r4-fit-scores.npz"
    tdrc = read_json(DIRECTORY.parent / "tdrc-r4-fit.json")
    assert digest(tdrc_path) == tdrc["score_archive_sha256"]
    for index in range(5):
        verify(index)
        data, _, fold, meta = inputs(index)
        labels, test = data["Y"], fold["test"]
        reference = tdrc["folds"][index]
        assert reference["fold"] == index and reference["split_archive_sha256"] == meta["scores_sha256"]
        with np.load(tdrc_path) as archived:
            val_y = np.repeat([True, False], len(fold["val"]))
            threshold = binary(val_y, archived[f"fold{index}_val"], drop_intermediate=False)["threshold"]
            assert threshold == reference["scores"]["tdrc"]["threshold"]
            tdrc_metrics = draw_metrics(
                archived[f"fold{index}_pos"], archived[f"fold{index}_neg"], threshold
            )
        np.testing.assert_allclose(
            tdrc_metrics["auc"],
            reference["scores"]["tdrc"]["balanced_draw_mean"]["auc"],
            rtol=0,
            atol=1e-12,
        )
        path = archive_path("bundled", index)
        record = read_json(path.with_suffix(".json"))
        selected = record["metrics"]["selected"]
        with np.load(path) as saved:
            heads = saved["selected"]
            lookup = np.full(labels.shape[:2], -1)
            lookup[tuple(saved["pairs"].T)] = np.arange(len(heads))
            release_types = type_results(heads[lookup[tuple(test[:, :2].T)], 1:], test, labels)
            positives = components(heads, lookup, test)
            head_aucs = []
            oracle_f1 = []
            for ids in fold["test_negs"]:
                negatives = components(heads, lookup, ids)
                a, b = positives[:, :, None], negatives[:, None, :]
                head_aucs.append(((a > b) + 0.5 * (a == b)).mean(axis=(1, 2)))
                oracle_f1.append(max_test_f1(positives[2], negatives[2]))
            assert np.mean(oracle_f1) + 1e-12 >= selected["r4_draws"]["f1_validation"]
        existence, type_auc, joint = np.mean(head_aucs, axis=0)
        assert abs(joint - selected["r4_draws"]["auc"]) < 1e-12
        ranks = release_types["within_pair"]["all"]
        assert (
            abs(ranks["sum_triple_win_rates"] / ranks["eligible_triples"] - selected["within_pair"]) < 1e-12
        )
        tensor = DIRECTORY.parent / f"r4-fold{index}-population.npy"
        source = read_json(tensor.with_suffix(".json"))
        assert (
            source["archived_sha256"] == meta["scores_sha256"] and digest(tensor) == source["tensor_sha256"]
        )
        # Multiplication by each pair's positive existence score preserves the within-pair type order.
        r4_joint = np.load(tensor, mmap_mode="r")[tuple(test[:, :2].T)]
        assert r4_joint.min() > 0
        r4_stats = mean(meta["test_draws"][1:])
        assert len(meta["test_draws"][1:]) == 10
        held_out.append(np.ravel_multi_index(test.T, labels.shape))
        rows.append(
            {
                "fold": index,
                "training_seed": record["seed"],
                "epoch": record["selected_epoch"],
                "stopped": record["stop_epoch"],
                "test_triples": len(test),
                "scores_sha256": digest(path),
                "split_sha256": meta["scores_sha256"],
                "release": selected["r4_draws"],
                "tdrc_same_fit": tdrc_metrics,
                "release_native_draws": selected["native_draws"],
                "release_epoch130": record["metrics"]["fixed"]["r4_draws"],
                "auc_existence_only": float(existence),
                "auc_type_only": float(type_auc),
                "oracle_max_f1_by_draw": oracle_f1,
                "r4": {
                    "aupr": r4_stats["aupr"],
                    "auc": r4_stats["auc"],
                    "f1_validation": r4_stats["f1_val_threshold"],
                },
                "type_ranking": {"release": release_types, "r4": type_results(r4_joint, test, labels)},
            }
        )
    np.testing.assert_array_equal(np.sort(np.concatenate(held_out)), np.flatnonzero(labels.ravel()))
    means = {
        model: mean([r[model] for r in rows])
        for model in ("release", "r4", "tdrc_same_fit", "release_native_draws", "release_epoch130")
    }
    release = means["release"]
    gaps = {
        "aupr": PUBLISHED["aupr"] - release["aupr"],
        "auc": PUBLISHED["auc"] - release["auc"],
        "f1": PUBLISHED["f1"] - release["f1_validation"],
    }
    pooled = {}
    for model in ("release", "r4"):
        counts = np.sum([r["type_ranking"][model]["confusion"] for r in rows], axis=0)
        np.testing.assert_array_equal(counts.sum(1), labels.sum((0, 1)))
        by_class = {}
        for name in ("all", *NAMES):
            groups = [r["type_ranking"][model]["within_pair"][name] for r in rows]
            eligible = sum(g["eligible_triples"] for g in groups)
            by_class[name] = {
                "eligible_triples": eligible,
                "comparisons": sum(g["eligible_comparisons"] for g in groups),
                "mean_within_pair": sum(g["sum_triple_win_rates"] for g in groups) / eligible,
            }
        pooled[model] = {
            "confusion": counts.tolist(),
            "support": counts.sum(1).tolist(),
            "top1_hits": counts.diagonal().tolist(),
            "top1_fraction": (counts.diagonal() / counts.sum(1)).tolist(),
            "within_pair": by_class,
        }
    result = {
        "source": "HMDD v2.0 Table 4, published five-fold values; project CV and validation F1 threshold",
        "release_type_names_in_csv_code_order_1_to_4": NAMES,
        "historical_name_caveat": "Legacy HMDD exclusive name matches favor genetics for code 3 and target for code 4. Metrics use numeric CSV codes.",
        "out_of_fold_test_triples": sum(map(len, held_out)),
        "folds": rows,
        "fold_means": means,
        "published": PUBLISHED,
        "published_minus_release": gaps,
        "within_absolute_0.1": {metric: abs(gap) <= 0.1 for metric, gap in gaps.items()},
        "mean_auc_existence_only": float(np.mean([r["auc_existence_only"] for r in rows])),
        "mean_auc_type_only": float(np.mean([r["auc_type_only"] for r in rows])),
        "oracle_max_f1_same_scores_and_draws": float(np.mean([r["oracle_max_f1_by_draw"] for r in rows])),
        "pooled_type_ranking": pooled,
    }
    write_json(CV / "summary.json", result)


if __name__ == "__main__":
    summarize()
