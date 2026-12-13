"""Compare fixed-epoch calls on common held-out IDs after repartitioning HMDD v3.2."""
import numpy as np

from check_table4_test_draw_mask import sample_pairs
from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import SCALAR_FULL_COUNTS
from check_v32_native_triplet import OUT, array_hash, inputs, prep
from research_score import binary, read_json, write_json


def load(index, seed):
    args, labels, split, _, _, draws, pairs, lookup, contract = inputs(index, seed)
    suffix = "" if seed is None else f"-split{seed}"
    meta, archive = load_run(f"{SCALAR_FULL_COUNTS}-fold{index}{suffix}-selected")
    assert meta["seed"] == args.seed + index and meta["split_sha256"] == contract["split_sha256"]
    np.testing.assert_array_equal(archive["pairs"], pairs)
    _, fit_neg = sample_pairs(split, labels.shape[:2], args)
    assert array_hash(fit_neg) == meta["fit_negative_ids"]
    channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    h = archive["epoch30"]
    tensor = np.full(labels.shape, np.nan, dtype=h.dtype)
    tensor[tuple(pairs.T)] = h[:, :1] * h[:, channels]
    val = np.vstack((split["val"], split["val_neg"]))
    metric = binary(np.arange(len(val)) < len(split["val"]), tensor[tuple(val.T)], drop_intermediate=False)
    assert metric == meta["metrics"]["epoch30"]["validation"]
    seen = np.zeros(labels.shape[:2], bool)
    seen[tuple(fit_neg.T)] = True
    for part in ("train", "val", "val_neg"):
        seen[tuple(split[part][:, :2].T)] = True
    return dict(test=np.ravel_multi_index(split["test"].T, labels.shape), seed=meta["seed"],
                draws=draws, seen=seen, scores=tensor, cut=metric["threshold"],
                train=np.ravel_multi_index(split["train"].T, labels.shape), sha=meta["scores_sha256"])


def table(first, second):
    return np.bincount(2 * first.astype(int) + second, minlength=4)


def audit():
    prior = read_json(OUT / "native-scalar-full-count-second-partition.json")["coverage"]
    folds, ids = [], []
    for index in range(5):
        a, b = load(index, None), load(index, 42)
        assert a["seed"] == b["seed"] and len(a["train"]) == len(b["train"])
        common = np.intersect1d(a["test"], b["test"])
        assert len(common) == prior["old_by_new_test_overlap"][index][index]
        assert not np.intersect1d(common, np.union1d(a["train"], b["train"])).size
        np.testing.assert_array_equal(a["draws"], b["draws"])
        ids.extend(common)
        negatives = []
        for draw in a["draws"]:
            m, d, _ = draw.T
            keep = ~(a["seen"][m, d] | b["seen"][m, d])
            negatives.append(np.ravel_multi_index(draw[keep].T, a["scores"].shape))
            assert len(negatives[-1]) > 0
        modes = {}
        for mode, cuts in (("old_cut", [a["cut"]] * 2), ("new_cut", [b["cut"]] * 2),
                           ("own_cuts", [a["cut"], b["cut"]])):
            def calls(flat):
                values = [v["scores"].ravel()[flat] for v in (a, b)]
                assert all(np.isfinite(s).all() for s in values)
                return table(values[0] >= cuts[0], values[1] >= cuts[1])

            modes[mode] = dict(positive=calls(common).tolist(), negative=[calls(x).tolist() for x in negatives])
        replaced = len(a["train"]) - len(np.intersect1d(a["train"], b["train"]))
        folds.append(dict(fold=index, seed=a["seed"], replaced_fit_positives=replaced, fit_size=len(a["train"]),
                          sources=[a["sha"], b["sha"]], cuts=[a["cut"], b["cut"]], modes=modes))
    assert len(np.unique(ids)) == len(ids) == 2309
    summary = {mode: dict(positive=np.sum([f["modes"][mode]["positive"] for f in folds], axis=0).tolist(),
                          negative=np.sum([f["modes"][mode]["negative"] for f in folds], axis=(0, 1)).tolist())
               for mode in modes}
    return dict(columns=["both_below", "only_split42_passes", "only_split1234_passes", "both_pass"],
                epoch=30, positive_ids=len(ids), summary=summary, folds=folds)


if __name__ == "__main__":
    result = audit()
    write_json(OUT / "same-fold-partition-decisions.json", result)
    print(result["summary"])
