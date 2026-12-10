"""Rescore the masked fork by ID, optionally comparing both arms of the experiment."""
import argparse
import json

import numpy as np
from sklearn.metrics import confusion_matrix

from replay_v20_fork_anchor import OUT, end_rng_equal


def score_types(scores, y, path=None):
    assert scores.shape == (len(y), 4) and np.isfinite(scores).all() and (scores >= 0).all()
    np.testing.assert_allclose(scores.sum(1), 1, atol=3e-7, rtol=0)
    pred = scores.argmax(1)+1
    cm = confusion_matrix(y, pred, labels=[1,2,3,4])
    hits, support = cm.diagonal(), cm.sum(1)
    precision, recall = hits.sum()/cm.sum(), (hits/support).mean()
    prf = [precision, recall, 2*precision*recall/(precision+recall)]
    if path is not None:
        native = json.loads(path.with_suffix(".json").read_bytes())
        np.testing.assert_allclose(prf, [native[f"top1_{k}"] for k in ("precision","recall","f1")],
                                   rtol=0, atol=1e-14)
    return pred, dict(support=support.tolist(), hits=hits.tolist(), prf=prf)


def summarize(paired=False, matched_starts=False):
    figure = json.loads((OUT.parent/"haswell-paired/summary.json").read_bytes())["paper_prf_full_and_without_hgt"][0]
    rows = []
    paired_rows = []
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
                masked_pred, masked = score_types(z["scores"][:, 1:5], y, path)
            rows.append(dict(fold=fold, **masked))
            if paired:
                same_start = fold == 1 or all(end_rng_equal(fold-1).values())
                original_path = OUT/f"fork-fold{fold}"
                if matched_starts and not same_start:
                    original_path = OUT/f"fork-matched-start-fold{fold}"
                with np.load(original_path.with_suffix(".npz")) as z:
                    for key, expected in (("fit",fit), ("test",test), ("labels",y), ("visible_in_first_forward",y)):
                        np.testing.assert_array_equal(z[key], expected)
                    original_pred, original = score_types(z["scores"][:, 1:5], y, original_path)
                gained = int(((original_pred != y) & (masked_pred == y)).sum())
                lost = int(((original_pred == y) & (masked_pred != y)).sum())
                assert gained-lost == sum(masked["hits"])-sum(original["hits"])
                paired_rows.append(dict(fold=fold, original=original, masked=masked,
                                        masked_minus_original=(np.subtract(masked["prf"], original["prf"])).tolist(),
                                        gained=gained, lost=lost, changed=int((original_pred != masked_pred).sum()),
                                        original_scores=original_path.name, same_start=matched_starts or same_start,
                                        sequential_end_rng_equal=end_rng_equal(fold)))
    np.testing.assert_array_equal(visits, known & ~reserve)
    assert visits.sum() == 1340 and reserve.sum() == 158
    mean = np.mean([r["prf"] for r in rows], axis=0)
    report = dict(folds=rows, unique_test=int(visits.sum()), reserved=int(reserve.sum()),
                  mean_prf=mean.tolist(), figure4a_prf=figure, mean_minus_figure4a=(mean-figure).tolist())
    output = "fork-fit-only-five-folds.json"
    if paired:
        assert report == json.loads((OUT/output).read_bytes())
        original_mean = np.mean([r["original"]["prf"] for r in paired_rows], axis=0)
        totals = {key: sum(r[key] for r in paired_rows) for key in ("gained","lost","changed")}
        report = dict(folds=paired_rows, unique_test=int(visits.sum()), reserved=int(reserve.sum()),
                      original_mean_prf=original_mean.tolist(), masked_mean_prf=mean.tolist(),
                      mean_masked_minus_original=(mean-original_mean).tolist(), figure4a_prf=figure,
                      original_minus_figure4a=(original_mean-figure).tolist(), **totals)
        output = "fork-original-vs-masked-five-folds.json"
        if matched_starts:
            output = "fork-matched-start-vs-masked-five-folds.json"
    (OUT/output).write_text(json.dumps(report,indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired", action="store_true", help="Compare original and masked predictions on the same IDs.")
    parser.add_argument("--matched-starts", action="store_true", help="Use matching per-fold RNG states for the comparison.")
    args = parser.parse_args()
    summarize(args.paired or args.matched_starts, args.matched_starts)
