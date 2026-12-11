"""Refit the fixed TDRC baseline on the positive training triples of each R4 fold."""
import contextlib
import os
from types import SimpleNamespace

import numpy as np
from sklearn.metrics import f1_score

from check_r4_tdrc_candidate_axes import populations
from check_r4_tdrc_paired_auc import auc
from check_table4_test_draw_mask import sample_pairs
from check_tdrc_table4_v20 import ARCHIVE, functional, predict_with_iteration_stats
from figure4b_v20_population import DATA, HISTORY, OUT
from research_score import binary, digest, mean, read_json, write_json


def fit_tdrc(train_y, disease):
    func = functional(train_y.any(2), disease)
    with open(os.devnull, "w") as sink, contextlib.redirect_stdout(sink):
        return predict_with_iteration_stats(train_y, np.asmatrix(disease), func, 500)


def run(data_path=DATA, history=HISTORY, out=OUT, load_populations=populations, baseline=ARCHIVE):
    axes = read_json(out / "r4-tdrc-candidate-axes.json")
    assert axes["dataset_sha256"] == digest(data_path)
    with np.load(data_path) as z:
        labels, disease = z["Y"].astype(bool), z["sim_d2"].astype(float)
    shared, eligible, groups, _ = load_populations(labels)
    args = SimpleNamespace(**read_json(history)["args"])
    standard = read_json(baseline)["tdrc_params"]
    rows, saved = [], {}
    for fold, ref in enumerate(axes["folds"]):
        print(f"fold {fold + 1}/5", flush=True)
        archive = out / f"r4-fold{fold}-seed1234.npz"
        meta = read_json(archive.with_suffix(".json"))
        path = out / f"r4-fold{fold}-population.npy"
        assert digest(path) == ref["tensor_sha256"] and digest(archive) == ref["archive_sha256"]
        r4 = np.load(path)
        with np.load(archive) as z:
            train, val, test = z["train"], z["val"], z["test"]
            validation = np.vstack((val, z["val_neg"]))
            draws = z["test_negs"]
            _, fit_neg = sample_pairs(z, labels.shape[:2], args)
        ids = np.vstack([train, val, test])
        assert len(np.unique(ids, axis=0)) == len(ids) == labels.sum() and labels[tuple(ids.T)].all()
        train_y = np.zeros(labels.shape)
        train_y[tuple(train.T)] = 1
        assert not train_y[tuple(val.T)].any() and not train_y[tuple(test.T)].any()
        tdrc, stats, params = fit_tdrc(train_y, disease)
        assert params == standard and stats["converged"] and np.isfinite(tdrc).all()
        protected = np.ones(labels.shape[:2], dtype=bool)
        protected[tuple(fit_neg.T)] = False
        fit = train_y.any(2)
        seen = fit.any(1)[:, None, None] & fit.any(0)[None, :, None]
        subset = shared[tuple(test.T)]
        assert int(subset.sum()) == ref["positives_shared"]
        assert protected[tuple(draws.reshape(-1,3)[:,:2].T)].all()
        assert not labels[tuple(draws.reshape(-1,3).T)].any()
        val_y = np.repeat([True, False], len(val))
        y = np.repeat([True, False], len(test))
        scores = {}
        for model, tensor in (("r4", r4), ("tdrc", tdrc)):
            val_scores = tensor[tuple(validation.T)]
            threshold = binary(val_y, val_scores, drop_intermediate=False)["threshold"]
            pos_scores = tensor[tuple(test.T)]
            neg_scores = tensor[tuple(draws.transpose(2,0,1))]
            draw_metrics = []
            for i, neg in enumerate(neg_scores):
                points = np.r_[pos_scores, neg]
                b = binary(y, points)
                metrics = dict(aupr=b["aupr"], auc=b["auc"], f1_val_threshold=float(f1_score(y, points >= threshold)))
                if model == "r4":
                    assert threshold == meta["val_threshold"]
                    for k,v in metrics.items():
                        np.testing.assert_allclose(v, meta["test_draws"][i+1][k], atol=1e-12, rtol=0)
                draw_metrics.append(metrics)
            if model == "tdrc":
                for k, values in (("val", val_scores), ("pos", pos_scores), ("neg", neg_scores)):
                    saved[f"fold{fold}_{k}"] = values
            common_neg = groups[True, True] & protected[:,:,None]
            ranked = {name: auc(pos_scores[subset], tensor[mask]) for name, mask in (
                ("full_protected", eligible & protected[:,:,None]), ("common_protected", common_neg),
                ("common_protected_seen", common_neg & seen))}
            scores[model] = dict(threshold=threshold, balanced_draw_mean=mean(draw_metrics), population_auc=ranked)
        np.testing.assert_allclose(scores["r4"]["population_auc"]["common_protected"],
                                   ref["pools"]["exclude_fit_neg_pairs"]["groups"]["mi1_dis1"]["auc"], atol=1e-12, rtol=0)
        rows.append(dict(fold=fold, scores=scores, iterations=stats["iterations"], train=len(train),
                         val=len(val), test=len(test), split_archive_sha256=ref["archive_sha256"],
                         common_test=int(subset.sum()), draw_entries_positive_only_in_tdrc=int(
                             (~eligible[tuple(draws.reshape(-1,3).T)]).sum())))
    path = out / "tdrc-r4-fit-scores.npz"
    np.savez_compressed(path, **saved)
    averages = {model: {key: mean([r["scores"][model][key] for r in rows])
                        for key in ("balanced_draw_mean", "population_auc")} for model in ("r4","tdrc")}
    return dict(input_sha256=digest(data_path), params=standard, score_archive_sha256=digest(path),
                score_order="R4 fold archive val then val_neg; test; test_negs, in their saved ID order",
                scoring="equal fold weight; ten balanced draws per fold; each model's threshold selected on validation",
                means=averages, folds=rows)


if __name__ == "__main__":
    write_json(OUT / "tdrc-r4-fit.json", run())
