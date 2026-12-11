"""Decompose the matched v3.2 balanced-draw AUC by positive and negative type."""
import numpy as np
from sklearn.metrics import auc, f1_score, precision_recall_curve, roc_auc_score

from check_r4_negative_population import auc_credit
from check_r4_tdrc_v32_axes import OUT, SOURCE_TYPES
from research_score import digest, read_json, write_json


def contributions(pos, neg, pos_types, neg_types):
    # Each entry is its share of the pooled AUC, including its sampling weight.
    result = np.zeros((len(SOURCE_TYPES), len(SOURCE_TYPES)))
    for i in range(len(SOURCE_TYPES)):
        a = pos[pos_types == i]
        for j in range(len(SOURCE_TYPES)):
            b = neg[neg_types == j]
            if len(a) and len(b):
                result[i, j] = auc_credit(a, b).sum() * len(a) / (len(pos) * len(neg))
    return result


def run():
    ref = read_json(OUT / "tdrc-r4-fit.json")
    path = OUT / "tdrc-r4-fit-scores.npz"
    assert digest(path) == ref["score_archive_sha256"]
    rows = []
    with np.load(path) as saved:
        for row in ref["folds"]:
            fold = row["fold"]
            split = OUT / f"r4-fold{fold}-seed1234.npz"
            assert digest(split) == row["split_archive_sha256"]
            with np.load(split) as z:
                test, draws = z["test"], z["test_negs"]
            tensor = np.load(OUT / f"r4-fold{fold}-population.npy")
            pos = tensor[tuple(test.T)]
            a = saved[f"fold{fold}_pos"]
            val = saved[f"fold{fold}_val"]
            threshold = row["scores"]["tdrc"]["threshold"]
            val_y = np.repeat([1, 0], row["val"])
            p, r, _ = precision_recall_curve(val_y, val)
            np.testing.assert_allclose(f1_score(val_y, val >= threshold),
                                       np.max(2*p*r / np.maximum(p+r, 1e-15)), atol=1e-12, rtol=0)
            y = np.repeat([1, 0], len(test))
            metrics, differences = [], []
            for ids, b in zip(draws, saved[f"fold{fold}_neg"], strict=True):
                tdrc_scores = np.r_[a,b]
                p, r, _ = precision_recall_curve(y, tdrc_scores)
                metrics.append([auc(r,p), roc_auc_score(y, tdrc_scores), f1_score(y, tdrc_scores >= threshold)])
                cells = contributions(a, b, test[:,2], ids[:,2])
                np.testing.assert_allclose(cells.sum(), metrics[-1][1], atol=1e-12, rtol=0)
                neg = tensor[tuple(ids.T)]
                r4 = contributions(pos, neg, test[:,2], ids[:,2])
                np.testing.assert_allclose(r4.sum(), roc_auc_score(y, np.r_[pos,neg]), atol=1e-12, rtol=0)
                differences.append(r4 - cells)
            keys = ("aupr","auc","f1_val_threshold")
            expected = row["scores"]["tdrc"]["balanced_draw_mean"]
            np.testing.assert_allclose(np.mean(metrics,axis=0), [expected[k] for k in keys], atol=1e-12, rtol=0)
            rows.append(np.mean(differences,axis=0))
    matrix = np.mean(rows, axis=0)
    expected = ref["means"]["r4"]["balanced_draw_mean"]["auc"] - ref["means"]["tdrc"]["balanced_draw_mean"]["auc"]
    np.testing.assert_allclose(matrix.sum(), expected, atol=1e-12, rtol=0)
    return dict(types=list(SOURCE_TYPES), axes="positive type in rows, negative type in columns",
                measure="weighted contribution to R4 minus TDRC AUC, equal weight per draw and fold",
                differences_by_fold=np.asarray(rows).tolist(), mean=matrix.tolist(), total=float(matrix.sum()),
                within_type=float(matrix.trace()), across_types=float(matrix.sum()-matrix.trace()))


if __name__ == "__main__":
    write_json(OUT / "matched-auc-by-type.json", run())
