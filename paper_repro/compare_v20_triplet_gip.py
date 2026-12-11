"""Paired comparison of the released and fold-fit miRNA GIP on the five locked v2 triplet folds."""

from io import BytesIO

import numpy as np
from check_case_rank_bounds import binary_pairs
from check_release_anchors import release_file
from check_v20_release_triplet import CV, archive_path, array_hash, components, inputs, r4, verify
from research_score import mean, read_json, write_json
from summarize_v20_release_triplet import NAMES, PUBLISHED, type_results

ARMS = ("bundled", "r4_views")


def paired_fold(index, full):
    verify(index, arms=ARMS)
    data, _, fold, meta = inputs(index)
    labels, test = data["Y"], fold["test"]
    typed = labels.any(axis=2)
    fit = np.zeros(full.shape, bool)
    fit[tuple(fold["train"][:, :2].T)] = True
    assert np.all(~typed | full) and np.all(~fit | typed)
    held_out = np.zeros_like(fit)
    for k in ("val", "test"):
        held_out[tuple(fold[k][:, :2].T)] = True
    np.testing.assert_array_equal(typed & ~fit, held_out & ~fit)
    paths = [archive_path(arm, index) for arm in ARMS]
    original, control = [read_json(p.with_suffix(".json")) for p in paths]
    for key in (
        "release",
        "parameters",
        "hgt_layers",
        "seed",
        "split_sha256",
        "fit",
        "fit_negatives",
        "negative_ids",
        "views",
        "fixed_epoch",
        "anchor_loss",
        "anchor_negatives",
    ):
        assert original[key] == control[key], (index, key)
    views = control["views"]
    assert [k for k, v in views.items() if v["different"]] == ["sim_m1"]
    assert array_hash(r4.gip(fit.astype(np.float32))) == views["sim_m1"]["r4"]
    assert data["sim_m1"].ndim == 0
    bundled_inputs, fit_inputs = original["knn_input_hashes"], control["knn_input_hashes"]
    assert len(bundled_inputs) == len(fit_inputs) == 4
    assert bundled_inputs[0] != fit_inputs[0] and bundled_inputs[1:] == fit_inputs[1:]
    assert original["fit"]["fit_pairs"] == fit.sum() and meta["scores_sha256"] == control["split_sha256"]

    row = {
        "fold": index,
        "training_seed": control["seed"],
        "out_of_fold_triples": len(test),
        "fit_pairs": int(fit.sum()),
        "typed_pairs_missing_from_fit": int((typed & ~fit).sum()),
        "binary_only_pairs": int((full & ~typed).sum()),
        "gip_hashes": views["sim_m1"],
        "split_sha256": control["split_sha256"],
        "arms": {},
    }
    with np.load(paths[0]) as bundled, np.load(paths[1]) as fit_only:
        np.testing.assert_array_equal(bundled["pairs"], fit_only["pairs"])
        lookup = np.full(full.shape, -1)
        lookup[tuple(bundled["pairs"].T)] = np.arange(len(bundled["pairs"]))
        for arm, rec, archive in zip(ARMS, (original, control), (bundled, fit_only), strict=True):
            arm_data = {
                "scores_sha256": rec["scores_sha256"],
                "selected_epoch": rec["selected_epoch"],
                "stop_epoch": rec["stop_epoch"],
            }
            for checkpoint in ("selected", "fixed"):
                heads = archive[checkpoint]
                metrics = rec["metrics"][checkpoint]
                types = type_results(heads[lookup[tuple(test[:, :2].T)], 1:], test, labels)
                wins = types["within_pair"]["all"]
                assert wins["eligible_triples"] == len(test)
                within = wins["sum_triple_win_rates"] / len(test)
                np.testing.assert_allclose(within, metrics["within_pair"], atol=1e-12, rtol=0)
                pos = components(heads, lookup, test)
                aucs = []
                for draw in fold["test_negs"]:
                    a, b = pos[:, :, None], components(heads, lookup, draw)[:, None, :]
                    aucs.append(((a > b) + 0.5 * (a == b)).mean(axis=(1, 2)))
                existence, type_auc, joint = np.mean(aucs, axis=0)
                np.testing.assert_allclose(joint, metrics["r4_draws"]["auc"], atol=1e-12, rtol=0)
                arm_data[checkpoint] = {
                    "primary": metrics["r4_draws"],
                    "tdrc_draws": metrics["native_draws"],
                    "auc_existence": float(existence),
                    "auc_type": float(type_auc),
                    "within_pair": within,
                    "type_ranking": types,
                }
            row["arms"][arm] = arm_data
    return row, np.ravel_multi_index(test.T, labels.shape), labels


def aggregate(rows, checkpoint):
    result = {}
    for arm in ARMS:
        folds = [r["arms"][arm][checkpoint] for r in rows]
        conf = np.sum([f["type_ranking"]["confusion"] for f in folds], axis=0)
        ranking = {}
        for name in ("all", *NAMES):
            subsets = [f["type_ranking"]["within_pair"][name] for f in folds]
            ranking[name] = sum(s["sum_triple_win_rates"] for s in subsets) / sum(
                s["eligible_triples"] for s in subsets
            )
        result[arm] = {
            "primary": mean([f["primary"] for f in folds]),
            "tdrc_draws": mean([f["tdrc_draws"] for f in folds]),
            "auc_existence": float(np.mean([f["auc_existence"] for f in folds])),
            "auc_type": float(np.mean([f["auc_type"] for f in folds])),
            "pooled_within_pair": ranking,
            "confusion": conf.tolist(),
            "support": conf.sum(1).tolist(),
        }
    changes = []
    for r in rows:
        base, fit = (r["arms"][arm][checkpoint] for arm in ARMS)
        changes.append({k: fit["primary"][k] - v for k, v in base["primary"].items()})
    result["fit_minus_bundled_by_fold"] = changes
    result["mean_fit_minus_bundled"] = mean(changes)
    return result


def main():
    full = binary_pairs()
    bundled_gip = np.loadtxt(BytesIO(release_file("M_GSM.txt")))
    expected = r4.gip(full.astype(np.float64))
    np.testing.assert_allclose(expected, bundled_gip, rtol=0, atol=1e-7)
    rows, held_out = [], []
    for index in range(5):
        row, test_ids, labels = paired_fold(index, full)
        assert array_hash(bundled_gip.astype(np.float32)) == row["gip_hashes"]["bundled"]
        rows.append(row)
        held_out.append(test_ids)
    np.testing.assert_array_equal(np.sort(np.concatenate(held_out)), np.flatnonzero(labels))
    results = {key: aggregate(rows, key) for key in ("selected", "fixed")}
    prior = read_json(CV / "summary.json")
    assert results["selected"]["bundled"]["primary"] == prior["fold_means"]["release"]
    assert results["fixed"]["bundled"]["primary"] == prior["fold_means"]["release_epoch130"]
    assert (
        results["selected"]["bundled"]["confusion"] == prior["pooled_type_ranking"]["release"]["confusion"]
    )
    fit = results["selected"]["r4_views"]["primary"]
    write_json(
        CV / "gip-comparison.json",
        {
            "published": PUBLISHED,
            "published_minus_fit_gip": {
                k: v - fit["f1_validation" if k == "f1" else k] for k, v in PUBLISHED.items()
            },
            "full_binary_pairs": int(full.sum()),
            "typed_pairs": int(labels.any(2).sum()),
            "test_triples": sum(map(len, held_out)),
            "release_class_names": NAMES,
            "delta_direction": "fit GIP minus bundled GIP",
            "checkpoints": results,
            "folds": rows,
        },
    )


if __name__ == "__main__":
    main()
