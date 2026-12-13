"""Minimum triplet exclusions for membership, and mask-independent order conflicts."""
import csv
import hashlib
import io
from collections import Counter
from itertools import combinations, permutations

import numpy as np

from check_case_rank_bounds import HERE, K, SOURCE, TYPES, git, names_by_id
from research_score import write_json


def dominates(a, b):
    return np.all(a >= b, axis=-1) & np.any(a > b, axis=-1)


def ordered_subset(ranks, conflicts):
    # Edges are independent across types. A subsequence is realizable iff it
    # contains no inverted dominance pair (equal coordinates may tie).
    for n in range(len(ranks), -1, -1):
        for group in combinations(ranks, n):
            if all((i, j) not in conflicts for i, j in combinations(group, 2)):
                return group


def score_above_anchors(points, anchors):
    # A point receives at least the level of every anchor it weakly dominates.
    # Along a strict dominance edge the active level strictly increases.
    scores = points.sum(axis=1) - 4
    for index, level in anchors:
        delta = points - points[index]
        mask = np.all(delta >= 0, axis=1)
        scores[mask] = np.maximum(scores[mask], level + delta[mask].sum(axis=1))
    return scores


def best_type_per_mirna(tensor, names, mapping):
    """Choose one winning type per miRNA, permitting an arbitrary miRNA mask."""
    disease = int(names[0]["disease_id"]) - 1
    ids = [int(r["mirna_id"]) - 1 for r in names]
    ranks = [int(r["listed_rank"]) for r in names]
    channels = [mapping[TYPES.index(r["kind"])] for r in names]
    points = tensor[ids, disease, :].astype(np.float64)
    assert len(set(ids)) == len(ids)
    prerequisites = [0] * len(ids)
    for j, ch in enumerate(channels):
        coords = points[:, [0, ch]]
        assert len(np.unique(coords, axis=0)) == len(ids)
        for i in np.flatnonzero(dominates(coords, coords[j])):
            # The winning score at i must exceed the winning score at j.
            prerequisites[i] |= 1 << j
    raw_hits = sum(points[i, ch] >= max(points[i, 1:]) for i, ch in enumerate(channels))
    for size in range(len(ids), -1, -1):
        for subset in combinations(range(len(ids)), size):
            pending = sum(1 << i for i in subset)
            sequence = []
            while pending:
                ready = [i for i in subset if pending & (1 << i) and not (pending & prerequisites[i])]
                if not ready:
                    break
                for i in ready:
                    pending ^= 1 << i
                    sequence.append(i)
            if not pending:
                columns = []
                for ch in range(1, 5):
                    anchors = [(i, 3 * level) for level, i in enumerate(sequence) if channels[i] == ch]
                    columns.append(score_above_anchors(points[:, [0, ch]], anchors))
                matrix = np.stack(columns, axis=1)
                assert all(matrix[i, channels[i] - 1] == max(matrix[i]) for i in subset)
                return dict(raw_hits=int(raw_hits), maximum=size, witness_ranks=[ranks[i] for i in subset])


def analyze(tensor, rows, mapping):
    d = int(rows[0]["disease_id"]) - 1
    names = [r for r in rows if r["mirna_id"]]
    closure = set()
    witness, inversions = [], []
    membership_scores, order_scores = {}, {}
    for k, kind in enumerate(TYPES):
        ch = mapping[k]
        points = tensor[:, d, :][:, [0, ch]].astype(np.float64)
        assert points.shape == (495, 2)
        assert np.all((points >= 0) & (points <= 1))
        group = {int(r["listed_rank"]): int(r["mirna_id"]) - 1 for r in names if r["kind"] == kind}
        assert len(np.unique(points[list(group.values())], axis=0)) == len(group)
        scores = score_above_anchors(points, [(m, 0) for m in group.values()])
        membership_scores.update({(ch, m): s for m, s in enumerate(scores)})
        edges = set()
        for i, m in group.items():
            closure.add((ch, m))
            closure.update((ch, int(x)) for x in np.flatnonzero(dominates(points, points[m])))
            for j, other in group.items():
                if i < j and dominates(points[other], points[m]):
                    edges.add((i, j))
        chosen = ordered_subset(sorted(group), edges)
        scores = score_above_anchors(points, [(group[i], 3 * (K - i)) for i in chosen])
        order_scores.update({i: scores[group[i]] for i in chosen})
        # Independently verify the maximum via longest subsequence of this
        # partial order by splitting at an inverted pair and deleting one end.
        def removal_count(ranks):
            for i, j in edges:
                if i in ranks and j in ranks:
                    return 1 + min(removal_count(ranks - {i}), removal_count(ranks - {j}))
            return 0
        assert len(chosen) + removal_count(set(group)) == len(group)
        witness.extend(chosen)
        inversions.extend(sorted(edges))
    # This many elements must precede or be among the mapped target rows.
    # At most 15 can remain. Removing only non-target members achieves the bound.
    targets = {(mapping[TYPES.index(r["kind"])], int(r["mirna_id"]) - 1) for r in names}
    assert len(targets) == len(names) and targets <= closure
    n_remove = max(0, len(closure) - K)
    removed = set(sorted(closure - targets)[:n_remove])
    assert len(removed) == n_remove and len(closure - removed) <= K
    sorted_items = sorted(membership_scores, key=lambda p: (membership_scores[p], p in targets), reverse=True)
    assert targets <= set([p for p in sorted_items if p not in removed][:K])
    ranks = sorted(witness)
    assert all(order_scores[i] > order_scores[j] for i, j in zip(ranks, ranks[1:]))

    # If a mask acts on miRNA identity, preserving one published type protects
    # every other type of the same miRNA. Remove the largest eligible groups first.
    protected = {m for _, m in targets}
    mandatory = sum(m in protected for _, m in closure)
    deleted_ids = None
    if mandatory <= K:
        counts = Counter(m for _, m in closure if m not in protected)
        deleted_ids = []
        remaining = len(closure)
        for m, count in counts.most_common():
            if remaining <= K:
                break
            remaining -= count
            deleted_ids.append(m)
        excluded_ids = set(deleted_ids)
        assert targets <= set([p for p in sorted_items if p[1] not in excluded_ids][:K])
    return dict(mapped=len(names), closure=len(closure), minimum_excluded=n_remove,
                protected_slots=mandatory, min_excluded_mirnas=None if deleted_ids is None else len(deleted_ids),
                one_type_per_mirna=best_type_per_mirna(tensor, names, mapping),
                compatible_printed_rows=len(witness), witness_ranks=sorted(witness),
                inverted_pairs=sorted(inversions))


def evaluate():
    ledger_path = HERE / "evidence/release-reproduction/case-ledger.csv"
    with ledger_path.open(encoding="utf-8") as stream:
        ledger = list(csv.DictReader(stream))
    names = {v: k for k, v in names_by_id("miRNA name.xls").items()}
    diseases = names_by_id("disease name.xls")
    for r in ledger:
        assert str(names.get(r["mirna"], "")) == r["mirna_id"] and diseases[int(r["disease_id"])] == r["disease"]
    paths = git("ls-tree", "-r", "--name-only", SOURCE, "results").decode().splitlines()
    results = []
    for path in (p for p in paths if p.endswith("/case_study_score.npy")):
        raw = git("show", f"{SOURCE}:{path}")
        tensor = np.load(io.BytesIO(raw), allow_pickle=False)
        assert tensor.shape == (495, 383, 5) and np.isfinite(tensor).all()
        entries = []
        for mapping in permutations(range(1, 5)):
            tables = {}
            for name in ("5", "6"):
                rows = [r for r in ledger if r["table"] == name]
                assert [int(r["listed_rank"]) for r in rows] == list(range(1, K + 1))
                tables[name] = analyze(tensor, rows, mapping)
            entries.append(dict(mapping=mapping, tables=tables))
        results.append(dict(path=path, sha256=hashlib.sha256(raw).hexdigest(), variants=entries))
    assert len(results) == 3
    return dict(source=SOURCE, types=TYPES, candidate_triplets=495 * len(TYPES),
                ledger_sha256=hashlib.sha256(ledger_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                ledger_hash_line_endings="LF", tables_page=19, selection_method_page=18,
                vor_sha256="da9ca17cbbd4659004adfdfd36f3a832a5abb2aad319107d13d1503f756ee42d",
                tensors=results)


if __name__ == "__main__":
    result = evaluate()
    write_json(HERE / "evidence/case-list-feasibility.json", result)
    for item in result["tensors"]:
        for t in ("5", "6"):
            v = [p["tables"][t] for p in item["variants"]]
            print(item["path"], t, v[0]["minimum_excluded"], v[0]["compatible_printed_rows"],
                  min(r["minimum_excluded"] for r in v), max(r["compatible_printed_rows"] for r in v))
