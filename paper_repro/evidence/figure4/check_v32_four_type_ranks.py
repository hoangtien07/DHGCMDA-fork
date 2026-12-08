"""Test recorded-type discrimination among miRNAs from the same disease and held-out fold."""
import json

import numpy as np
from sklearn.metrics import roc_auc_score

from check_v32_prediction_mix import OUT, R4


def compare(truth, scores, diseases):
    # One row for each disease with at least one recorded and one unrecorded ID for this type.
    groups = []
    for d in np.unique(diseases):
        mask = diseases == d
        positive, negative = scores[mask & truth], scores[mask & ~truth]
        if not len(positive) or not len(negative):
            continue
        differences = positive[:, None] - negative
        wins, ties = int((differences > 0).sum()), int((differences == 0).sum())
        groups.append((len(positive), len(negative), (wins + .5*ties)/differences.size, ties))
    pos, neg, auc, ties = np.asarray(groups).T
    return {"groups":len(groups), "recorded_ids":int(pos.sum()), "other_ids":int(neg.sum()),
            "comparisons":int(pos @ neg), "ties":int(ties.sum()),
            "disease_mean":float(auc.mean()), "positive_mean":float(np.average(auc, weights=pos)),
            "comparison_mean":float(np.average(auc, weights=pos*neg)),
            "unmatched_auc":float(roc_auc_score(truth, scores))}


def main():
    dest = OUT/"four-type-fit"
    with np.load(R4/"data/v3.2_ref_MDAv3.2-3.npz") as src:
        assert src["type_names"].tolist()[-1] == "tissue"
        names, labels = src["type_names"][:4].tolist(), src["Y"][:, :, :4] > 0
    folds, all_ids = [], []
    for f in range(5):
        with np.load(dest/f"fold{f}-none.npz") as a, np.load(dest/f"fold{f}-no_dv.npz") as b:
            for key in ("test", "train", "val", "truth"):
                np.testing.assert_array_equal(a[key], b[key])
            ids, train, truth = a["test"], a["train"], a["truth"]
            all_ids.append(ids)
            np.testing.assert_array_equal(truth, labels[tuple(ids.T)])
            # Simple control uses the training prevalence of each type for this miRNA.
            # A miRNA absent from fit receives the training-wide prevalence.
            train_y = labels[tuple(train.T)]
            size = np.bincount(train[:, 0], minlength=labels.shape[0])
            sums = np.zeros((len(size), len(names)))
            np.add.at(sums, train[:, 0], train_y)
            rates = np.tile(train_y.mean(0), (len(size), 1))
            np.divide(sums, size[:, None], out=rates, where=size[:, None]>0)
            models = {"full":a["probabilities"], "no_dv":b["probabilities"], "mirna_fit":rates[ids[:,0]]}
            fold = {model:{name:compare(truth[:,k], scores[:,k], ids[:,1]) for k,name in enumerate(names)}
                    for model,scores in models.items()}
            fold["mirna_fallback_ids"] = int((size[ids[:,0]] == 0).sum())
            folds.append(fold)
    ids = np.concatenate(all_ids)
    assert len(ids) == 6342
    np.testing.assert_array_equal(np.unique(ids, axis=0), np.argwhere(labels.any(2)))
    means = {}
    for model in models:
        means[model] = {name:{key:float(np.mean([fold[model][name][key] for fold in folds]))
                              for key in ("disease_mean", "positive_mean", "comparison_mean", "unmatched_auc")}
                        for name in names}
    report = {"folds":folds, "five_fold_mean":means}
    (dest/"within-disease-ranks.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
