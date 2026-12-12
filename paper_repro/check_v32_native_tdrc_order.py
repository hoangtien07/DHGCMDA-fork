"""Attribute the release-port/TDRC AUC difference on paired v3.2 triplets."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_r4_tdrc_v32_axes import DATA
from check_v32_matched_auc_types import contributions
from check_v32_native_triplet import OUT, inputs, prep
from check_v32_scalar_rank_changes import matched_tdrc
from check_v32_type_scale_auc import calibrated_auc, fit_scales, oracle
from research_score import digest, mean, read_json, write_json


def compare_draws(test, draws, read_scores, scales, val_neg, shape):
    rows, differences, weights = [], [], []
    size = len(test)
    pos = read_scores(test)
    y = np.arange(2 * size) < size
    i, j = (prep.SOURCE_TYPES.index(k) for k in ("tissue", "epigenetics"))
    for ids in draws:
        assert len(ids) == size
        types = np.r_[test[:, 2], ids[:, 2]]
        neg = read_scores(ids)
        row, cells = {}, {}
        for name in pos:
            scores = np.r_[pos[name], neg[name]]
            row[name] = float(roc_auc_score(y, scores))
            if name in ("port", "tdrc", "existence"):
                cells[name] = contributions(pos[name], neg[name], test[:, 2], ids[:, 2])
                np.testing.assert_allclose(cells[name].sum(), row[name], rtol=0, atol=1e-12)
            if name in scales:
                # Exclude validation negatives from both calibrated and uncalibrated comparisons.
                keep = np.r_[np.ones(size, dtype=bool), ~np.isin(np.ravel_multi_index(ids.T, shape), val_neg)]
                row[name + "_clean"] = float(roc_auc_score(y[keep], scores[keep]))
                row[name + "_calibrated_clean"] = calibrated_auc(scales[name], scores[keep], y[keep], types[keep])
            if name == "port":
                strict, weak = oracle(scores, y, types)
                assert weak + 1e-12 >= strict >= row[name] - 1e-12
                row.update(strict_ceiling=float(strict), weak_ceiling=float(weak))
        delta = cells["port"] - cells["tdrc"]
        # Check the tissue-positive / epigenetics-negative cell by explicit pair comparisons.
        for name in ("port", "tdrc"):
            p, n = pos[name][test[:, 2] == i], neg[name][ids[:, 2] == j]
            wins = np.count_nonzero(p[:, None] > n)
            ties = np.count_nonzero(p[:, None] == n)
            credit = wins + 0.5 * ties
            np.testing.assert_allclose(credit / size**2, cells[name][i, j], rtol=0, atol=1e-12)
            row[name + "_tissue_vs_epigenetics_auc"] = credit / (len(p) * len(n))
        row["same_type_delta"] = float(delta.trace())
        row["across_type_delta"] = float(delta.sum() - delta.trace())
        row["same_type_joint_minus_existence"] = float((cells["port"] - cells["existence"]).trace())
        differences.append(delta)
        counts = [np.bincount(t, minlength=len(prep.SOURCE_TYPES)) for t in (test[:, 2], ids[:, 2])]
        weights.append(np.outer(*counts) / size**2)
        rows.append(row)
    return dict(mean=mean(rows), draws=rows, cell_delta=np.mean(differences, axis=0).tolist(),
                cell_weight=np.mean(weights, axis=0).tolist())


def run():
    cv = read_json(OUT / "native-triplet-cv.json")
    reference = read_json(OUT / "tdrc-r4-fit.json")
    with np.load(DATA) as z:
        disease = z["sim_d2"].astype(float)
    folds = []
    for i, port_fold in enumerate(cv["folds"]):
        _, labels, fold, _, _, native, pairs, lookup, contract = inputs(i)
        path = OUT / f"native-triplet-fold{i}.npz"
        assert port_fold["fold"] == i and digest(path) == port_fold["scores_sha256"]
        assert contract["split_sha256"] == reference["folds"][i]["split_archive_sha256"]
        tdrc = matched_tdrc(labels.shape, disease, fold, i)
        with np.load(path) as z:
            np.testing.assert_array_equal(z["pairs"], pairs)
            heads = z["selected"]
        channels = np.asarray([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])

        def read_scores(ids):
            m, d, k = ids.T
            ix = lookup[m, d]
            assert ix.min() >= 0
            existence, kind = heads[ix, 0], heads[ix, channels[k]]
            return dict(port=existence * kind, existence=existence, type_only=kind, tdrc=tdrc[m, d, k])

        val = np.vstack((fold["val"], fold["val_neg"]))
        val_y = np.arange(len(val)) < len(fold["val"])
        val_scores = read_scores(val)
        scales = {k: fit_scales(val_scores[k], val_y, val[:, 2]) for k in ("port", "tdrc")}
        val_neg = np.ravel_multi_index(fold["val_neg"].T, labels.shape)
        assert not np.intersect1d(np.ravel_multi_index(fold["test"].T, labels.shape), np.ravel_multi_index(val.T, labels.shape)).size
        results = {}
        for pool, draws in (("r4_draws", fold["test_negs"]), ("native_draws", native)):
            assert not labels[tuple(draws.reshape(-1, 3).T)].any() and len(draws) == 10
            result = compare_draws(fold["test"], draws, read_scores, scales, val_neg, labels.shape)
            avg = result["mean"]
            np.testing.assert_allclose(avg["port"], port_fold["metrics"]["selected"][pool]["auc"], atol=1e-12, rtol=0)
            if pool == "r4_draws":
                old = reference["folds"][i]["scores"]["tdrc"]["balanced_draw_mean"]["auc"]
                np.testing.assert_allclose(avg["tdrc"], old, atol=1e-12, rtol=0)
            results[pool] = result
        folds.append(dict(fold=i, split_sha256=contract["split_sha256"], checkpoint=port_fold["best_epoch"],
                          scores_sha256=digest(path), pools=results))
    summary = {}
    for pool in folds[0]["pools"]:
        results = [f["pools"][pool] for f in folds]
        values = mean([r["mean"] for r in results])
        delta = np.mean([r["cell_delta"] for r in results], axis=0)
        np.testing.assert_allclose(delta.sum(), values["port"] - values["tdrc"], atol=1e-12, rtol=0)
        summary[pool] = dict(mean=values, cell_delta=delta.tolist(),
                             cell_weight=np.mean([r["cell_weight"] for r in results], axis=0).tolist())
    return dict(types=prep.SOURCE_TYPES, axes="positive type by negative type; weighted contributions to port minus TDRC",
                tdrc_score_archive_sha256=reference["score_archive_sha256"], summary=summary, folds=folds)


if __name__ == "__main__":
    write_json(OUT / "native-triplet-tdrc-order.json", run())
