"""Measure shared source publications across the archived seed-42 triplet folds."""
import csv
import hashlib
import io
from collections import Counter, defaultdict

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from check_case_universes import SNAPSHOT, source
from check_table4_pooled_folds import load_fold
from check_v32_native_triplet import DATA, OUT, inputs, prep
from research_score import digest, write_json


def publications():
    with np.load(DATA) as data:
        labels = data["Y"].astype(bool)
        mir, diseases = [{s.strip().casefold(): i for i, s in enumerate(data[field])}
                         for field in ("mir_names", "dis_names")]
        assert tuple(data["type_names"]) == prep.SOURCE_TYPES
        assert (len(mir), len(diseases)) == labels.shape[:2]
    support = defaultdict(set)
    extra = set()
    hashes = {}
    for k, kind in enumerate(prep.SOURCE_TYPES):
        raw = source(f"faithful_repro/lit/cuilab_old/{kind}.txt")
        hashes[kind] = hashlib.sha256(raw).hexdigest()
        for row in csv.DictReader(io.StringIO(raw.decode("latin-1")), delimiter="\t"):
            m = mir.get(row["mir"].strip().casefold())
            d = diseases.get(row["disease"].strip().casefold())
            if m is None or d is None:
                continue
            key = (m, d, k)
            if labels[key]:
                assert row["pmid"].isdigit()
                support[key].add(int(row["pmid"]))
            else:
                extra.add(key)
    assert set(support) == set(map(tuple, np.argwhere(labels)))
    assert extra == {(201, 245, prep.SOURCE_TYPES.index("tissue"))}
    return labels, support, hashes


def totals(mask, hit):
    n = int(mask.sum())
    tp = int(hit[mask].sum())
    return dict(n=n, tp=tp, recall=tp / n if n else None)


def partition_constraints(support):
    # Triplets connected even indirectly by a chain of shared PMIDs must stay together.
    keys = sorted(support)
    vertices = {p: len(keys) + i for i, p in enumerate(sorted(set().union(*support.values())))}
    edges = [(i, vertices[p]) for i, key in enumerate(keys) for p in support[key]]
    left, right = np.asarray(edges).T
    n = len(keys) + len(vertices)
    graph = coo_matrix((np.ones(len(edges), dtype=bool), (left, right)), shape=(n, n))
    groups, labels = connected_components(graph, directed=False)
    assert np.array_equal(labels[left], labels[right])
    sizes = Counter(labels[:len(keys)])
    assert groups == len(sizes)
    # Allocate whole components largest first; verify every PMID belongs to one fold.
    loads = [0] * 5
    assigned = {}
    for component, size in sizes.most_common():
        fold = loads.index(min(loads))
        assigned[component] = fold
        loads[fold] += size
    owners = {}
    for i, key in enumerate(keys):
        for p in support[key]:
            assert owners.setdefault(p, assigned[labels[i]]) == assigned[labels[i]]
    big, size = sizes.most_common(1)[0]
    ids = np.array(keys, dtype=np.int16)
    outer = np.array([assigned[c] for c in labels[:len(keys)]], dtype=np.int8)
    class_counts = np.zeros((5, len(prep.SOURCE_TYPES)), dtype=int)
    np.add.at(class_counts, (outer, ids[:, 2]), 1)
    np.testing.assert_array_equal(class_counts.sum(axis=1), loads)
    assert max(loads) - min(loads) <= 1 and np.all(class_counts > 0)
    path = OUT / "publication-disjoint-outer-folds.npz"
    np.savez_compressed(path, triplets=ids, test_fold=outer, type_names=np.array(prep.SOURCE_TYPES))
    with np.load(path, allow_pickle=False) as z:
        np.testing.assert_array_equal(z["triplets"], ids)
        np.testing.assert_array_equal(z["test_fold"], outer)
    largest_types = np.bincount(ids[labels[:len(keys)] == big, 2], minlength=len(prep.SOURCE_TYPES))
    max_balanced = (len(keys) + 4) // 5
    return dict(components=groups, largest_triplets=size,
                largest_pmids=int(np.count_nonzero(labels[len(keys):] == big)),
                largest_ten=[n for _, n in sizes.most_common(10)], balanced_max=max_balanced,
                disjoint_fold_sizes=loads, type_order=list(prep.SOURCE_TYPES),
                largest_component_type_counts=largest_types.tolist(), fold_type_counts=class_counts.tolist(),
                assignment_file=path.name, assignment_sha256=digest(path))


def summarize(records):
    fold, kind, seen, multiple, shared, all_shared, other_pair, scalar, hit = np.asarray(records).T
    hit = hit.astype(bool)
    def compare(keep):
        return {key: totals(keep & (shared == flag), hit) for flag, key in enumerate(("none", "shared"))}

    counts = compare(np.ones(len(hit), dtype=bool))
    cells = []
    weighted = denominator = 0
    # Compare on common support, weighting each stratum by its pooled test size.
    for f, k, s, multi in sorted(set(zip(fold, kind, seen, multiple))):
        mask = (fold == f) & (kind == k) & (seen == s) & (multiple == multi)
        stats = compare(mask)
        a, b = stats["none"], stats["shared"]
        if a["n"] and b["n"]:
            weighted += int(mask.sum()) * (b["recall"] - a["recall"])
            denominator += int(mask.sum())
        cells.append(dict(fold=int(f), kind=prep.SOURCE_TYPES[k], pair_seen=bool(s), multiple_pmids=bool(multi), **stats))
    return dict(pooled=counts, by_fold=[compare(fold == f) for f in range(5)],
                by_type={k: compare(kind == i) for i, k in enumerate(prep.SOURCE_TYPES)},
                by_pair_seen={str(bool(s)): compare(seen == s) for s in range(2)},
                shared_all_pmids=int(all_shared.sum()), shared_on_another_pair=int(other_pair.sum()),
                shared_with_scalar_label=int(scalar.sum()), common_support_n=denominator,
                standardized_recall_difference=weighted / denominator, strata=cells)


def evaluate():
    labels, support, hashes = publications()
    records, covered, provenance = [], set(), []
    for f in range(5):
        scores, positives = load_fold("v32", f)
        _, ref, fold, _, target, _, _, _, split = inputs(f, 42)
        np.testing.assert_array_equal(ref, labels)
        np.testing.assert_array_equal(positives, np.flatnonzero(labels))
        test = [tuple(map(int, key)) for key in fold["test"]]
        np.testing.assert_array_equal(scores["ids"], np.ravel_multi_index(np.array(test).T, labels.shape))
        assert not covered.intersection(test) and scores["split"] == split["split_sha256"]
        covered.update(test)
        fit = {tuple(map(int, key)) for key in fold["train"]}
        assert not fit.intersection(test) and not fit.intersection(map(tuple, fold["val"]))
        fit_pairs = {key[:2] for key in fit}
        fit_by_pmid = defaultdict(set)
        scalar_pmids = set()
        scalar_targets = target.numpy()
        for m, d, k in fit:
            for pmid in support[m, d, k]:
                fit_by_pmid[pmid].add((m, d))
                if scalar_targets[m, d] == 1 + prep.RELEASE_TYPES.index(prep.SOURCE_TYPES[k]):
                    scalar_pmids.add(pmid)
        assert set(fit_by_pmid) == set().union(*(support[key] for key in fit))
        called = scores["pos"] >= scores["threshold"]
        test_pmids = set().union(*(support[key] for key in test))
        # For this fixed test, each fit triplet with any matching PMID must be omitted
        # if all its source citations stay attached and direct overlap is prohibited.
        remove = sum(not support[key].isdisjoint(test_pmids) for key in fit)
        for key, hit in zip(test, called, strict=True):
            pmids = support[key]
            common = pmids.intersection(fit_by_pmid)
            elsewhere = any(fit_by_pmid[p] - {key[:2]} for p in common)
            records.append((f, key[2], key[:2] in fit_pairs, len(pmids) > 1, bool(common), pmids == common,
                            elsewhere, bool(pmids & scalar_pmids), bool(hit)))
        provenance.append(dict(fold=f, split=scores["split"], scores=scores["source"], threshold=scores["threshold"],
                               fit_triplets=len(fit), fit_pmids=len(fit_by_pmid), test_triplets=len(test),
                               fit_triplets_sharing_test_pmids=remove))
    assert covered == set(support) and len(records) == len(covered) == 11748
    return dict(catalog_revision=SNAPSHOT, catalog_sha256=hashes, split_seed=42, folds=provenance,
                unique_pmids=len(set().union(*support.values())), pmids_per_triplet=dict(Counter(map(len, support.values()))),
                disjoint_partition=partition_constraints(support), **summarize(records))


if __name__ == "__main__":
    write_json(OUT / "publication-overlap.json", evaluate())
