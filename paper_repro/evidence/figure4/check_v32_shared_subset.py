"""Bound Figure 4a coverage with a single subset of positive pairs for both arms."""
import hashlib
import json

import numpy as np
from sklearn.metrics import precision_recall_fscore_support

from check_harmonic import LABELS, PANEL
from score_v32_anchor_times import BASE, OUT


def main():
    summary = json.loads((OUT / "summary.json").read_bytes())
    target = np.array([PANEL["v3.2"][LABELS.index(arm)] for arm in ("DHGCMDA", "w/o DV")], dtype=np.int64)
    # Units of 1/20000 allow both a 0.1 tolerance and half a printed last digit.
    lower, upper = 2 * target - 2001, 2 * target + 2001
    history = BASE.parents[1] / "cpu-plan" / "v32-K_star-1234-cpu"
    kstar_pairs = set()
    with np.load(BASE.parents[3] / "faithful_repro/data/v3.2_ref_MDAv3.2-3.npz") as r4, np.load(
            BASE.parents[1] / "post-review/v32-labels.npz") as release:
        for left, right in (("mir_names", "mirna"), ("dis_names", "disease")):
            np.testing.assert_array_equal(r4[left], release[right])
        label_tensor = r4["Y"] > 0
        release_labels = release["labels"]
        order = [r4["type_names"].tolist().index(name) for name in release["channels"]]
        np.testing.assert_array_equal(label_tensor[:, :, order], release_labels)
    for path in (history / f"fold_{i}.npz" for i in range(1, 6)):
        with np.load(path) as data:
            pairs = data["test_pos"]
            assert release_labels[(*pairs.T, data["truth_pos"].astype(int).ravel()-1)].all()
            kstar_pairs.update(map(tuple, pairs))
    assert len(kstar_pairs) == 7855

    folds = summary["folds"]
    modes = ("native_shared_common", "historical", "independent_test_f1_maxima")
    results = {}
    for mode in modes:
        rows, ids, truths, calls, maxima = [], [], [], [], []
        for fold in folds:
            f = fold["fold"]
            selected = fold[mode] if mode == modes[-1] else fold["conditions"][mode]
            scores, predictions, fold_maxima = [], [], []
            for arm, epoch in zip(("none", "no_dv"), selected["epochs"], strict=True):
                name = f"fold{f}-{arm}.npz"
                with np.load(BASE / name) as old, np.load(OUT / name) as new:
                    pairs, truth = old["test"], old["truth"]
                    np.testing.assert_array_equal(truth, label_tensor[tuple(pairs.T)])
                    if arm == "none":
                        ids.append(pairs)
                        truths.append(truth)
                    else:
                        np.testing.assert_array_equal(pairs, ids[-1])
                    trajectory = new["test_calls"]
                    hits = truth[np.arange(len(truth)), trajectory]
                    size = truth.sum(1)
                    # All per-ID contributions are exact multiples of 1/60.
                    f1_units = hits * (120 // (size + 1))
                    ix = int(np.flatnonzero(new["epochs"] == epoch).item())
                    scores.append(np.column_stack((60 * hits[ix], hits[ix] * (60 // size), f1_units[ix])))
                    predictions.append(trajectory[ix])
                    fold_maxima.append(int(f1_units.sum(1).max()))
                    if mode == modes[-1]:
                        assert int(f1_units[ix].sum()) == fold_maxima[-1]
            rows.append(np.stack(scores, axis=1))
            calls.append(np.column_stack(predictions))
            maxima.append(fold_maxima)

        pairs, truth, pred, score = map(np.concatenate, (ids, truths, calls, rows))
        np.testing.assert_array_equal(np.unique(pairs, axis=0), np.argwhere(label_tensor.any(2)))
        assert score.shape == (8735, 2, 3)
        totals = score.sum(0, dtype=np.int64)
        max_count = int((totals * 20000 // (60 * lower)).min())
        # Keep every ID hit by either arm. Fill with shared misses in canonical ID order.
        keep = score[:, :, 0].any(1)
        misses = np.flatnonzero(~keep)
        order = np.lexsort((pairs[misses, 1], pairs[misses, 0]))
        assert keep.sum() <= max_count <= len(keep)
        keep[misses[order[:max_count - keep.sum()]]] = True
        np.testing.assert_array_equal(score[keep].sum(0), totals)
        assert (20000 * totals >= 60 * max_count * lower).all()
        assert (20000 * totals <= 60 * max_count * upper).all()
        assert (20000 * totals < 60 * (max_count + 1) * lower).any()
        if mode == modes[-1]:
            # One-view F1 alone rules out retaining one more ID at any saved epochs.
            one_view_f1_upper = sum(m[1] for m in maxima)
            assert one_view_f1_upper * 20000 < 60 * (max_count + 1) * int(lower[1, 2])

        def measured(mask):
            observed = [precision_recall_fscore_support(truth[mask], np.eye(5)[pred[mask, a]],
                        average="samples", zero_division=0)[:3] for a in (0, 1)]
            pooled = score[mask].mean(0) / 60
            np.testing.assert_allclose(pooled, observed, atol=1e-14, rtol=0)
            fold_scores = [block[part].mean(0) / 60 for block, part in zip(rows, np.split(mask, 5))]
            return {"pairs": int(mask.sum()), "pooled_prf": pooled.tolist(),
                    "fold_mean_prf": np.mean(fold_scores, axis=0).tolist()}

        actual = np.array([tuple(p) in kstar_pairs for p in pairs])
        assert actual.sum() == 7855
        results[mode] = {"max_retained_pooled": max_count, "min_removed_pooled": len(keep)-max_count,
                         "witness": measured(keep), "kstar_ids": measured(actual),
                         "witness_sha256_sorted_int32_le": hashlib.sha256(
                             np.unique(pairs[keep], axis=0).astype("<i4").tobytes()).hexdigest()}

    # With 880 exclusions and equal fold weights, the upper bound is convex in the
    # five removal counts. Its maximum occurs with all 880 exclusions in one fold.
    masses = np.asarray(maxima) / 60
    fold_sizes = len(rows[0])
    assert all(len(block) == fold_sizes == 1747 for block in rows)
    dropped = len(pairs) - len(kstar_pairs)
    vertices = (masses / fold_sizes).mean(0) + masses / 5 * (1/(fold_sizes-dropped) - 1/fold_sizes)
    report = {"target_prf": (target/10000).tolist(), "tolerance_with_rounding": 0.10005,
              "conditions": results, "any_7855_any_saved_epoch_f1_upper": {
                  "pooled": (masses.sum(0)/len(kstar_pairs)).tolist(),
                  "equal_fold_weights": vertices.max(0).tolist()}}
    (OUT / "shared-subset.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
