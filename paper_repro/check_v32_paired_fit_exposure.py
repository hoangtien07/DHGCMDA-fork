"""Match held-out triplet IDs across two locked partitions to study positive-pair overlap."""
import numpy as np

from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import SCALAR_FULL_COUNTS
from check_v32_native_triplet import OUT, array_hash, inputs, prep
from check_table4_test_draw_mask import sample_pairs
from research_score import digest, read_json, write_json


SNAPSHOTS = ("selected", "epoch30")
HEADS = ("joint", "existence", "conditional_type", "joint_same_type")
STATES = ("outside", "validation_only", "fit")


def credit(p, n):
    ordered = np.sort(n)
    return (ordered.searchsorted(p, "left") + ordered.searchsorted(p, "right")) / (2 * len(n))


def measurements(heads, test, draws, lookup, reference_auc):
    channels = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])

    def points(ids):
        rows = lookup[tuple(ids[:, :2].T)]
        assert np.all(rows >= 0)
        existence = heads[rows, 0]
        conditional = heads[rows, channels[ids[:, 2]]]
        return existence * conditional, existence, conditional

    positives = points(test)
    result = np.zeros((len(test), len(HEADS)))
    original_auc = []
    for draw in draws:
        negatives = points(draw)
        original_auc.append(credit(positives[0], negatives[0]).mean())
        # Every fold has the same first 2,349 negative triplets in a given draw.
        for j, (p, n) in enumerate(zip(positives, negatives, strict=True)):
            result[:, j] += credit(p, n[:2349])
        for k in np.unique(test[:, 2]):
            keep = test[:, 2] == k
            result[keep, 3] += credit(positives[0][keep], negatives[0][:2349][draw[:2349, 2] == k])
    np.testing.assert_allclose(np.mean(original_auc), reference_auc, rtol=0, atol=1e-12)
    return result / len(draws)


def partition(seed, reference, common_draws):
    ids, states, folds = [], [], []
    ranks = {s: [] for s in SNAPSHOTS}
    sources = []
    for i in range(5):
        args, labels, fold, _, target, native, pairs, lookup, contract = inputs(i, seed)
        suffix = "" if seed is None else f"-split{seed}"
        meta, archive = load_run(f"{SCALAR_FULL_COUNTS}-fold{i}{suffix}-selected")
        assert meta["seed"] == args.seed + i and meta["split_sha256"] == contract["split_sha256"]
        assert meta["scores_sha256"] == reference[i]["scores_sha256"]
        assert meta["release_channels"] == list(prep.RELEASE_TYPES)
        np.testing.assert_array_equal(archive["pairs"], pairs)
        if common_draws is None:
            common_draws = native[:, :2349].copy()
        np.testing.assert_array_equal(native[:, :2349], common_draws)
        test = fold["test"]
        assert labels[tuple(test.T)].all() and not labels[tuple(native.reshape(-1, 3).T)].any()
        test_rows = np.ravel_multi_index(test[:, :2].T, labels.shape[:2])
        _, neg_fit = sample_pairs(fold, labels.shape[:2], args)
        assert array_hash(neg_fit) == meta["fit_negative_ids"]
        assert not np.isin(test_rows, np.ravel_multi_index(neg_fit.T, labels.shape[:2])).any()
        val_rows = np.ravel_multi_index(fold["val"][:, :2].T, labels.shape[:2])
        state = np.isin(test_rows, val_rows).astype(int)
        state[target.numpy()[tuple(test[:, :2].T)] > 0] = 2
        ids.extend(np.ravel_multi_index(test.T, labels.shape))
        states.extend(state)
        folds.extend([i] * len(test))
        for s in SNAPSHOTS:
            ranks[s].append(measurements(archive[s], test, native, lookup, meta["metrics"][s]["native_draws"]["auc"]))
        sources.append(dict(fold=i, epoch=meta["best_epoch"], seed=meta["seed"], split_sha256=meta["split_sha256"],
                            scores_sha256=meta["scores_sha256"]))
    order = np.argsort(ids)
    sorted_ids = np.asarray(ids)[order]
    np.testing.assert_array_equal(sorted_ids, np.flatnonzero(labels))
    return dict(ids=sorted_ids, state=np.asarray(states)[order], fold=np.asarray(folds)[order], sources=sources, shape=labels.shape,
                ranks={s: np.vstack(ranks[s])[order] for s in SNAPSHOTS}), common_draws


def paired_result(values, exposed_later, keep, pair_ids):
    if not keep.any():
        return None
    left, right = (v[keep] for v in values)
    later = exposed_later[keep, None]
    absent = np.where(later, left, right)
    present = np.where(later, right, left)
    delta = present - absent
    unique, inv, counts = np.unique(pair_ids[keep], return_inverse=True, return_counts=True)
    return dict(triplets=len(left), pairs=len(unique), metrics={
        name: dict(outside=float(absent[:, j].mean()), fit=float(present[:, j].mean()), difference=float(delta[:, j].mean()),
                   positive_fraction=float((delta[:, j] > 0).mean()),
                   equal_pair_difference=float((np.bincount(inv, weights=delta[:, j]) / counts).mean()))
        for j, name in enumerate(HEADS)})


def resample_clusters(delta, cluster):
    # Conditional on these scores and folds, retain all switched IDs of a
    # sampled cluster together. Replicates weight each triplet equally.
    ids, inv, counts = np.unique(cluster, return_inverse=True, return_counts=True)
    totals = np.bincount(inv, weights=delta)
    rng = np.random.default_rng(1234)
    means = []
    for _ in range(50):
        selections = rng.integers(len(ids), size=(100, len(ids)))
        means.extend(totals[selections].sum(1) / counts[selections].sum(1))
    np.testing.assert_allclose(totals.sum() / counts.sum(), delta.mean(), atol=1e-12, rtol=0)
    return dict(clusters=len(ids), percentile_95=np.quantile(means, [.025, .975]).tolist())


def compare(first, second, snap):
    a, b = first["state"], second["state"]
    gain, loss = (a == 0) & (b == 2), (a == 2) & (b == 0)
    switch = gain | loss
    ntypes = len(prep.SOURCE_TYPES)
    pairs = first["ids"] // ntypes
    values = first["ranks"][snap], second["ranks"][snap]
    results = {}
    for name, keep in (("all", switch), ("fit_in_42", gain), ("fit_in_1234", loss),
                       ("same_model_seed", switch & (first["fold"] == second["fold"]))):
        results[name] = paired_result(values, gain, keep, pairs)
    results["by_type"] = {name: paired_result(values, gain, switch & (first["ids"] % ntypes == k), pairs)
                          for k, name in enumerate(prep.SOURCE_TYPES)}
    m, d, _ = np.unravel_index(first["ids"][switch], first["shape"])
    oriented = (values[1][:, 0] - values[0][:, 0])[switch] * np.where(gain[switch], 1, -1)
    results["conditional_cluster_resampling"] = {
        name: resample_clusters(oriented, group) for name, group in (("pair", pairs[switch]), ("mirna", m), ("disease", d))}
    # Offset shared partition shifts by comparing both directions within the
    # same (old fold, new fold). Each cell uses the same two checkpoints.
    cells, weights, effects = [], [], []
    for i in range(5):
        for j in range(5):
            cell = (first["fold"] == i) & (second["fold"] == j)
            plus = paired_result(values, gain, gain & cell, pairs)
            minus = paired_result(values, gain, loss & cell, pairs)
            if plus and minus:
                weight = min(plus["triplets"], minus["triplets"])
                weights.append(weight)
                effects.append([(plus["metrics"][h]["difference"] + minus["metrics"][h]["difference"]) / 2 for h in HEADS])
                cells.append(dict(folds=[i, j], gain=plus["triplets"], loss=minus["triplets"], weight=weight,
                                  differences=dict(zip(HEADS, effects[-1], strict=True))))
    results["direction_balanced"] = dict(cells=cells, common_weight=sum(weights),
                                         differences=dict(zip(HEADS, np.average(effects, axis=0, weights=weights), strict=True)))
    results["unchanged_state_delta_42_minus_1234"] = {
        name: float(np.mean((values[1] - values[0])[(a == k) & (b == k), 0]))
        for k, name in enumerate(STATES) if np.any((a == k) & (b == k))}
    return results


def main():
    path = OUT / "native-scalar-full-count-second-partition.json"
    prior = read_json(path)
    old = read_json(OUT / "native-scalar-full-count-selected-cv.json")
    first, draws = partition(None, [f["scalar_full_counts"] for f in old["folds"]], None)
    second, _ = partition(42, prior["folds"], draws)
    np.testing.assert_array_equal(first["ids"], second["ids"])
    table = np.bincount(3 * first["state"] + second["state"], minlength=9).reshape(3, 3)
    assert table.sum() == prior["coverage"]["test_positives"]
    write_json(OUT / "native-paired-fit-exposure.json", dict(reference_sha256=digest(path), states=STATES,
               transitions_1234_to_42=table.tolist(), negative_draws_sha256=array_hash(draws),
               matched_test_ids_sha256=array_hash(first["ids"]), negative_draws_shape=list(draws.shape),
               sources=dict(seed1234=first["sources"], seed42=second["sources"]),
               results={s: compare(first, second, s) for s in SNAPSHOTS}))


if __name__ == "__main__":
    main()
