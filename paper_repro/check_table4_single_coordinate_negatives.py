"""Test 1:1 triplet sampling that changes exactly one coordinate, without replacement."""
from collections import defaultdict, deque
from itertools import combinations, product

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from scipy.stats import hypergeom
from sklearn.metrics import roc_auc_score

import check_v20_release_triplet as v20
import check_v32_native_triplet as v32
from check_v32_negative_population import paths
from research_score import HERE, binary, digest, read_json, write_json


def load_fold(version, index):
    if version == "v20":
        data, _, fold, split = v20.inputs(index)
        labels = data["Y"].astype(bool)
        draws = v20.native_draws(index, fold["test"], labels.shape)
        path = v20.CV / f"bundled-fold{index}-population.npy"
        prior = read_json(v20.CV / "population-sampling.json")["folds"][index]
        fingerprint = prior["tensor_sha256"]
        split_hash = split["scores_sha256"]
        assert split_hash == read_json(path.with_suffix(".json"))["split_sha256"]
        threshold = prior["threshold"]
        channels = list(range(1, labels.shape[2] + 1))
    else:
        _, labels, fold, _, _, draws, _, _, split = v32.inputs(index, 42)
        _, path = paths(index)
        prior = read_json(v32.OUT / "native-fit-only-negative-population.json")["folds"][index]
        fingerprint = prior["population_sha256"]
        split_hash = prior["split_sha256"]
        assert split_hash == split["split_sha256"]
        threshold = prior["validation_threshold"]
        channels = [1 + v32.prep.RELEASE_TYPES.index(k) for k in v32.prep.SOURCE_TYPES]
    assert prior["fold"] == index and digest(path) == fingerprint
    heads = np.load(path, mmap_mode="r")
    scores = heads[:, :, :1] * heads[:, :, channels]
    val = np.vstack((fold["val"], fold["val_neg"]))
    assert binary(np.arange(len(val)) < len(fold["val"]), scores[tuple(val.T)],
                  drop_intermediate=False)["threshold"] == threshold
    return (labels, scores, fold["test"], {"TDRC": draws, "R4": fold["test_negs"]}, threshold,
            prior["pools"]["all_unknown"], dict(tensor_sha256=fingerprint, split_sha256=split_hash))


def expected(pos, groups, threshold):
    # Each group's draw is uniform without replacement, independent across groups.
    ordered = np.sort(pos)
    denominator = 2 * len(pos) ** 2
    auc = 0.
    pmf = np.ones(1)
    for count, candidates in groups:
        left = ordered.searchsorted(candidates, "left")
        right = ordered.searchsorted(candidates, "right")
        auc += count * np.mean(2 * len(pos) - left - right) / denominator
        passing = int(np.count_nonzero(candidates >= threshold))
        pmf = np.convolve(pmf, hypergeom.pmf(np.arange(count + 1), len(candidates), passing, count))
    assert len(pmf) == len(pos) + 1
    np.testing.assert_allclose(pmf.sum(), 1., atol=1e-10, rtol=0)
    tp = int(np.count_nonzero(pos >= threshold))
    f1 = 2 * tp / (len(pos) + tp + np.arange(len(pmf)))
    return dict(expected_auc=float(auc), expected_f1=float(pmf @ f1))


def check_small():
    # Includes a tie with a positive and a score exactly at the validation threshold.
    pos = np.array([0.2, 0.6, 0.8])
    groups = [(2, np.array([0.2, 0.5, 0.7])), (1, np.array([0.3, 0.8]))]
    metrics = []
    for a, b in product(*(combinations(values, n) for n, values in groups)):
        neg = np.array(a + b)
        auc = roc_auc_score([1, 1, 1, 0, 0, 0], np.r_[pos, neg])
        tp = (pos >= 0.5).sum()
        metrics.append((auc, 2 * tp / (len(pos) + tp + (neg >= 0.5).sum())))
    row = expected(pos, groups, 0.5)
    np.testing.assert_allclose([row["expected_auc"], row["expected_f1"]], np.mean(metrics, axis=0))


def audit_axis(labels, scores, test, draws, threshold, axis):
    fixed = [j for j in range(3) if j != axis]
    dims = tuple(labels.shape[j] for j in fixed)
    def counts(ids):
        keys = np.ravel_multi_index(ids[:, fixed].T, dims)
        return np.bincount(keys, minlength=int(np.prod(dims)))

    required = counts(test)
    unknown = np.moveaxis(~labels, axis, -1).reshape(len(required), labels.shape[axis])
    capacity = unknown.sum(1)
    deficit = np.maximum(required - capacity, 0)
    # Any bijection between positive and negative IDs that keeps both fixed fields
    # requires identical histograms; half the L1 distance counts replacements.
    replacements = {pool: [int(np.maximum(required - counts(ids), 0).sum()) for ids in batches]
                    for pool, batches in draws.items()}
    row = dict(deficit=int(deficit.sum()), short_groups=int(np.count_nonzero(deficit)),
               archived_min_replacements=replacements)
    if not deficit.any():
        candidates = np.moveaxis(scores, axis, -1).reshape(unknown.shape)
        groups = ((int(required[k]), candidates[k, unknown[k]]) for k in np.flatnonzero(required))
        row.update(expected(scores[tuple(test.T)], groups, threshold))
    return row


def unmatched_mixed(test, negatives):
    # A distinct negative may replace any one coordinate of a positive.
    # Two retained coordinates identify all admissible edges in the matching.
    neighbors = [[] for _ in test]
    for a, b in combinations(range(3), 2):
        by_pair = defaultdict(list)
        for j, key in enumerate(zip(negatives[:, a], negatives[:, b])):
            by_pair[key].append(j)
        for i, key in enumerate(zip(test[:, a], test[:, b])):
            neighbors[i].extend(by_pair.get(key, ()))
    columns = [j for row in neighbors for j in row]
    offsets = np.cumsum([0] + [len(row) for row in neighbors])
    graph = csr_matrix((np.ones(len(columns), dtype=np.int8), columns, offsets),
                       shape=(len(test), len(negatives)))
    matched = maximum_bipartite_matching(graph, perm_type="column")
    missing = np.flatnonzero(matched < 0)
    reverse = np.full(len(negatives), -1)
    for i in np.flatnonzero(matched >= 0):
        j = matched[i]
        assert j in neighbors[i] and reverse[j] == -1
        reverse[j] = i
    # A vertex cover of matching size certifies that the deficit is minimal.
    left, right = set(missing), set()
    queue = deque(missing)
    while queue:
        for j in neighbors[queue.popleft()]:
            if j not in right:
                right.add(j)
                i = reverse[j]
                assert i >= 0
                if i not in left:
                    left.add(i)
                    queue.append(i)
    assert all(j in right for i in left for j in neighbors[i])
    assert len(test) - len(left) + len(right) == len(test) - len(missing)
    return len(missing)


def evaluate(version):
    folds, all_ids = [], []
    for index in range(5):
        labels, scores, test, draws, threshold, baseline, provenance = load_fold(version, index)
        assert labels[tuple(test.T)].all()
        all_ids.extend(np.ravel_multi_index(test.T, labels.shape))
        for batches in draws.values():
            assert batches.shape == (10, len(test), 3)
            for ids in batches:
                assert not labels[tuple(ids.T)].any() and len(np.unique(ids, axis=0)) == len(test)
        uniform = expected(scores[tuple(test.T)], [(len(test), scores[~labels])], threshold)
        np.testing.assert_allclose([uniform["expected_auc"], uniform["expected_f1"]],
                                   [baseline["expected_auc"], baseline["expected_draw_f1"]], atol=1e-10, rtol=0)
        variants = {name: audit_axis(labels, scores, test, draws, threshold, axis)
                    for axis, name in enumerate(("replace_miRNA", "replace_disease", "replace_type"))}
        mixed = {p: [unmatched_mixed(test, ids) for ids in batches] for p, batches in draws.items()}
        for p, deficits in mixed.items():
            assert all(np.all(np.array(deficits) <= r["archived_min_replacements"][p]) for r in variants.values())
        folds.append(dict(fold=index, positives=len(test), threshold=threshold, **provenance,
                          uniform=uniform, variants=variants, mixed_unmatched=mixed))
    np.testing.assert_array_equal(np.sort(all_ids), np.flatnonzero(labels))
    summary = {}
    for name in ("uniform", *folds[0]["variants"]):
        rows = [f["uniform"] if name == "uniform" else f["variants"][name] for f in folds]
        row = {}
        if all("expected_auc" in r for r in rows):
            row.update({k: float(np.mean([r[k] for r in rows])) for k in ("expected_auc", "expected_f1")})
        if name != "uniform":
            row["deficits_per_fold"] = [r["deficit"] for r in rows]
            row["minimum_replacements_in_any_draw"] = {
                p: min(min(r["archived_min_replacements"][p]) for r in rows) for p in draws}
        summary[name] = row
    summary["mixed_unmatched_range"] = {
        p: [int(fn([v for f in folds for v in f["mixed_unmatched"][p]])) for fn in (min, max)]
        for p in draws}
    return dict(positives=len(all_ids), summary=summary, folds=folds)


if __name__ == "__main__":
    check_small()
    for version in ("v20", "v32"):
        result = evaluate(version)
        write_json(HERE / f"evidence/table4-{version}/single-coordinate-negatives.json", result)
        print(version, result["summary"], flush=True)
