"""Measure within-disease ranking for held-out tissue triplets on the locked draws."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_tdrc_on_r4_fit import fit_tdrc
from check_v32_native_triplet import DATA, OUT, array_hash, inputs, prep, sample_pairs
from research_score import digest, mean, read_json, write_json


def measure(pos, neg, score):
    shared = np.intersect1d(pos[:, 1], neg[:, 1])
    same = pos[:, None, 1] == neg[None, :, 1]
    assert 0 < same.sum() < same.size
    row = dict(positives=len(pos), negatives=len(neg), eligible_positives=int(same.any(1).sum()),
               eligible_diseases=len(shared), positive_diseases=len(np.unique(pos[:, 1])),
               same_comparisons=int(same.sum()), all_comparisons=same.size, same_weight=float(same.mean()))
    p, n = score(pos), score(neg)
    details = {int(d): dict(pos=int((pos[:, 1] == d).sum()), neg=int((neg[:, 1] == d).sum())) for d in shared}
    for name in p:
        credits = (p[name][:, None] > n[name]).astype(float) + 0.5 * (p[name][:, None] == n[name])
        for d, item in details.items():
            item[name] = float(credits[np.ix_(pos[:, 1] == d, neg[:, 1] == d)].mean())
        row[name + "_all"] = float(credits.mean())
        row[name + "_same"] = float(credits[same].mean())
        row[name + "_cross"] = float(credits[~same].mean())
        row[name + "_macro"] = float(np.mean([item[name] for item in details.values()]))
        truth = np.arange(len(pos) + len(neg)) < len(pos)
        np.testing.assert_allclose(credits.mean(), roc_auc_score(truth, np.r_[p[name], n[name]]), atol=1e-12, rtol=0)
    row["same_contribution"] = row["same_weight"] * (row["tdrc_same"] - row["port_same"])
    row["cross_contribution"] = (1 - row["same_weight"]) * (row["tdrc_cross"] - row["port_cross"])
    np.testing.assert_allclose(row["same_contribution"] + row["cross_contribution"],
                               row["tdrc_all"] - row["port_all"], atol=1e-12, rtol=0)
    return row, details


def disease_sensitivity(items, disease_ids):
    # Resample each disease ID as one cluster across all folds, keeping paired predictions together.
    index = {d: j for j, d in enumerate(sorted(set(disease_ids)))}
    support = np.zeros((len(index), len(items)))
    delta = np.zeros_like(support)
    for i, item in enumerate(items):
        for d, record in item["union_by_disease"].items():
            support[index[d], i] = record["pos"] * record["neg"]
            delta[index[d], i] = record["tdrc"] - record["port"]
    rng = np.random.default_rng(1234)
    counts = rng.multinomial(len(index), np.full(len(index), 1 / len(index)), size=5000)
    results = {}
    for key, weight in (("same", support), ("macro", (support > 0).astype(float))):
        observed = ((weight * delta).sum(0) / weight.sum(0)).mean()
        expected = np.mean([x["union"]["tdrc_" + key] - x["union"]["port_" + key] for x in items])
        np.testing.assert_allclose(observed, expected, atol=1e-12, rtol=0)
        denom = counts @ weight
        assert denom.min() > 0
        effects = ((counts @ (weight * delta)) / denom).mean(1)
        results[key] = dict(delta=float(observed), percentile_95=np.quantile(effects, [.025, .975]).tolist())
    return results


def run():
    ref_path = OUT / "unseen-scalar-type-auc.json"
    ref = read_json(ref_path)
    scalar_path = OUT / "tdrc-scalar-fit-comparison.json"
    previous = read_json(scalar_path)
    assert digest(scalar_path) == ref["reference_sha256"] and digest(DATA) == previous["data_sha256"]
    tissue = prep.SOURCE_TYPES.index("tissue")
    channels = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])
    with np.load(DATA) as z:
        disease = z["sim_d2"].astype(float)
    folds, positive_ids, disease_ids = [], [], []
    for i, old in enumerate(previous["folds"]):
        args, labels, fold, _, target, native, pairs, lookup, contract = inputs(i)
        assert old["fold"] == i and old["split_sha256"] == contract["split_sha256"] == ref["folds"][i]["split_sha256"]
        assert array_hash(target) == old["fit_target_sha256"]
        tdrc, stats, params = fit_tdrc((target.numpy()[:, :, None] == channels).astype(float), disease)
        assert stats["converged"] and params == previous["params"] and array_hash(tdrc) == old["scalar_prediction_sha256"]
        path = OUT / f"native-triplet-fold{i}.npz"
        meta = read_json(path.with_suffix(".json"))
        assert digest(path) == meta["scores_sha256"]
        with np.load(path) as z:
            np.testing.assert_array_equal(pairs, z["pairs"])
            heads = z["selected"]
        fit = target.numpy() > 0
        _, neg_train = sample_pairs(fold, fit.shape, args)
        assert array_hash(neg_train) == meta["fit_negative_ids"]
        fit_neg = np.zeros_like(fit)
        fit_neg[tuple(neg_train.T)] = True

        def subset(ids):
            return ids[(ids[:, 2] == tissue) & ~fit[tuple(ids[:, :2].T)]]

        def score(ids):
            m, d, k = ids.T
            idx = lookup[m, d]
            assert idx.min() >= 0
            return dict(tdrc=tdrc[m, d, k], port=heads[idx, 0] * heads[idx, channels[tissue]])

        pos = subset(fold["test"])
        assert labels[tuple(pos.T)].all() and not fit_neg[tuple(pos[:, :2].T)].any()
        positive_ids.extend(np.ravel_multi_index(pos.T, labels.shape).tolist())
        disease_ids.extend(pos[:, 1].tolist())
        pools = {}
        for pool, draws in (("native_draws", native), ("r4_draws", fold["test_negs"]), ("native_no_fit_neg", native)):
            rows, negatives = [], []
            for ids in draws:
                neg = subset(ids)
                if pool == "native_no_fit_neg":
                    neg = neg[~fit_neg[tuple(neg[:, :2].T)]]
                if pool != "native_draws":
                    assert not fit_neg[tuple(neg[:, :2].T)].any()
                assert not labels[tuple(neg.T)].any()
                row, _ = measure(pos, neg, score)
                rows.append(row)
                negatives.append(neg)
            average = mean(rows)
            np.testing.assert_allclose(average["tdrc_all"] - average["port_all"],
                                       ref["folds"][i]["pools"][pool]["conditional_gap"][tissue][tissue], rtol=0, atol=1e-12)
            union, by_disease = measure(pos, np.unique(np.vstack(negatives), axis=0), score)
            pools[pool] = dict(mean=average, draws=rows, union=union, union_by_disease=by_disease)
        folds.append(dict(fold=i, split_sha256=contract["split_sha256"], pools=pools))
    assert len(set(positive_ids)) == len(positive_ids)
    summary = {}
    for pool in pools:
        items = [f["pools"][pool] for f in folds]
        covered = set().union(*(x["union_by_disease"].keys() for x in items))
        summary[pool] = dict(mean=mean([x["mean"] for x in items]), union_fold_mean=mean([x["union"] for x in items]),
                             union_bootstrap_by_disease=disease_sensitivity(items, disease_ids),
                             union_eligible_diseases=len(covered), union_eligible_positives=sum(x["union"]["eligible_positives"] for x in items))
    return dict(reference_sha256=digest(ref_path), positives=len(positive_ids), diseases=len(set(disease_ids)),
                aggregation="Mean over draws then folds. Same-disease AUC weights by comparisons; macro by eligible diseases. "
                            "Union deduplicates negatives over draws inside each fold.", summary=summary, folds=folds)


if __name__ == "__main__":
    write_json(OUT / "unseen-tissue-by-disease.json", run())
