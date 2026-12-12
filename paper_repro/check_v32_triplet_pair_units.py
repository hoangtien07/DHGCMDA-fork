"""Measure pair multiplicity on the locked v3.2 triplet checkpoints."""
import numpy as np
from scipy.stats import hypergeom

from check_v20_triplet_pair_units import threshold_on_validation
from check_v32_negative_population import paths
from check_v32_native_triplet import OUT, inputs, prep
from check_v32_population_heads import METRICS
from research_score import digest, mean, read_json, write_json
from score_v20_release_population import evaluate
from summarize_v32_native_triplet import rank_metrics


DRAWS = 512


def by_type_count(pos, pair_ids, neg, type_count, outside_ids):
    ids, inverse, counts = np.unique(pair_ids, return_inverse=True, return_counts=True)
    ordered = np.sort(neg)
    credits = (ordered.searchsorted(pos, "left") + ordered.searchsorted(pos, "right")) / (2 * len(neg))
    per_pair = np.bincount(inverse, weights=credits) / counts
    outside = np.isin(ids, outside_ids)
    rows, weights, gaps = {}, [], []
    for k in np.unique(type_count[ids]):
        take = type_count[ids] == k
        row = {}
        for name, mask in (("outside", take & outside), ("overlap", take & ~outside)):
            row[name] = dict(count=int(mask.sum()), auc=float(per_pair[mask].mean()) if mask.any() else None)
        weight = min(row["outside"]["count"], row["overlap"]["count"])
        if weight:
            weights.append(weight)
            gaps.append(row["overlap"]["auc"] - row["outside"]["auc"])
        rows[str(k)] = row
    return dict(strata=rows, common_weight=sum(weights), standardized_auc_gap=float(np.average(gaps, weights=weights)),
                outside_auc=float(per_pair[outside].mean()), overlap_auc=float(per_pair[~outside].mean()))


def one_positive_type(pos, pair_ids, neg, threshold, seed):
    # Select one true held-out type uniformly for each distinct positive pair.
    ids, inverse, counts = np.unique(pair_ids, return_inverse=True, return_counts=True)
    n = len(ids)
    size = len(neg)
    ordered = np.sort(neg)
    credit = (ordered.searchsorted(pos, "left") + ordered.searchsorted(pos, "right")) / (2 * size)
    expected_auc = float(np.sum(credit / counts[inverse]) / n)
    hits = np.bincount(inverse, weights=(pos >= threshold).astype(float), minlength=n) / counts
    certain = int((hits == 1).sum())
    tp_mass = np.array([1.])
    for prob in hits[(hits > 0) & (hits < 1)]:
        tp_mass = np.convolve(tp_mass, [1 - prob, prob])
    tp = certain + np.arange(len(tp_mass))
    fp = np.arange(n + 1)
    fp_mass = hypergeom.pmf(fp, size, int((neg >= threshold).sum()), n)
    np.testing.assert_allclose([fp_mass.sum(), tp_mass.sum()], 1, atol=1e-10, rtol=0)
    expected_f1 = float(tp_mass @ ((2 * tp[:, None] / (n + tp[:, None] + fp)) @ fp_mass))
    by_pair = np.argsort(inverse, kind="stable")
    starts = counts.cumsum() - counts
    rng = np.random.default_rng(seed)
    metrics = []
    for _ in range(DRAWS):
        choice = by_pair[starts + rng.integers(counts)]
        assert np.array_equal(inverse[choice], np.arange(n))
        row = rank_metrics(pos[choice], rng.choice(neg, n, replace=False), threshold)
        metrics.append([row[k] for k in ("auc", "aupr", "f1_validation")])
    center = np.mean(metrics, axis=0)
    se = np.std(metrics, axis=0, ddof=1) / np.sqrt(DRAWS)
    assert np.all(np.abs(center[[0, 2]] - [expected_auc, expected_f1]) <= 7 * se[[0, 2]] + 1e-12)
    return dict(expected_auc=expected_auc, simulated_aupr=float(center[1]), aupr_mc_se=float(se[1]),
                expected_draw_f1=expected_f1, draws=DRAWS, seed=seed)


def run():
    ref_path = OUT / "native-fit-only-population-heads.json"
    ref = read_json(ref_path)
    folds, triplets, pair_folds, unseen = [], [], [], []
    for index, previous in enumerate(ref["folds"]):
        _, labels, fold, _, _, _, _, _, contract = inputs(index, 42)
        _, path = paths(index)
        assert digest(path) == previous["population_sha256"] and contract["split_sha256"] == previous["split_sha256"]
        heads = np.load(path, mmap_mode="r")
        shape = labels.shape[:2]
        ids = {s: np.ravel_multi_index(fold[s][:, :2].T, shape) for s in ("test", "train", "val", "val_neg")}
        typed = labels.any(2).ravel()
        distinct, counts = np.unique(ids["test"], return_counts=True)
        assert typed[distinct].all()
        outside = np.setdiff1d(distinct, np.union1d(ids["train"], ids["val"]))
        triplets.extend(np.ravel_multi_index(fold["test"].T, labels.shape))
        pair_folds.extend(distinct)
        unseen.extend(outside)
        existence = heads[:, :, 0].ravel()
        threshold = threshold_on_validation(existence, ids["val"], ids["val_neg"])
        assert threshold == previous["validation"]["existence"]["threshold"]
        val_neg = np.unique(ids["val_neg"][~typed[ids["val_neg"]]])
        val_pos = np.unique(ids["val"])
        pair_threshold = threshold_on_validation(existence, val_pos, val_neg)
        negatives = existence[~typed]
        triple = previous["pools"]["unrecorded_pair"]["existence"]
        assert triple["candidates"] == len(negatives) * labels.shape[2] and triple["positives"] == len(ids["test"])
        # Duplicate scores on the negative axis have no effect on population AUC.
        ordered = np.sort(negatives)
        scores = existence[ids["test"]]
        baseline_auc = (ordered.searchsorted(scores, "left") + ordered.searchsorted(scores, "right")).mean() / (2 * len(ordered))
        np.testing.assert_allclose(baseline_auc, triple["expected_auc"], rtol=0, atol=1e-12)
        paired = evaluate(existence[distinct], negatives, threshold)
        recalibrated = paired if pair_threshold == threshold else evaluate(existence[distinct], negatives, pair_threshold)
        novel = evaluate(existence[outside], negatives, pair_threshold)
        channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
        joint = heads[:, :, :1] * heads[:, :, channels]
        pos_joint, neg_joint = joint[tuple(fold["test"].T)], joint[~labels]
        is_outside = np.isin(ids["test"], outside)
        joint_groups = {}
        for j, (group, keep) in enumerate((("all", np.ones(len(is_outside), dtype=bool)),
                                           ("outside", is_outside), ("overlap", ~is_outside))):
            joint_groups[group] = one_positive_type(pos_joint[keep], ids["test"][keep], neg_joint,
                                                    previous["validation"]["joint"]["threshold"], 24000 + index + 5 * j)
        outside_share = len(outside) / len(distinct)
        np.testing.assert_allclose(joint_groups["all"]["expected_auc"],
                                   outside_share * joint_groups["outside"]["expected_auc"] +
                                   (1 - outside_share) * joint_groups["overlap"]["expected_auc"], rtol=0, atol=1e-12)
        stratified = by_type_count(pos_joint, ids["test"], neg_joint, labels.sum(2).ravel(), outside)
        for group in ("outside", "overlap"):
            np.testing.assert_allclose(stratified[group + "_auc"], joint_groups[group]["expected_auc"], atol=1e-12, rtol=0)
        folds.append(dict(fold=index, epoch=previous["epoch"], population_sha256=previous["population_sha256"],
                          split_sha256=contract["split_sha256"], triplets=len(ids["test"]), pairs=len(distinct),
                          multi_type_pairs=int((counts > 1).sum()), unseen_pairs=len(outside),
                          seen_in_train=int(np.isin(distinct, ids["train"]).sum()), val_pos=len(val_pos), val_neg=len(val_neg),
                          validation_threshold=threshold, pair_threshold=pair_threshold,
                          existence=dict(triplet=triple, pair=paired, pair_validation=recalibrated, outside=novel),
                          joint_triplet=previous["pools"]["all_unknown"]["joint"], joint_one_type=joint_groups,
                          by_recorded_type_count=stratified))
    np.testing.assert_array_equal(np.sort(triplets), np.flatnonzero(labels))
    unique, uses = np.unique(pair_folds, return_counts=True)
    np.testing.assert_array_equal(unique, np.flatnonzero(typed))
    np.testing.assert_array_equal(np.sort(unseen), unique[uses == 1])
    assert len(folds) == 5 and np.all(uses <= len(folds))
    ex = {name: mean([{k: f["existence"][name][k] for k in METRICS} for f in folds]) for name in folds[0]["existence"]}
    once = {}
    for group in folds[0]["joint_one_type"]:
        items = [f["joint_one_type"][group] for f in folds]
        once[group] = mean([{k: v[k] for k in ("expected_auc", "simulated_aupr", "expected_draw_f1")} for v in items])
        once[group]["aupr_mc_se"] = float(np.linalg.norm([v["aupr_mc_se"] for v in items]) / len(items))
    stratified = [f["by_recorded_type_count"] for f in folds]
    overlap = dict(common_weight=sum(r["common_weight"] for r in stratified),
                   standardized_auc_gap=float(np.mean([r["standardized_auc_gap"] for r in stratified])),
                   raw_auc_gap=once["overlap"]["expected_auc"] - once["outside"]["expected_auc"])
    write_json(OUT / "native-fit-only-pair-units.json", dict(reference_sha256=digest(ref_path), folds=folds,
               triplets=len(triplets), pair_fold_observations=len(pair_folds), unique_pairs=len(unique),
               cross_fold_pairs=int((uses > 1).sum()), unseen_pairs=len(unseen), existence=ex,
               joint_triplet=mean([f["joint_triplet"] for f in folds]), joint_one_type=once, overlap_comparison=overlap))


if __name__ == "__main__":
    run()
