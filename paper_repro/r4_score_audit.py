"""Verify triplet IDs, validation thresholds and metrics from a saved R4 fold."""
import numpy as np
from sklearn.metrics import f1_score

from research_score import binary, mean


def verify_replay(fold, a, replay, labels):
    positives = np.vstack([a[part] for part in ("train", "val", "test")])
    np.testing.assert_array_equal(np.unique(positives, axis=0), np.argwhere(labels))
    assert len(positives) == int(labels.sum())
    val_ids = a["val_neg"]
    assert not labels[tuple(val_ids.T)].any()
    val_y = np.repeat([True, False], len(a["val"]))
    threshold = binary(val_y, a["best_val_scores"], drop_intermediate=False)["threshold"]
    assert threshold == replay["val_threshold"]
    neg_draws = [a["test_neg"], *a["test_negs"]]
    test_y = np.repeat([True, False], len(a["test"]))
    heldout_val = np.ravel_multi_index(val_ids.T, labels.shape)
    rows = []
    for i, (neg, score) in enumerate(zip(neg_draws, a["test_scores"], strict=True)):
        assert len(np.unique(neg, axis=0)) == len(neg) == len(a["test"])
        assert not labels[tuple(neg.T)].any()
        metric = binary(test_y, score, drop_intermediate=False)
        row = replay["test_draws"][i]
        np.testing.assert_allclose([row[k] for k in ("aupr", "auc", "f1")],
                                   [metric[k] for k in ("aupr", "auc", "f1")], rtol=0, atol=1e-12)
        overlap = np.isin(np.ravel_multi_index(neg.T, labels.shape), heldout_val)
        assert overlap.sum() == replay["val_test_unknown_overlap"][i]
        keep = np.r_[np.ones(len(a["test"]), dtype=bool), ~overlap]
        fixed = float(f1_score(test_y, score >= threshold))
        np.testing.assert_allclose(fixed, row["f1_val_threshold"], rtol=0, atol=1e-12)
        rows.append(dict(aupr=metric["aupr"], auc=metric["auc"], f1=metric["f1"],
                         f1_val_threshold=fixed, f1_val_no_overlap=float(
                             f1_score(test_y[keep], score[keep] >= threshold))))
    assert replay["historical_fold"]["fold"] == fold
    return mean(rows[1:])
