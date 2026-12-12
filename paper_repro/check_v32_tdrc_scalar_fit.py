"""Match TDRC positive supervision to the HMDD-ordered scalar targets of the five-type port."""
import numpy as np

from check_tdrc_on_r4_fit import fit_tdrc, functional
from check_v32_native_triplet import DATA, OUT, array_hash, inputs, prep
from check_v32_scalar_rank_changes import matched_tdrc
from research_score import binary, digest, mean, read_json, write_json
from summarize_v32_native_triplet import rank_metrics


def evaluate(tensor, fold, pools, fit_pairs):
    val = np.vstack((fold["val"], fold["val_neg"]))
    validation = binary(np.arange(len(val)) < len(fold["val"]), tensor[tuple(val.T)], drop_intermediate=False)
    pos = tensor[tuple(fold["test"].T)]
    seen = fit_pairs[tuple(fold["test"][:, :2].T)]
    output = {}
    for name, draws in pools.items():
        rows = []
        for ids in draws:
            negative = tensor[tuple(ids.T)]
            assert np.isfinite(pos).all() and np.isfinite(negative).all()
            metrics = rank_metrics(pos, negative, validation["threshold"])
            ordered = np.sort(negative)
            credit = (np.searchsorted(ordered, pos, "left") + np.searchsorted(ordered, pos, "right")) / (2 * len(ids))
            np.testing.assert_allclose(credit.mean(), metrics["auc"], rtol=0, atol=1e-12)
            outside = ~fit_pairs[tuple(ids[:, :2].T)]
            assert outside.any()
            unseen_auc = rank_metrics(pos[~seen], negative[outside], validation["threshold"])["auc"]
            rows.append(dict(auc=metrics["auc"], aupr=metrics["aupr"], f1_validation=metrics["f1_validation"],
                             auc_seen_positive=float(credit[seen].mean()), auc_unseen_positive=float(credit[~seen].mean()),
                             auc_both_pairs_outside_fit=unseen_auc))
        output[name] = dict(mean=mean(rows), draws=rows)
    return dict(validation=validation, pools=output)


def run():
    reference = read_json(OUT / "native-triplet-tdrc-order.json")
    baseline = read_json(OUT / "tdrc-r4-fit.json")
    cv = read_json(OUT / "native-triplet-cv.json")
    channels = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])
    with np.load(DATA) as z:
        disease = z["sim_d2"].astype(float)
    rows, tests = [], []
    for i, port in enumerate(cv["folds"]):
        print(f"Fold {i + 1}/5", flush=True)
        _, labels, fold, _, target, native, pairs, _, contract = inputs(i)
        source = read_json(OUT / f"native-triplet-fold{i}.json")
        assert source["fit_target_sha256"] == array_hash(target)
        assert reference["folds"][i]["split_sha256"] == contract["split_sha256"] == source["split_sha256"]
        full = np.zeros_like(labels)
        full[tuple(fold["train"].T)] = True
        scalar = target.numpy()[:, :, None] == channels
        fit_pairs = full.any(2)
        np.testing.assert_array_equal(scalar.sum(2), fit_pairs)
        assert np.all(~scalar | full) and scalar.any((0, 1)).all()
        np.testing.assert_array_equal(functional(fit_pairs, disease), functional(scalar.any(2), disease))
        assert not full[tuple(fold["test"].T)].any() and not full[tuple(fold["val"].T)].any()
        tests.append(np.ravel_multi_index(fold["test"].T, labels.shape))
        pools = {"native_draws": native, "r4_draws": fold["test_negs"]}
        for draws in pools.values():
            assert draws.shape == (10, len(fold["test"]), 3)
            assert not labels[tuple(draws.reshape(-1, 3).T)].any()
        original = matched_tdrc(labels.shape, disease, fold, i)
        reduced, stats, params = fit_tdrc(scalar.astype(float), disease)
        assert stats["converged"] and params == baseline["params"] and np.isfinite(reduced).all()
        full_scores = evaluate(original, fold, pools, fit_pairs)
        scalar_scores = evaluate(reduced, fold, pools, fit_pairs)
        path = OUT / f"native-triplet-fold{i}.npz"
        assert digest(path) == port["scores_sha256"] == source["scores_sha256"]
        with np.load(path) as z:
            np.testing.assert_array_equal(pairs, z["pairs"])
            heads = z["selected"]
        port_tensor = np.full(labels.shape, np.nan, dtype=heads.dtype)
        port_tensor[tuple(pairs.T)] = heads[:, [0]] * heads[:, channels]
        port_scores = evaluate(port_tensor, fold, pools, fit_pairs)
        for name in pools:
            ref_draws = reference["folds"][i]["pools"][name]["draws"]
            np.testing.assert_allclose([r["tdrc"] for r in ref_draws],
                                       [r["auc"] for r in full_scores["pools"][name]["draws"]], rtol=0, atol=1e-12)
            for key in ("auc", "aupr", "f1_validation"):
                np.testing.assert_allclose(port_scores["pools"][name]["mean"][key],
                                           port["metrics"]["selected"][name][key], rtol=0, atol=1e-12)
        rows.append(dict(fold=i, split_sha256=contract["split_sha256"], fit_target_sha256=array_hash(target),
                         scalar_prediction_sha256=array_hash(reduced), scalar_iterations=stats["iterations"],
                         full_type_counts=full.sum((0, 1)).tolist(), scalar_type_counts=scalar.sum((0, 1)).tolist(),
                         multi_type_fit_pairs=int((full.sum(2) > 1).sum()), test=len(fold["test"]),
                         test_at_fit_pairs=int(fit_pairs[tuple(fold["test"][:, :2].T)].sum()),
                         full=full_scores, scalar=scalar_scores, port=port_scores))
    np.testing.assert_array_equal(np.sort(np.concatenate(tests)), np.flatnonzero(labels))
    summary = {}
    for name in pools:
        full, scalar, port = (mean([r[key]["pools"][name]["mean"] for r in rows]) for key in ("full", "scalar", "port"))
        # Weight each subgroup inside its own fold before averaging equally over folds.
        gaps = []
        for row in rows:
            weight = row["test_at_fit_pairs"] / row["test"]
            reduced = row["scalar"]["pools"][name]["mean"]
            model = row["port"]["pools"][name]["mean"]
            gaps.append(dict(seen=weight * (reduced["auc_seen_positive"] - model["auc_seen_positive"]),
                             unseen=(1 - weight) * (reduced["auc_unseen_positive"] - model["auc_unseen_positive"])))
        weighted = mean(gaps)
        np.testing.assert_allclose(sum(weighted.values()), scalar["auc"] - port["auc"], rtol=0, atol=1e-12)
        summary[name] = dict(full=full, scalar=scalar, port=port,
                             scalar_minus_full={k: scalar[k] - v for k, v in full.items()},
                             scalar_minus_port={k: scalar[k] - v for k, v in port.items()},
                             scalar_minus_port_auc_contributions=weighted)
    return dict(types=prep.SOURCE_TYPES, test_triplets=sum(len(ids) for ids in tests), params=params,
                data_sha256=digest(DATA), reference_sha256=digest(OUT / "native-triplet-tdrc-order.json"),
                aggregation="Ten draws per fold, then equal fold weights. F1 threshold fitted on validation per arm.",
                summary=summary, folds=rows)


if __name__ == "__main__":
    write_json(OUT / "tdrc-scalar-fit-comparison.json", run())
