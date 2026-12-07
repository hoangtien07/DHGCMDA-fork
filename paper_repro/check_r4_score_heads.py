"""Test three readings of the R4 prediction heads on the archived Table 4 draws."""
import argparse

import numpy as np
from sklearn.metrics import f1_score

from check_r4_negative_population import DATASETS, ROOT, replay
from research_score import HERE, binary, digest, mean, read_json, write_json


def max_test_f1(pos, neg):
    # Enumerate every distinct cutoff, preserving score ties and integer counts.
    cuts = np.unique(np.r_[pos, neg])
    tp = len(pos) - np.searchsorted(np.sort(pos), cuts)
    fp = len(neg) - np.searchsorted(np.sort(neg), cuts)
    return float(np.max(2 * tp / (len(pos) + tp + fp)))


def capture(directory, dataset, fold, path):
    stem = directory / f"r4-fold{fold}-seed1234"
    tensor = directory / f"r4-fold{fold}-population.npy"
    assert digest(tensor) == read_json(tensor.with_suffix(".json"))["tensor_sha256"]
    ex, tp = replay(fold, stem, tensor, ROOT / "data" / f"{dataset}.npz",
                    ROOT / "results_r4" / f"{dataset}_triplet_none_s1234.json", verify_saved=True)
    with np.load(stem.with_suffix(".npz")) as a:
        ids = np.vstack((a["val"], a["val_neg"], a["test"], a["test_neg"],
                         a["test_negs"].reshape(-1, 3)))
        m, d, k = ids.T
        np.savez_compressed(path, existence=ex[m, d], type_score=tp[m, d, k])


def evaluate_fold(directory, fold):
    stem = directory / f"r4-fold{fold}-seed1234"
    meta = read_json(stem.with_suffix(".json"))
    archive = stem.with_suffix(".npz")
    assert digest(archive) == meta["scores_sha256"]
    path = directory / f"r4-fold{fold}-heads.npz"
    with np.load(path) as heads, np.load(archive) as a:
        ex, tp = heads["existence"], heads["type_score"]
        nv, n = len(a["val"]), len(a["test"])
        n_draws = 1 + len(a["test_negs"])
        assert ex.shape == tp.shape == (2 * nv + (1 + n_draws) * n,)
        val_y, y = np.repeat([True, False], nv), np.repeat([True, False], n)
        by_head = {}
        for name, values in (("joint", ex * tp), ("existence", ex), ("type", tp)):
            val, pos = values[:2 * nv], values[2 * nv:2 * nv + n]
            threshold = binary(val_y, val, drop_intermediate=False)["threshold"]
            if name == "joint":
                np.testing.assert_array_equal(val, a["best_val_scores"])
                assert threshold == meta["val_threshold"]
            rows = []
            for i, neg in enumerate(values[2 * nv + n:].reshape(n_draws, n)):
                scores = np.r_[pos, neg]
                b = binary(y, scores, drop_intermediate=False)
                best = max_test_f1(pos, neg)
                np.testing.assert_allclose(best, f1_score(y, scores >= b["threshold"]), rtol=0, atol=1e-14)
                row = dict(auc=b["auc"], aupr=b["aupr"], f1_val_threshold=float(f1_score(y, scores >= threshold)),
                           f1_best_test=best)
                if name == "joint":
                    np.testing.assert_array_equal(scores, a["test_scores"][i])
                    keys = ("auc", "aupr", "f1_val_threshold")
                    np.testing.assert_allclose([row[k] for k in keys], [meta["test_draws"][i][k] for k in keys],
                                               rtol=0, atol=1e-12)
                rows.append(row)
            by_head[name] = dict(threshold=threshold, extra_draw_mean=mean(rows[1:]), draws=rows)
    return dict(fold=fold, epoch=meta["selected_epoch"], archive_sha256=meta["scores_sha256"],
                heads_sha256=digest(path), by_head=by_head)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("capture", "score"))
    parser.add_argument("--dataset", required=True, choices=DATASETS)
    parser.add_argument("--fold", type=int, choices=range(5))
    args = parser.parse_args()
    directory = HERE / "evidence" / ("table4-" + args.dataset.replace(".", ""))
    if args.action == "capture":
        if args.fold is None:
            parser.error("capture requires --fold")
        capture(directory, DATASETS[args.dataset][0], args.fold, directory / f"r4-fold{args.fold}-heads.npz")
    else:
        if args.fold is not None:
            parser.error("score uses all five folds")
        folds = [evaluate_fold(directory, i) for i in range(5)]
        means = {head: mean([f["by_head"][head]["extra_draw_mean"] for f in folds])
                 for head in ("joint", "existence", "type")}
        # Allow a different head and threshold per test draw to obtain a retrospective ceiling.
        optimal = [[max(head["draws"][i]["f1_best_test"] for head in f["by_head"].values())
                    for i in range(11)] for f in folds]
        ceilings = dict(mean_ten=float(np.mean([row[1:] for row in optimal])),
                        best_of_eleven_per_fold=float(np.mean(np.max(optimal, axis=1))))
        write_json(directory / "r4-score-heads.json", dict(dataset=args.dataset, summary=means,
                                                           oracle_f1=ceilings, folds=folds))
