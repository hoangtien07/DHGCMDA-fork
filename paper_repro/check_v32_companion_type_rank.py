"""Score the held-out type against the three unrecorded types of its own pair."""
import numpy as np

import check_v32_companion_pilot as pilot
from check_r4_within_pair import concordance
from check_v32_paired_fit_exposure import resample_clusters
from research_score import digest, read_json, write_json


TYPES = pilot.port.prep.SOURCE_TYPES
OUT = pilot.OUT


def compare(scores, target, unknown):
    """Keep three individual comparisons per query so rank reversals stay paired."""
    expected = scores[np.arange(len(target)), target, None]
    against = scores[unknown].reshape(-1, 3)
    credit = (expected > against).astype(float) + .5 * (expected == against)
    # Fractional credit for a tie for first among the query and its three competitors.
    first = (expected >= against).all(1) / (1 + (expected == against).sum(1))
    ref = concordance(scores, target, unknown)
    np.testing.assert_allclose(credit.mean(), ref["mean_per_positive"], atol=1e-14, rtol=0)
    return credit, first


def reassigned_expectation(scores, target, unknown, companion, retained):
    """Mean win rate under uniform reassignment within exposure and companion-type strata."""
    result = np.empty(len(target))
    for k, exposure in np.unique(np.column_stack((companion, retained)), axis=0):
        select = (companion == k) & (retained == exposure)
        donors = scores[select]
        gap = donors[:, :, None] - donors[:, None, :]
        order = ((gap > 0).sum(0) + .5 * (gap == 0).sum(0)) / len(donors)
        np.testing.assert_array_equal(order + order.T, np.ones_like(order))
        result[select] = order[target[select]][unknown[select]].reshape(-1, 3).mean(1)
    return result


def load_fold(index, source):
    base = pilot.port.inputs(index, 42)
    _, labels, fold, _, _, _, pairs, lookup, parent = base
    blocks, _ = pilot.allocate(labels, fold)
    m, d, target = fold["test"][blocks.ravel()].T
    rows = lookup[m, d]
    unknown = ~labels[m, d]
    assert np.all(rows >= 0) and labels[m, d, target].all() and np.all(unknown.sum(1) == 3)
    second_type = labels[m, d].copy()
    second_type[np.arange(len(m)), target] = False
    companion = second_type.argmax(1)
    prefix = pilot.pilot_name(index)
    fold_meta = OUT / (prefix + ".json")
    assert digest(fold_meta) == source["sha256"] and source["index"] == index
    contract = read_json(fold_meta)
    patterns, frequencies = [], []
    for side, arm in enumerate("AB"):
        path = OUT / f"{prefix}-{arm}.npz"
        meta = read_json(path.with_suffix(".json"))
        assert digest(path) == meta["epoch30_archive_sha256"] == contract["source_archives_sha256"][arm]
        assert meta["parent_split_sha256"] == parent["split_sha256"] and meta["stop_epoch"] == 30
        assert meta["arm"] == arm and meta["test_index_blocks_sha256"] == pilot.port.array_hash(blocks)
        channels = [meta["release_channels"].index(t) for t in TYPES]
        _, _, adjusted, _, fit_target, *_ = pilot.arm_inputs(base, blocks, side)
        assert meta["train_ids_sha256"] == pilot.port.array_hash(adjusted["train"])
        retained = np.arange(len(m)) % 2 != side
        np.testing.assert_array_equal(fit_target.numpy()[m, d] > 0, retained)
        counts = np.bincount(adjusted["train"][:, 2], minlength=len(TYPES))
        np.testing.assert_array_equal(counts, np.array(meta["type_loss_counts"])[channels])
        frequencies.append(counts)
        with np.load(path) as z:
            np.testing.assert_array_equal(z["pairs"], pairs)
            heads = z["epoch30"][rows]
        types = heads[:, 1:][:, channels]
        existence = heads[:, :1]
        assert np.isfinite(heads).all() and np.all(existence > 0)
        pattern = compare(types, target, unknown)
        joint = compare(types * existence, target, unknown)
        for left, right in zip(pattern, joint, strict=True):
            np.testing.assert_array_equal(left, right)
        patterns.append((*pattern, reassigned_expectation(types, target, unknown, companion, retained)))
    np.testing.assert_array_equal(*frequencies)
    prior, prior_first = compare(np.broadcast_to(frequencies[0], unknown.shape), target, unknown)
    # In column zero the companion is withheld in A, in column one it is withheld in B.
    a_keeps = np.arange(len(m)) % 2 == 1
    kept, dropped = [], []
    for a, b in zip(*patterns, strict=True):
        mask = a_keeps if a.ndim == 1 else a_keeps[:, None]
        kept.append(np.where(mask, a, b))
        dropped.append(np.where(mask, b, a))
    return dict(ids=np.ravel_multi_index((m, d, target), labels.shape), kept=kept[0], dropped=dropped[0],
                kept_first=kept[1], dropped_first=dropped[1], prior=prior, prior_first=prior_first,
                kept_reassigned=kept[2], dropped_reassigned=dropped[2])


def summarize(data):
    ids = data["ids"]
    assert np.unique(ids).size == ids.size
    types = ids % len(TYPES)
    results = {}
    for name in ("kept", "dropped", "prior"):
        credit = data[name]
        per_type = {t: float(credit[types == k].mean()) for k, t in enumerate(TYPES)}
        results[name] = dict(win_rate=float(credit.mean()), filtered_top1=float(data[name + "_first"].mean()),
                             tied_comparisons=int((credit == .5).sum()), by_type=per_type,
                             macro_type=float(np.mean(list(per_type.values()))))
        if name != "prior":
            expected = data[name + "_reassigned"]
            results[name].update(reassigned_win_rate=float(expected.mean()),
                                 observed_minus_reassigned=float((credit.mean(1) - expected).mean()))
    changes = data["kept"] - data["dropped"]
    delta = changes.mean(1)
    return dict(triplets=len(ids), pairs=len(np.unique(ids // len(TYPES))), comparisons=changes.size,
                support={t: int((types == k).sum()) for k, t in enumerate(TYPES)}, scores=results,
                delta=float(delta.mean()), improved_comparisons=int((changes > 0).sum()),
                worsened_comparisons=int((changes < 0).sum()), unchanged_comparisons=int((changes == 0).sum()),
                conditional_pair_bootstrap=resample_clusters(delta, ids // len(TYPES)))


def main():
    path = OUT / f"{pilot.PILOT}-cv.json"
    ref = read_json(path)
    folds = [load_fold(i, source) for i, source in enumerate(ref["folds"])]
    assert len(folds) == 5
    report = dict(source_sha256=digest(path), folds=[summarize(f) for f in folds])
    for name, group in (("confirmation_folds_1_to_4", folds[1:]), ("all_folds", folds)):
        summary = summarize({k: np.concatenate([fold[k] for fold in group]) for k in group[0]})
        assert summary["triplets"] == ref[name]["triplets"] and summary["pairs"] == ref[name]["unique_pairs"]
        report[name] = summary
    write_json(OUT / "native-companion-type-rank.json", report)


if __name__ == "__main__":
    main()
