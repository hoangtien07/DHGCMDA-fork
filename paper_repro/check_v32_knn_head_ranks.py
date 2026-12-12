"""Compare existence-only and joint ranks on the same unseen-pair triplets."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_v32_hgt_cadence import load_run
from check_v32_matched_auc_types import contributions
from check_v32_native_triplet import OUT, array_hash, inputs, prep
from check_v32_scalar_rank_changes import pair_credit
from research_score import digest, mean, read_json, write_json


def transitions(pos, neg, pt, nt):
    # Each table records old (existence) versus new (joint) loss, tie and win.
    tables = np.zeros((2, 3, 3), dtype=np.int64)
    for k in np.unique(pt):
        p = pt == k
        old = pair_credit(pos[0][p], neg[0])
        new = pair_credit(pos[1][p], neg[1])
        codes = 3 * old + new
        for i, mask in enumerate((nt == k, nt != k)):
            tables[i] += np.bincount(codes[:, mask].ravel(), minlength=9).reshape(3, 3)
    n = len(pt) * len(nt)
    assert tables.sum() == n
    metrics = {}
    for key, table in zip(("same", "cross", "all"), (*tables, tables.sum(axis=0)), strict=True):
        old_auc = (table.sum(axis=1) @ np.arange(3)) / (2 * n)
        new_auc = (table.sum(axis=0) @ np.arange(3)) / (2 * n)
        metrics[key + "_change"] = new_auc - old_auc
        if key == "all":
            metrics.update(existence_auc=old_auc, joint_auc=new_auc,
                           improved_fraction=np.triu(table, 1).sum() / n,
                           worsened_fraction=np.tril(table, -1).sum() / n)
    truth = np.arange(len(pt) + len(nt)) < len(pt)
    for k, p, neg_scores in zip(("existence_auc", "joint_auc"), pos, neg, strict=True):
        np.testing.assert_allclose(metrics[k], roc_auc_score(truth, np.r_[p, neg_scores]), rtol=0, atol=1e-12)
    np.testing.assert_allclose(metrics["same_change"] + metrics["cross_change"], metrics["all_change"],
                               rtol=0, atol=1e-12)
    return metrics


def fixed_type_control(heads, channels, lookup, test, neg, factors):
    def values(ids):
        m, d, k = ids.T
        ix = lookup[m, d]
        assert (ix >= 0).all()
        existence = heads[ix, 0]
        return existence, existence * factors[k], existence * heads[ix, channels[k]]

    matrices = [contributions(p, n, test[:, 2], neg[:, 2])
                for p, n in zip(values(test), values(neg), strict=True)]
    existence, fixed, joint = matrices
    # With positive constants, same-type rankings can change only via floating-point ties.
    return dict(existence_auc=existence.sum(), fixed_auc=fixed.sum(), joint_auc=joint.sum(),
                fixed_minus_existence_same=(fixed - existence).trace(),
                fixed_minus_existence_cross=(fixed - existence).sum() - (fixed - existence).trace(),
                joint_minus_fixed_same=(joint - fixed).trace(),
                joint_minus_fixed_cross=(joint - fixed).sum() - (joint - fixed).trace())


def run():
    source = OUT / "native-knn-pair-history.json"
    previous = read_json(source)
    type_path = OUT / "unseen-scalar-type-auc.json"
    assert digest(type_path) == previous["type_reference_sha256"]
    tdrc = read_json(type_path)
    assert tdrc["types"] == list(prep.SOURCE_TYPES)
    channels = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])
    rows, outside = [], []
    for i, ref in enumerate(previous["folds"]):
        _, labels, fold, _, target, native, pairs, lookup, contract = inputs(i)
        meta, scores = load_run(f"native-knn-five-fold{i}")
        stats = tdrc["folds"][i]
        assert i == ref["fold"] == stats["fold"]
        assert stats["split_sha256"] == ref["split_sha256"] == meta["split_sha256"] == contract["split_sha256"]
        assert ref["scores_sha256"]["periodic"] == meta["scores_sha256"]
        assert meta["fit_target_sha256"] == array_hash(target) and meta["native_sha256"] == contract["native_sha256"]
        assert meta["release_channels"] == list(prep.RELEASE_TYPES) and meta["source_channels"] == list(prep.SOURCE_TYPES)
        np.testing.assert_array_equal(scores["pairs"], pairs)
        seen = target.numpy() > 0
        test = fold["test"][~seen[tuple(fold["test"][:, :2].T)]]
        assert len(test) == ref["unseen"] == stats["positives"] and labels[tuple(test.T)].all()
        outside.append(np.ravel_multi_index(test.T, labels.shape))
        val_pairs = np.unique(np.vstack((fold["val"], fold["val_neg"]))[:, :2], axis=0)
        val_pairs = val_pairs[~seen[tuple(val_pairs.T)]]
        val_used = np.zeros_like(seen)
        val_used[tuple(val_pairs.T)] = True
        val_ix = lookup[tuple(val_pairs.T)]
        assert len(val_ix) and (val_ix >= 0).all()
        filtered_test = test[~val_used[tuple(test[:, :2].T)]]
        epochs, controls = {}, {}
        for epoch in ("epoch10", "epoch30"):
            heads = scores[epoch]
            factors = heads[val_ix][:, channels].mean(axis=0, dtype=np.float64)
            assert (factors > 0).all()
            np.testing.assert_allclose(factors.sum(), 1, rtol=0, atol=1e-6)
            control = dict(validation_pairs=len(val_ix), test_positives=len(filtered_test),
                           mean_type_probability=factors.tolist(), pools={})

            def points(ids):
                m, d, k = ids.T
                ix = lookup[m, d]
                assert (ix >= 0).all()
                existence = heads[ix, 0]
                return existence, existence * heads[ix, channels[k]]

            pos = points(test)
            pools = {}
            for name, draws in (("native_draws", native), ("r4_draws", fold["test_negs"])):
                results, filtered = [], []
                for ids, saved in zip(draws, stats["pools"][name]["draws"], strict=True):
                    neg = ids[~seen[tuple(ids[:, :2].T)]]
                    assert len(neg) == saved["negatives"] and not labels[tuple(neg.T)].any()
                    row = transitions(pos, points(neg), test[:, 2], neg[:, 2])
                    row["tdrc_minus_existence"] = saved["scalar"] - row["existence_auc"]
                    row["tdrc_minus_joint"] = saved["scalar"] - row["joint_auc"]
                    results.append(row)
                    filtered_neg = neg[~val_used[tuple(neg[:, :2].T)]]
                    assert (len(filtered_test), len(filtered_neg)) == (saved["clean_positives"], saved["clean_negatives"])
                    filtered.append(fixed_type_control(heads, channels, lookup, filtered_test, filtered_neg, factors))
                pooled = mean(results)
                expected = ref["epochs"][epoch][name]
                for key, value in (("joint_auc", expected["periodic"]["auc_both_pairs_outside_fit"]),
                                   ("tdrc_minus_joint", expected["scalar_minus_periodic"]["both_unseen_gap"])):
                    np.testing.assert_allclose(pooled[key], value, rtol=0, atol=1e-12)
                pools[name] = pooled
                control["pools"][name] = mean(filtered)
            epochs[epoch] = pools
            controls[epoch] = control
        rows.append(dict(fold=i, positives=len(test), scores_sha256=meta["scores_sha256"],
                         epochs=epochs, fixed_type_control=controls))
    assert len(np.unique(np.concatenate(outside))) == sum(map(len, outside)) == previous["unseen"]
    summary = {e: {p: mean([r["epochs"][e][p] for r in rows]) for p in pools} for e, pools in rows[0]["epochs"].items()}
    fixed_summary = {e: {p: mean([r["fixed_type_control"][e]["pools"][p] for r in rows]) for p in pools}
                     for e, pools in rows[0]["epochs"].items()}
    return dict(reference_sha256=digest(source), positives=previous["unseen"], folds=rows, summary=summary,
                fixed_type_control=fixed_summary, types=list(prep.SOURCE_TYPES),
                aggregation="Equal weight per draw then per fold. Changes are joint minus existence. "
                            "Same/cross contributions use all positive-negative comparisons as denominator. "
                            "Improved/worsened fractions count changes including to or from ties; ties earn half credit.")


if __name__ == "__main__":
    write_json(OUT / "native-knn-unseen-head-ranks.json", run())
