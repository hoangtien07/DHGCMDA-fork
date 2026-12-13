"""Distinguish four- and five-type triplet fold supports on the archived v3.2 data."""
import numpy as np

from check_r4_tdrc_v32_axes import DATA, OUT
from check_table4_pooled_folds import load_fold
from check_v32_native_triplet import array_hash, inputs
from prepare_v32 import SOURCE_TYPES
from research_score import digest, mean, read_json, write_json


def local_correction(scores, pair_mask, shape):
    # Hold every prediction outside these pairs fixed at the checkpoint's validation threshold.
    threshold = scores["threshold"]
    def affected(ids):
        m, d, _ = np.unravel_index(ids, shape)
        return pair_mask[m, d]

    p = scores["pos"] >= threshold
    fn_fixed = int((~p & affected(scores["ids"])).sum())
    pools = {}
    for pool, group in scores["draws"].items():
        rows = []
        for values, ids in zip(group["scores"], group["ids"], strict=True):
            q = values >= threshold
            fp_fixed = int((q & affected(ids)).sum())
            tp = int(p.sum()) + fn_fixed
            fp = int(q.sum()) - fp_fixed
            rows.append(dict(fp_corrected=fp_fixed, baseline=2 * int(p.sum()) / (len(p) + p.sum() + q.sum()),
                             upper=2 * tp / (len(p) + tp + fp)))
        pools[pool] = mean(rows)
        np.testing.assert_allclose(pools[pool]["baseline"], scores["reference"][pool]["f1_validation"],
                                   rtol=0, atol=1e-12)
    return dict(fn_corrected=fn_fixed, pools=pools)


def equal_sizes(n):
    base, extra = divmod(n, 5)
    return sorted([base + 1] * extra + [base] * (5 - extra))


def main():
    prior = read_json(OUT / "native-hgt-graph-swap-cv.json")
    with np.load(DATA) as data:
        np.testing.assert_array_equal(data["type_names"], SOURCE_TYPES)
        y = data["Y"].astype(bool)
    support = y.sum(axis=(0, 1))
    np.testing.assert_array_equal(support, [1155, 403, 2293, 3997, 3900])
    typed, rows, test_ids = [], [], []
    for i, saved in enumerate(prior["folds"]):
        archive = OUT / f"native-hgt-graph-swap-fold{i}.json"
        assert digest(archive) == saved["source_sha256"]
        _, labels, fold, _, target, _, _, _, contract = inputs(i, split_seed=42)
        assert read_json(archive)["split_sha256"] == contract["split_sha256"]
        np.testing.assert_array_equal(labels, y)
        masks = {}
        by_type = {}
        for name in ("train", "val", "test"):
            triples = fold[name]
            mask = np.zeros_like(y)
            mask[tuple(triples.T)] = True
            assert mask.sum() == len(triples)
            masks[name] = mask
            by_type[name] = mask.sum(axis=(0, 1)).tolist()
        np.testing.assert_array_equal(sum(m.astype(int) for m in masks.values()), y)
        typed.append(by_type["test"])
        test_ids.append(np.flatnonzero(masks["test"]))
        fit = masks["train"].any(2)
        outside = (masks["train"] | masks["val"]).any(2)
        np.testing.assert_array_equal(target.numpy() > 0, fit)
        newly_seen = outside & ~fit
        seen_test = masks["test"][newly_seen]
        scores, _ = load_fold("v32", i)
        assert scores["split"] == contract["split_sha256"]
        np.testing.assert_array_equal(scores["ids"], np.ravel_multi_index(fold["test"].T, y.shape))
        rows.append(dict(fold=i, split_sha256=contract["split_sha256"], counts=by_type,
                         positive_pairs_fit=int(fit.sum()), positive_pairs_outer=int(outside.sum()),
                         pairs_added_by_validation=int(newly_seen.sum()),
                         test_positives_on_added_pairs_by_type=seen_test.sum(axis=0).tolist(),
                         new_pair_correction=local_correction(scores, newly_seen, y.shape),
                         any_val_pair_correction=local_correction(scores, masks["val"].any(2), y.shape)))
    np.testing.assert_array_equal(np.sort(np.concatenate(test_ids)), np.flatnonzero(y))
    counts = np.array(typed)
    np.testing.assert_array_equal(counts.sum(axis=0), support)
    scenarios = {}
    size_sets = []
    for omit in (None, *range(len(SOURCE_TYPES))):
        keep = np.ones(len(SOURCE_TYPES), dtype=bool)
        if omit is not None:
            keep[omit] = False
        universe = y[:, :, keep]
        total = int(universe.sum())
        pre = equal_sizes(total)
        post = counts[:, keep].sum(1).tolist()
        if omit is None:
            assert sorted(post) == pre
        assert sum(post) == sum(pre) == total
        assert all(set(pre).isdisjoint(other) for other in size_sets)
        size_sets.append(set(pre))
        scenarios["all" if omit is None else "omit_" + SOURCE_TYPES[omit]] = dict(
            positive_triplets=total, distinct_pairs=int(universe.any(2).sum()),
            equal_fold_sizes_filter_before_split=pre, locked_fold_sizes_filter_after_split=post)
    write_json(OUT / "native-triplet-fold-counts.json", dict(
        tensor_file_sha256=digest(DATA), labels_sha256=array_hash(y), types=SOURCE_TYPES,
        support=support.tolist(), scenarios=scenarios, folds=rows))


if __name__ == "__main__":
    main()
