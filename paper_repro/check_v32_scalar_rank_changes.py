"""Locate AUC changes from training-label construction on the six archived fold-0 arms."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_r4_tdrc_v32_axes import DATA, OUT, SOURCE_TYPES
from check_tdrc_on_r4_fit import fit_tdrc
from check_v32_matched_auc_types import contributions
from check_v32_type_scale_auc import oracle
from research_score import digest, mean, read_json, write_json


def pair_credit(pos, neg):
    # Twice the credit so ties and changes involving ties are counted exactly.
    return (pos[:, None] > neg).astype(np.int8) * 2 + (pos[:, None] == neg)


def matched_tdrc(shape, disease, split, fold_index=0):
    ref = read_json(OUT / "tdrc-r4-fit.json")
    path = OUT / "tdrc-r4-fit-scores.npz"
    assert digest(DATA) == ref["input_sha256"] and digest(path) == ref["score_archive_sha256"]
    fit = np.zeros(shape)
    fit[tuple(split["train"].T)] = 1
    tensor, stats, params = fit_tdrc(fit, disease)
    row = ref["folds"][fold_index]
    assert row["fold"] == fold_index and stats["converged"] and params == ref["params"] and stats["iterations"] == row["iterations"]
    with np.load(path) as archive:
        for key, ids in (("pos", split["test"]), ("val", np.vstack((split["val"], split["val_neg"]))),
                         ("neg", split["test_negs"])):
            np.testing.assert_array_equal(tensor[tuple(np.moveaxis(ids, -1, 0))], archive[f"fold{fold_index}_{key}"])
    return tensor


def evaluate(scores, reference, pos_types, neg_types):
    pos, negs = scores
    baseline_pos, baseline_negs = reference
    truth = np.arange(2 * len(pos)) < len(pos)
    rows = []
    # Per-type transition table: old loss/tie/win in rows, new loss/tie/win in columns.
    transitions = np.zeros((len(SOURCE_TYPES), 3, 3), dtype=np.int64)
    for neg, baseline_neg, kinds in zip(negs, baseline_negs, neg_types, strict=True):
        joined = np.r_[pos, neg]
        auc = roc_auc_score(truth, joined)
        matrix = contributions(pos, neg, pos_types, kinds)
        np.testing.assert_allclose(matrix.sum(), auc, rtol=0, atol=1e-12)
        within_credit = 0
        for i in range(len(SOURCE_TYPES)):
            p, n = pos_types == i, kinds == i
            old = pair_credit(baseline_pos[p], baseline_neg[n])
            new = pair_credit(pos[p], neg[n])
            transitions[i] += np.bincount((old * 3 + new).ravel(), minlength=9).reshape(3, 3)
            within_credit += new.sum()
        within = within_credit / (2 * len(pos) * len(neg))
        np.testing.assert_allclose(within, matrix.trace(), rtol=0, atol=1e-12)
        strict, weak = oracle(joined, truth, np.r_[pos_types, kinds])
        assert weak + 1e-12 >= strict >= auc - 1e-12
        rows.append(dict(auc=float(auc), same_type_share=float(within), different_type_share=float(auc - within),
                         strict_ceiling=float(strict), weak_ceiling=float(weak)))
    by_type = {}
    for name, table in zip(SOURCE_TYPES, transitions, strict=True):
        count = int(table.sum())
        by_type[name] = dict(comparisons=count, transition_counts=table.tolist(),
                             changed_fraction=float((count - table.trace()) / count),
                             baseline_auc=float(table.sum(1) @ np.arange(3) / (2 * count)),
                             arm_auc=float(table.sum(0) @ np.arange(3) / (2 * count)))
    average = mean(rows)
    total_pairs = len(pos) * negs.size
    weighted_within = sum(t["comparisons"] * t["arm_auc"] for t in by_type.values()) / total_pairs
    np.testing.assert_allclose(weighted_within, average["same_type_share"], rtol=0, atol=1e-12)
    return dict(mean=average, draws=rows, within_type=by_type)


def run():
    pilot = read_json(OUT / "scalar-target-fold0.json")
    native = OUT / "tdrc-triplet-v32-scores.npz"
    scores = OUT / "scalar-target-fold0-scores.npz"
    split_path = OUT / "r4-fold0-seed1234.npz"
    contract = read_json(OUT / "release-r4-fold0-contract.json")
    assert digest(native) == pilot["native_draws_sha256"] and digest(scores) == pilot["scores_sha256"]
    assert digest(split_path) == contract["split_sha256"] and digest(DATA) == contract["dataset_sha256"]
    with np.load(DATA) as data, np.load(split_path) as split, np.load(native) as tdrc, np.load(scores) as saved:
        labels = data["Y"].astype(bool)
        test = split["test"]
        pos = np.ravel_multi_index(test.T, labels.shape)
        np.testing.assert_array_equal(pos, tdrc["b7_0_pos"])
        draws = tdrc["b7_0_native_neg"]
        assert draws.shape == (10, len(pos)) and labels.ravel()[pos].all() and not labels.ravel()[draws].any()
        assert all(len(np.unique(ids)) == len(pos) for ids in draws)
        tensor = matched_tdrc(labels.shape, data["sim_d2"].astype(float), split).ravel()
        pairs = saved["pairs"]
        assert len(np.unique(pairs, axis=0)) == len(pairs)
        lookup = np.full(labels.shape[:2], -1)
        lookup[tuple(pairs.T)] = np.arange(len(pairs))
        m, d, pos_types = test.T
        a, b, neg_types = np.unravel_index(draws, labels.shape)
        p, n = lookup[m, d], lookup[a, b]
        assert min(p.min(), n.min()) >= 0
        arms = {}
        for arm in pilot["rows"]:
            ex, tp = saved[arm + "_existence"], saved[arm + "_type"]
            arms[arm] = ex[p] * tp[p, pos_types], ex[n] * tp[n, neg_types]
        arms["tdrc_same_fit"] = tensor[pos], tensor[draws]
        rows = {arm: evaluate(s, arms["multi"], pos_types, neg_types) for arm, s in arms.items()}
    for arm, row in pilot["rows"].items():
        np.testing.assert_allclose(rows[arm]["mean"]["auc"], row["scoring"]["mean"]["joint_exact_auc"],
                                   rtol=0, atol=1e-12)
    reference = rows["multi"]["mean"]
    for row in rows.values():
        values = row["mean"]
        row["delta_vs_multi"] = {k: values[k] - reference[k] for k in reference}
        delta = row["delta_vs_multi"]
        np.testing.assert_allclose(delta["auc"], delta["same_type_share"] + delta["different_type_share"],
                                   rtol=0, atol=1e-12)
    return dict(fold=0, epoch=pilot["epochs"], positives=len(test), negative_draws=len(draws),
                split_sha256=digest(split_path), score_sha256=digest(scores), native_ids_sha256=digest(native),
                design="Fixed native negative IDs. TDRC uses R4 fit positives only. Per-draw exact AUC, ties half. "
                       "Shares use all positive-negative comparisons as denominator. Ceilings use test labels.",
                arms=rows)


if __name__ == "__main__":
    write_json(OUT / "scalar-rank-changes-fold0.json", run())
