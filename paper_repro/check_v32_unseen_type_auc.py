"""Break down the matched scalar-label AUC gap on pairs outside positive training support."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_tdrc_on_r4_fit import fit_tdrc
from check_v32_matched_auc_types import contributions
from check_v32_native_triplet import DATA, OUT, array_hash, inputs, prep, sample_pairs
from check_v32_type_scale_auc import calibrated_auc, fit_scales
from research_score import digest, mean, read_json, write_json


def decompose(test, neg, read_scores, verify_diagonal):
    pt, nt = test[:, 2], neg[:, 2]
    counts = np.outer(np.bincount(pt, minlength=5), np.bincount(nt, minlength=5))
    assert counts.min() > 0 and counts.sum() == len(test) * len(neg)
    weight = counts / counts.sum()
    pos_scores, neg_scores = read_scores(test), read_scores(neg)
    y = np.arange(len(test) + len(neg)) < len(test)
    cells = {}
    row = dict(same_weight=float(weight.trace()), negatives=len(neg))
    for model in pos_scores:
        pos, negative = pos_scores[model], neg_scores[model]
        cell = contributions(pos, negative, pt, nt)
        auc = roc_auc_score(y, np.r_[pos, negative])
        np.testing.assert_allclose(cell.sum(), auc, atol=1e-12, rtol=0)
        row[model] = float(auc)
        row[model + "_same"] = float(cell.trace() / weight.trace())
        row[model + "_macro_same"] = float(np.mean(np.diag(cell) / np.diag(weight)))
        row[model + "_cross"] = float((auc - cell.trace()) / (1 - weight.trace()))
        if verify_diagonal:
            for k in range(len(counts)):
                a, b = pos[pt == k, None], negative[None, nt == k]
                observed = (np.count_nonzero(a > b) + 0.5 * np.count_nonzero(a == b)) / counts[k, k]
                np.testing.assert_allclose(observed, cell[k, k] / weight[k, k], rtol=0, atol=1e-12)
        cells[model] = cell
    delta = cells["scalar"] - cells["port"]
    row["same_contribution"] = float(delta.trace())
    row["cross_contribution"] = float(delta.sum() - delta.trace())
    return row, dict(weight=weight, gap_contribution=delta, conditional_gap=delta / weight)


def summarize(rows, matrices):
    result = mean(rows)
    gap = result["scalar"] - result["port"]
    np.testing.assert_allclose(result["same_contribution"] + result["cross_contribution"], gap, atol=1e-12, rtol=0)
    return dict(mean=result, **{k: np.mean([m[k] for m in matrices], axis=0).tolist() for k in matrices[0]})


def run():
    path = OUT / "tdrc-scalar-fit-comparison.json"
    reference = read_json(path)
    channels = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])
    assert list(prep.SOURCE_TYPES) == reference["types"]
    assert digest(DATA) == reference["data_sha256"]
    with np.load(DATA) as z:
        disease = z["sim_d2"].astype(float)
    folds = []
    for i, ref in enumerate(reference["folds"]):
        args, labels, fold, _, target, native, pairs, lookup, contract = inputs(i)
        assert i == ref["fold"] and contract["split_sha256"] == ref["split_sha256"]
        assert array_hash(target) == ref["fit_target_sha256"]
        scalar = target.numpy()[:, :, None] == channels
        tdrc, stats, params = fit_tdrc(scalar.astype(float), disease)
        assert params == reference["params"] and stats["converged"]
        assert array_hash(tdrc) == ref["scalar_prediction_sha256"]
        port_path = OUT / f"native-triplet-fold{i}.npz"
        port_meta = read_json(port_path.with_suffix(".json"))
        assert digest(port_path) == port_meta["scores_sha256"]
        with np.load(port_path) as z:
            np.testing.assert_array_equal(z["pairs"], pairs)
            heads = z["selected"]

        def read_scores(ids):
            m, d, k = ids.T
            ix = lookup[m, d]
            assert ix.min() >= 0
            return dict(scalar=tdrc[m, d, k], port=heads[ix, 0] * heads[ix, channels[k]], existence=heads[ix, 0])

        fit_pairs = scalar.any(2)
        _, neg_train = sample_pairs(fold, fit_pairs.shape, args)
        assert array_hash(neg_train) == port_meta["fit_negative_ids"]
        fit_negative = np.zeros_like(fit_pairs)
        fit_negative[tuple(neg_train.T)] = True
        test = fold["test"][~fit_pairs[tuple(fold["test"][:, :2].T)]]
        assert len(test) == ref["test"] - ref["test_at_fit_pairs"] and labels[tuple(test.T)].all()
        assert not fit_negative[tuple(test[:, :2].T)].any()
        val = np.vstack((fold["val"], fold["val_neg"]))
        val_truth = np.arange(len(val)) < len(fold["val"])
        outside = ~fit_pairs[tuple(val[:, :2].T)]
        val, val_truth = val[outside], val_truth[outside]
        assert all(len(np.unique(val[val_truth == y, 2])) == 5 for y in (False, True))
        val_pairs = np.zeros_like(fit_pairs)
        val_pairs[tuple(val[:, :2].T)] = True
        scales = {k: fit_scales(v, val_truth, val[:, 2]) for k, v in read_scores(val).items() if k != "existence"}
        clean_pos = test[~val_pairs[tuple(test[:, :2].T)]]
        pools = {}
        for name, draws in (("native_draws", native), ("r4_draws", fold["test_negs"]), ("native_no_fit_neg", native)):
            rows, matrices = [], []
            for j, neg in enumerate(draws):
                neg = neg[~fit_pairs[tuple(neg[:, :2].T)]]
                used = fit_negative[tuple(neg[:, :2].T)]
                if name == "r4_draws":
                    assert not used.any()
                if name == "native_no_fit_neg":
                    neg = neg[~used]
                assert len(neg) and not labels[tuple(neg.T)].any()
                row, matrix = decompose(test, neg, read_scores, verify_diagonal=(j == 0))
                clean_neg = neg[~val_pairs[tuple(neg[:, :2].T)]]
                clean = np.vstack((clean_pos, clean_neg))
                truth = np.arange(len(clean)) < len(clean_pos)
                row["clean_positives"], row["clean_negatives"] = len(clean_pos), len(clean_neg)
                for model, scores in read_scores(clean).items():
                    if model in scales:
                        row[model + "_clean"] = float(roc_auc_score(truth, scores))
                        row[model + "_calibrated"] = calibrated_auc(scales[model], scores, truth, clean[:, 2])
                if name != "native_no_fit_neg":
                    for model in ("scalar", "port"):
                        old = ref[model]["pools"][name]["draws"][j]["auc_both_pairs_outside_fit"]
                        np.testing.assert_allclose(row[model], old, atol=1e-12, rtol=0)
                rows.append(row)
                matrices.append(matrix)
            pools[name] = dict(**summarize(rows, matrices), draws=rows)
        folds.append(dict(fold=i, positives=len(test), split_sha256=ref["split_sha256"], pools=pools))
    summary = {name: summarize([f["pools"][name]["mean"] for f in folds],
                               [{key: f["pools"][name][key] for key in ("weight", "gap_contribution", "conditional_gap")}
                                for f in folds]) for name in pools}
    return dict(types=prep.SOURCE_TYPES, reference_sha256=digest(path), folds=folds, summary=summary,
                axes="positive type (row) by negative type (column); gap is scalar TDRC minus DHGCMDA",
                aggregation="Equal draw weights within fold, equal weights over folds; same/cross AUC conditional on type match.")


if __name__ == "__main__":
    write_json(OUT / "unseen-scalar-type-auc.json", run())
