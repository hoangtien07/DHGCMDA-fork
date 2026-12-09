"""Rescore the five masked fork folds by ID and compare their mean to Figure 4a."""
import json

import numpy as np
from sklearn.metrics import confusion_matrix

from replay_v20_fork_anchor import OUT


def summarize():
    figure = json.loads((OUT.parent/"haswell-paired/summary.json").read_bytes())["paper_prf_full_and_without_hgt"][0]
    rows = []
    with np.load(OUT/"fork-splits.npz") as splits:
        scalar = splits["scalar"]
        known = scalar > 0
        visits = np.zeros_like(scalar)
        for fold in range(1, 6):
            path = OUT/f"fork-fit-only-fold{fold}"
            with np.load(path.with_suffix(".npz")) as z:
                fit, test = z["fit"], z["test"]
                np.testing.assert_array_equal(fit, splits[f"train{fold}"])
                np.testing.assert_array_equal(test, splits[f"test{fold}"])
                fit_mask = np.zeros_like(known)
                test_mask = np.zeros_like(known)
                fit_mask[tuple(fit.T)] = True
                test_mask[tuple(test.T)] = True
                assert fit_mask.sum() == len(fit) == 1072 and test_mask.sum() == len(test) == 268
                assert not (fit_mask & test_mask).any()
                if fold == 1:
                    reserve = known & ~(fit_mask | test_mask)
                np.testing.assert_array_equal(fit_mask | test_mask, known & ~reserve)
                visits += test_mask
                y = scalar[tuple(test.T)]
                np.testing.assert_array_equal(z["labels"], y)
                assert not z["visible_in_first_forward"].any() and z["gip_source_pairs_after_mask"] == 5004
                scores = z["scores"][:, 1:5]
                assert scores.shape == (len(y), 4) and np.isfinite(scores).all() and (scores >= 0).all()
                np.testing.assert_allclose(scores.sum(1), 1, atol=3e-7, rtol=0)
                cm = confusion_matrix(y, scores.argmax(1)+1, labels=[1,2,3,4])
            hits, support = cm.diagonal(), cm.sum(1)
            precision, recall = hits.sum()/cm.sum(), (hits/support).mean()
            prf = [precision, recall, 2*precision*recall/(precision+recall)]
            native = json.loads(path.with_suffix(".json").read_bytes())
            np.testing.assert_allclose(prf, [native[f"top1_{k}"] for k in ("precision","recall","f1")],
                                       rtol=0, atol=1e-14)
            rows.append(dict(fold=fold, support=support.tolist(), hits=hits.tolist(), prf=prf))
    np.testing.assert_array_equal(visits, known & ~reserve)
    assert visits.sum() == 1340 and reserve.sum() == 158
    mean = np.mean([r["prf"] for r in rows], axis=0)
    report = dict(folds=rows, unique_test=int(visits.sum()), reserved=int(reserve.sum()),
                  mean_prf=mean.tolist(), figure4a_prf=figure, mean_minus_figure4a=(mean-figure).tolist())
    (OUT/"fork-fit-only-five-folds.json").write_text(json.dumps(report,indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    summarize()
