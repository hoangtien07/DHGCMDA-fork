"""Discrimination of release code 4 among typed out-of-fold pairs on HMDD v2.0."""

import numpy as np
from check_v20_release_triplet import CV, archive_path, inputs
from compare_v20_triplet_gip import ARMS
from research_score import digest, read_json, write_json
from sklearn.metrics import roc_auc_score

STRATA = ("all", "unseen_in_fit", "seen_in_fit")
CHECKPOINTS = ("selected", "fixed")


def cohort(fold, labels):
    test = fold["test"]
    positives = test[test[:, 2] == 3, :2]
    other = np.unique(test[test[:, 2] != 3, :2], axis=0)
    controls = other[~labels[tuple(other.T) + (3,)].astype(bool)]
    assert labels[tuple(positives.T) + (3,)].all() and labels[tuple(controls.T)].any(axis=1).all()
    ids = np.vstack((positives, controls))
    assert len(np.unique(ids, axis=0)) == len(ids)
    seen = np.zeros(labels.shape[:2], bool)
    seen[tuple(fold["train"][:, :2].T)] = True
    target_in_fit = fold["train"][fold["train"][:, 2] == 3, :2]
    assert not set(map(tuple, target_in_fit)).intersection(map(tuple, ids))
    return ids, np.arange(len(ids)) < len(positives), seen[tuple(ids.T)]


def distribution(values):
    return dict(zip(("q25", "median", "q75"), np.quantile(values, [0.25, 0.5, 0.75]).tolist(), strict=True))


def measure(ids, positive, channels):
    pos, ctrl = channels[positive], channels[~positive]
    p, n = pos[:, 3], ctrl[:, 3]
    credit = (p[:, None] > n) + 0.5 * (p[:, None] == n)
    auc = float(credit.mean())
    np.testing.assert_allclose(auc, roc_auc_score(positive, channels[:, 3]), rtol=0, atol=1e-12)
    matched = {}
    for axis, name in enumerate(("same_miRNA", "same_disease")):
        mask = ids[positive, axis, None] == ids[~positive, axis]
        matched[name] = {"comparisons": int(mask.sum()), "credit": float(credit[mask].sum())}
    competitors = pos[:, :3]
    strongest = competitors.max(1)
    # For softmax, this log ratio equals the code-4 logit minus its strongest rival's logit.
    assert (channels > 0).all()
    log_gap = np.log(channels[:, 3].astype(float)) - np.log(channels[:, :3].max(1).astype(float))
    return {
        "positive_pairs": len(p),
        "control_pairs": len(n),
        "auc": auc,
        "log_gap_auc": float(roc_auc_score(positive, log_gap)),
        "code4_on_positive": distribution(p),
        "code4_on_control": distribution(n),
        "strongest_other_minus_code4_on_positive": distribution(strongest - p),
        "positive_winners_codes_1_to_4": np.bincount(pos.argmax(1), minlength=4).tolist(),
        "positive_top_ties": int(((pos == pos.max(1, keepdims=True)).sum(1) > 1).sum()),
        "code4_tied_for_top": int((strongest == p).sum()),
        "number_of_other_channels_strictly_above_0_to_3": np.bincount(
            (competitors > p[:, None]).sum(1), minlength=4
        ).tolist(),
        "matched": matched,
    }


def aggregate(records):
    aucs = [r["auc"] for r in records]
    result = {
        "mean_fold_auc": float(np.mean(aucs)),
        "mean_fold_log_gap_auc": float(np.mean([r["log_gap_auc"] for r in records])),
        "fold_aucs": aucs,
        "positive_observations": sum(r["positive_pairs"] for r in records),
        "control_observations": sum(r["control_pairs"] for r in records),
        "positive_winners_codes_1_to_4": np.sum(
            [r["positive_winners_codes_1_to_4"] for r in records], axis=0
        ).tolist(),
        "positive_top_ties": sum(r["positive_top_ties"] for r in records),
        "code4_tied_for_top": sum(r["code4_tied_for_top"] for r in records),
        "number_of_other_channels_strictly_above_0_to_3": np.sum(
            [r["number_of_other_channels_strictly_above_0_to_3"] for r in records], axis=0
        ).tolist(),
    }
    for name in records[0]["matched"]:
        groups = [r["matched"][name] for r in records]
        count = sum(g["comparisons"] for g in groups)
        result[name] = {
            "comparisons": count,
            "auc_by_comparison": sum(g["credit"] for g in groups) / count if count else None,
        }
    return result


def r4_reference(index, fold, ids, positive, seen, split_sha):
    # R4 saved the exact conditional score at each observed type, and all four joint scores.
    root = CV.parent
    tensor = root / f"r4-fold{index}-population.npy"
    manifest = read_json(tensor.with_suffix(".json"))
    assert manifest["archived_sha256"] == split_sha and digest(tensor) == manifest["tensor_sha256"]
    joint = np.load(tensor, mmap_mode="r")
    m, d, k = fold["test"].T
    start = len(fold["val"]) + len(fold["val_neg"])
    head_path = root / f"r4-fold{index}-heads.npz"
    with np.load(head_path) as z:
        ex = z["existence"][start : start + len(k)]
        observed = z["type_score"][start : start + len(k)]
    assert (ex > 0).all()
    np.testing.assert_array_equal(ex * observed, joint[m, d, k])
    np.testing.assert_array_equal(ids[positive], fold["test"][k == 3, :2])
    existence = np.zeros(joint.shape[:2], dtype=ex.dtype)
    existence[m, d] = ex
    np.testing.assert_array_equal(existence[m, d], ex)
    neg_idx = tuple(ids[~positive].T)
    product = joint[neg_idx][:, 3]
    # Outward float32 neighbors bound the pre-rounding product, including any actual ties.
    low = np.nextafter(product, np.float32(-np.inf)).astype(float) / existence[neg_idx]
    high = np.nextafter(product, np.float32(np.inf)).astype(float) / existence[neg_idx]
    bounds = {}
    for name, mask in zip(STRATA, (np.ones_like(seen), ~seen, seen), strict=True):
        p = observed[k == 3][mask[positive], None]
        controls = mask[~positive]
        wins, possible = p > high[controls], p >= low[controls]
        bounds[name] = {
            "lower_auc": float(wins.mean()),
            "upper_auc": float(possible.mean()),
            "ambiguous_comparisons": int((wins != possible).sum()),
        }
    return {"bounds": bounds, "heads_sha256": digest(head_path), "joint_sha256": manifest["tensor_sha256"]}


def main():
    prior = read_json(CV / "gip-comparison.json")
    folds, pos_ids, ctrl_ids = [], [], []
    for index, ref in enumerate(prior["folds"]):
        data, _, fold, meta = inputs(index)
        assert index == ref["fold"] and meta["scores_sha256"] == ref["split_sha256"]
        labels = data["Y"]
        ids, positive, seen = cohort(fold, labels)
        pos_ids.extend(map(tuple, ids[positive]))
        ctrl_ids.extend(map(tuple, ids[~positive]))
        result = {"fold": index, "split_sha256": meta["scores_sha256"], "arms": {}}
        result["r4_reference"] = r4_reference(index, fold, ids, positive, seen, meta["scores_sha256"])
        for arm in ARMS:
            path = archive_path(arm, index)
            assert digest(path) == ref["arms"][arm]["scores_sha256"]
            arm_stats = {}
            with np.load(path) as z:
                lookup = np.full(labels.shape[:2], -1)
                lookup[tuple(z["pairs"].T)] = np.arange(len(z["pairs"]))
                rows = lookup[tuple(ids.T)]
                assert (rows >= 0).all()
                np.testing.assert_array_equal(z["pairs"][rows], ids)
                for checkpoint in CHECKPOINTS:
                    channels = z[checkpoint][rows, 1:]
                    assert channels.shape == (len(ids), 4) and np.isfinite(channels).all()
                    stats = {}
                    for name, mask in zip(STRATA, (np.ones_like(seen), ~seen, seen), strict=True):
                        stats[name] = measure(ids[mask], positive[mask], channels[mask])
                    assert (
                        stats["all"]["positive_winners_codes_1_to_4"]
                        == ref["arms"][arm][checkpoint]["type_ranking"]["confusion"][3]
                    )
                    arm_stats[checkpoint] = stats
            result["arms"][arm] = arm_stats
        folds.append(result)
    assert len(folds) == 5
    assert len(pos_ids) == len(set(pos_ids)) == labels[:, :, 3].sum()
    assert set(ctrl_ids) == set(map(tuple, np.argwhere(labels.any(2) & ~labels[:, :, 3].astype(bool))))
    summaries = {
        a: {c: {s: aggregate([r["arms"][a][c][s] for r in folds]) for s in STRATA} for c in CHECKPOINTS}
        for a in ARMS
    }
    write_json(
        CV / "code4-ranking.json",
        {
            "scores": "Code 4 conditional type probability, archive column 4 (column 0 is existence)",
            "controls": "Unique pairs per test fold with a held-out other code and no recorded code 4 anywhere in the typed tensor",
            "unique_positive_pairs": len(set(pos_ids)),
            "unique_control_pairs": len(set(ctrl_ids)),
            "controls_counted_across_folds": len(ctrl_ids),
            "r4_mean_fold_auc_bounds": {
                s: [
                    float(np.mean([r["r4_reference"]["bounds"][s][key] for r in folds]))
                    for key in ("lower_auc", "upper_auc")
                ]
                for s in STRATA
            },
            "folds": folds,
            "summary": summaries,
        },
    )


if __name__ == "__main__":
    main()
