"""Locate changes from actual paired R4 fits inside and outside altered supervision pairs."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_r4_tdrc_v32_axes import DATA, OUT
from check_v32_label_order_lineage import collapse
from prepare_v32 import SOURCE_TYPES
from research_score import binary, digest, mean, read_json, write_json


def wins(pos, neg):
    ordered = np.sort(pos)
    # Twice the number of wins, with one unit for each tie.
    return int((2 * len(pos) - ordered.searchsorted(neg, "left") - ordered.searchsorted(neg, "right")).sum())


def binary_f1(pos, neg, threshold):
    tp = int((pos >= threshold).sum())
    fp = int((neg >= threshold).sum())
    return 2 * tp / (len(pos) + tp + fp)


def compare(old, new, changed, test, negatives):
    def exposure(ids):
        m, d, _ = np.moveaxis(ids, -1, 0)
        return np.where(changed[m, d], 0, np.where(changed.any(1)[m] | changed.any(0)[d], 1, 2))

    pt, nt = exposure(test), exposure(negatives)
    base_pos, new_pos = old["pos"], new["pos"]
    threshold = old["cut"]
    rows = []
    for i, (base_neg, new_neg) in enumerate(zip(old["neg"], new["neg"], strict=True)):
        matrix = []
        groups = []
        for g in range(3):
            p, n = pt == g, nt[i] == g
            x, y = base_pos[p], new_pos[p]
            u, v = base_neg[n], new_neg[n]
            groups.append(dict(positives=int(p.sum()), negatives=int(n.sum()),
                               positive_score_changes=int((x != y).sum()), negative_score_changes=int((u != v).sum()),
                               positive_call_flips=int(((x >= threshold) != (y >= threshold)).sum()),
                               negative_call_flips=int(((u >= threshold) != (v >= threshold)).sum()),
                               tp_delta=int((y >= threshold).sum() - (x >= threshold).sum()),
                               fp_delta=int((v >= threshold).sum() - (u >= threshold).sum()),
                               within_auc_delta=(wins(y, v) - wins(x, u)) / (2 * len(x) * len(u))
                               if len(x) and len(u) else None))
            matrix.append([wins(y, new_neg[nt[i] == h]) - wins(x, base_neg[nt[i] == h]) for h in range(3)])
        denominator = 2 * len(base_pos) * len(base_neg)
        auc_delta = sum(map(sum, matrix)) / denominator
        truth = np.arange(len(base_pos) + len(base_neg)) < len(base_pos)
        np.testing.assert_allclose(auc_delta,
                                   roc_auc_score(truth, np.r_[new_pos, new_neg]) -
                                   roc_auc_score(truth, np.r_[base_pos, base_neg]), rtol=0, atol=1e-12)
        # Replace scores only on altered fit pairs, holding all other predictions fixed.
        local_pos = np.where(pt == 0, new_pos, base_pos)
        local_neg = np.where(nt[i] == 0, new_neg, base_neg)
        old_tp, old_fp = int((base_pos >= threshold).sum()), int((base_neg >= threshold).sum())
        for subset, pos, neg in ((groups[:1], local_pos, local_neg), (groups, new_pos, new_neg)):
            tp = old_tp + sum(g["tp_delta"] for g in subset)
            fp = old_fp + sum(g["fp_delta"] for g in subset)
            assert binary_f1(pos, neg, threshold) == 2 * tp / (len(pos) + tp + fp)
        rows.append(dict(groups=groups, twice_rank_win_delta=matrix, rank_denominator=denominator,
                         metrics=dict(auc_delta=auc_delta, old_f1=binary_f1(base_pos, base_neg, threshold),
                                      local_only_f1=binary_f1(local_pos, local_neg, threshold),
                                      new_f1_same_cut=binary_f1(new_pos, new_neg, threshold),
                                      new_f1_own_cut=binary_f1(new_pos, new_neg, new["cut"]))))
    return dict(changed_fit_pairs=int(changed.sum()), affected_mirnas=int(changed.any(1).sum()),
                affected_diseases=int(changed.any(0).sum()), old_cut=threshold, new_cut=new["cut"],
                mean=mean([r["metrics"] for r in rows]), draws=rows)


def main():
    pilot = read_json(OUT / "scalar-target-fold0.json")
    historical = read_json(OUT / "historical-scalar-fold0.json")
    lineage = read_json(OUT / "scalar-label-order-lineage.json")
    split_path = OUT / "r4-fold0-seed1234.npz"
    native = OUT / "tdrc-triplet-v32-scores.npz"
    pilot_scores = OUT / "scalar-target-fold0-scores.npz"
    hmdd_scores = OUT / "historical-scalar-fold0-scores.npz"
    assert digest(DATA) == lineage["dataset_sha256"]
    assert digest(split_path) == historical["split_sha256"] == lineage["v32"]["fit_folds"][0]["split_sha256"]
    assert digest(native) == pilot["native_draws_sha256"] == historical["native_sha256"]
    assert digest(pilot_scores) == pilot["scores_sha256"] and digest(hmdd_scores) == historical["scores_sha256"]
    assert pilot["epochs"] == historical["epoch"] == 30 and pilot["fold"] == historical["fold"] == 0
    arms = ("last_release_type", "local_csv", "last_recount", "local_recount", "historical")
    with np.load(DATA) as data, np.load(split_path) as split, np.load(native) as tdrc:
        labels = data["Y"].astype(bool)
        fit = np.zeros_like(labels)
        fit[tuple(split["train"].T)] = True
        test = split["test"]
        np.testing.assert_array_equal(np.ravel_multi_index(test.T, labels.shape), tdrc["b7_0_pos"])
        negatives = np.stack(np.unravel_index(tdrc["b7_0_native_neg"], labels.shape), axis=-1)
        assert negatives.shape == (10, len(test), 3)
        assert labels[tuple(test.T)].all() and not labels[tuple(negatives.reshape(-1, 3).T)].any()
        val = np.vstack((split["val"], split["val_neg"]))
        val_truth = np.arange(len(val)) < len(split["val"])
    rules = lineage["v32"]["orders_first_to_last"]
    names = ("release_names_tissue_5", "local_csv", "historical_names_tissue_5")
    targets = {n: collapse(fit, [SOURCE_TYPES.index(t) for t in rules[n]]) for n in names}
    scores = {}
    with np.load(pilot_scores) as old, np.load(hmdd_scores) as hist:
        pairs = old["pairs"]
        np.testing.assert_array_equal(pairs, hist["pairs"])
        lookup = np.full(labels.shape[:2], -1)
        lookup[tuple(pairs.T)] = np.arange(len(pairs))
        for arm, rule in zip(arms, (names[0], names[1], names[0], names[1], names[2]), strict=True):
            if arm == "historical":
                meta = historical
                ex, types = hist["existence"], hist["type"]
                expected_auc = meta["scores"]["mean"]["joint_exact_auc"]
            else:
                meta = pilot["rows"][arm]
                ex, types = old[arm + "_existence"], old[arm + "_type"]
                expected_auc = meta["scoring"]["mean"]["joint_exact_auc"]
            assert meta["first_prediction_sha256"] == historical["first_prediction_sha256"]
            np.testing.assert_array_equal(np.bincount(targets[rule].ravel())[1:], meta["retained_by_type"])

            def points(ids):
                m, d, k = np.moveaxis(ids, -1, 0)
                ix = lookup[m, d]
                assert ix.min() >= 0
                return ex[ix] * types[ix, k]

            pos, neg = points(test), points(negatives)
            auc = np.mean([wins(pos, row) / (2 * len(pos) * len(row)) for row in neg])
            np.testing.assert_allclose(auc, expected_auc, rtol=0, atol=1e-12)
            scores[arm] = dict(cut=binary(val_truth, points(val), drop_intermediate=False)["threshold"],
                               pos=pos, neg=neg, auc=float(auc))
    np.testing.assert_array_equal(pilot["rows"]["last_release_type"]["fit_weights"], pilot["rows"]["local_csv"]["fit_weights"])
    results = {}
    for a, b, before, after in (("last_release_type", "local_csv", names[0], names[1]),
                                ("last_recount", "local_recount", names[0], names[1]),
                                ("historical", "local_recount", names[2], names[1])):
        diff = targets[before] != targets[after]
        results[f"{a}_to_{b}"] = compare(scores[a], scores[b], diff, test, negatives)
    write_json(OUT / "order-nonlocal-r4-fold0.json",
               dict(seed=1234, fold=0, epoch=30, split_sha256=digest(split_path), draws_sha256=digest(native),
                    input_scores_sha256=[digest(pilot_scores), digest(hmdd_scores)], positives=len(test),
                    groups=["changed fit pair", "other pair sharing an endpoint", "neither endpoint"],
                    auc={k: v["auc"] for k, v in scores.items()}, comparisons=results))


if __name__ == "__main__":
    main()
