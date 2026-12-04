"""Bounds for top-15 typed case hits on the archived scores."""
import argparse
import csv
import hashlib
import io
import json
import re
from itertools import combinations, product

import numpy as np

from check_release_anchors import HERE, ROOT, git, names_by_id, release_file, triplets
from prepare_v32 import RELEASE_TYPES

SOURCE = "fcf3dbd"
TYPES = RELEASE_TYPES[:4]
K = 15


def binary_pairs():
    raw = np.loadtxt(io.BytesIO(release_file("all_mirna_disease_pairs.csv")), dtype=int, delimiter=",")
    grid = np.zeros((495, 383), dtype=bool)
    m, d, values = raw.T
    assert np.array_equal(np.sort(np.ravel_multi_index((m-1, d-1), grid.shape)), np.arange(grid.size))
    assert np.isin(values, [0, 1]).all()
    grid[m-1, d-1] = values
    edges = np.loadtxt(io.BytesIO(release_file("mirna-disease.txt")), dtype=int)
    assert set(map(tuple, edges)) == set(map(tuple, np.argwhere(grid) + 1))
    other = np.loadtxt(io.BytesIO(release_file("multi2_all_mirna_disease_pairs.csv")), dtype=int, delimiter=",")
    np.testing.assert_array_equal(other[:, :2], raw[:, :2])
    np.testing.assert_array_equal(other[:, 2] > 0, grid[m-1, d-1])
    assert grid.sum() == 5430 and all(grid[i-1, j-1] for i, j, _ in triplets(""))
    return grid


def bounds(scores, allowed, target):
    # Sort published rows first only when tied, yielding the best attainable prefix.
    prefix_hits, orders = [], []
    for t in range(4):
        ids = np.flatnonzero(allowed[:, t])
        order = ids[np.lexsort((ids, ~target[ids, t], -scores[ids, t]))]
        orders.append(order)
        prefix_hits.append(np.r_[0, target[order[:K], t].cumsum()])
    best = -1
    for a, b, c in product(range(K + 1), repeat=3):
        d = K - a - b - c
        if d < 0:
            continue
        quota = (a, b, c, d)
        hits = sum(int(h[q]) for h, q in zip(prefix_hits, quota))
        if hits > best:
            best, witness = hits, quota
    # Construct an actual global top 15 using one additive offset per type.
    adjusted = np.full(scores.shape, -np.inf)
    chosen = np.zeros(scores.shape, dtype=bool)
    for t, q in enumerate(witness):
        ids = orders[t]
        offset = scores[ids[q - 1], t] if q else scores[ids[0], t] + 1.
        adjusted[ids, t] = scores[ids, t] - offset
        chosen[ids[:q], t] = True
    assert chosen.sum() == K and adjusted[chosen].min() >= adjusted[~chosen].max()
    assert (chosen & target).sum() == best
    # Favorable ties also for the original unmodified scores.
    ids = np.flatnonzero(allowed.ravel())
    raw = ids[np.lexsort((ids, ~target.ravel()[ids], -scores.ravel()[ids]))[:K]]
    # Independently count the mandatory predecessors of any two published rows.
    required = []
    for m, t in np.argwhere(allowed & target):
        higher = np.flatnonzero(allowed[:, t] & (scores[:, t] > scores[m, t]))
        required.append({(j, t) for j in higher} | {(m, t)})
    slots_two = min(len(x | y) for x, y in combinations(required, 2))
    assert (best >= 2) == (slots_two <= K)
    return dict(eligible=int((allowed & target).sum()), raw_exact=int(target.ravel()[raw].sum()),
                upper_exact=best, witness_counts=list(witness), minimum_slots_for_two=slots_two)


def existence_bounds(scores, existence, allowed, target, *, include_positions=False):
    """Enumerate published subsets whose mandatory predecessors fit in the top K."""
    required = {}
    positions = []
    for m, t in np.argwhere(allowed & target):
        v = scores[:, t]
        dominates = ((v >= v[m]) & (existence >= existence[m])
                     & ((v > v[m]) | (existence > existence[m])))
        group = {(int(i), int(t)) for i in np.flatnonzero(allowed[:, t] & dominates)}
        group.add((int(m), int(t)))
        if include_positions:
            positions.append(dict(mirna_id=int(m + 1), type_id=int(t + 1), earliest_rank=len(group)))
        if len(group) <= K:
            required[int(m), int(t)] = group

    mandatory = set()
    count = 0
    for size in range(1, len(required) + 1):
        for subset in combinations(required, size):
            closure = set().union(*(required[key] for key in subset))
            if len(closure) <= K:
                mandatory, count = closure, size
                break
        else:
            break

    # Complete the predecessor-closed subset using a strictly increasing score.
    ids = np.flatnonzero(allowed)
    product_score = (scores * existence[:, None]).ravel()
    assert np.all(scores[allowed] > 0) and np.all(existence > 0)
    order = ids[np.lexsort((ids, ~target.ravel()[ids], -product_score[ids]))]
    product_hits = int(target.ravel()[order[:K]].sum())
    chosen = set(mandatory)
    for i in order:
        if len(chosen) == K:
            break
        chosen.add(tuple(map(int, np.unravel_index(i, scores.shape))))
    assert len(chosen) == K and sum(target[key] for key in chosen) == count >= product_hits
    # Verify a numerical witness. Equal coordinate pairs may tie at the cutoff.
    witness = np.full_like(scores, -np.inf)
    for m, t in zip(*np.where(allowed)):
        same = np.flatnonzero(allowed[:, t] & (existence == existence[m]) & (scores[:, t] == scores[m, t]))
        selected = sum((i, t) in chosen for i in same)
        base = product_score[m * scores.shape[1] + t]
        if selected == len(same):
            witness[m, t] = base
        elif selected == 0:
            witness[m, t] = -1 / base
        else:
            witness[m, t] = 0
    for m, t in zip(*np.where(allowed)):
        higher = (allowed[:, t] & (existence >= existence[m]) & (scores[:, t] >= scores[m, t])
                  & ((existence > existence[m]) | (scores[:, t] > scores[m, t])))
        assert np.all(witness[higher, t] > witness[m, t])
    chosen_mask = np.zeros_like(allowed)
    for key in chosen:
        chosen_mask[key] = True
    assert witness[chosen_mask].min() >= witness[allowed & ~chosen_mask].max()
    # If each miRNA keeps only its best type, every dominating miRNA still
    # consumes a slot, possibly under a different type. This is a necessary bound.
    distinct_upper = 0
    for size in range(1, len(required) + 1):
        for subset in combinations(required, size):
            if len({m for m, _ in subset}) != size:
                continue
            if len({m for key in subset for m, _ in required[key]}) <= K:
                distinct_upper = size
                break
        else:
            break
    product_matrix = np.where(allowed, scores * existence[:, None], -np.inf)
    row_best = product_matrix.max(axis=1)
    matching = (target & allowed & (product_matrix == row_best[:, None])).any(axis=1)
    eligible_rows = np.flatnonzero(allowed.any(axis=1))
    unique_order = eligible_rows[np.lexsort((eligible_rows, ~matching[eligible_rows], -row_best[eligible_rows]))]
    distinct_product = int(matching[unique_order[:K]].sum())
    assert distinct_product <= distinct_upper
    result = dict(eligible=int((allowed & target).sum()), upper_exact=count, product_exact=product_hits,
                distinct_mirna_upper_bound=distinct_upper, distinct_mirna_product_exact=distinct_product,
                witness_top15_ids=sorted([m + 1, t + 1] for m, t in chosen))
    if include_positions:
        result["individual_rank_lower_bounds"] = positions
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--existence", action="store_true", help="use existence and type scores together")
    parser.add_argument("--historical-types", action="store_true",
                        help="read channels 3 and 4 as genetics and target, respectively")
    parser.add_argument("--binary-candidates", action="store_true",
                        help="partition previously unrecorded triplets by known binary pair status")
    args = parser.parse_args()
    types = ("circulation", "epigenetics", "genetics", "target") if args.historical_types else TYPES
    with (HERE / "evidence/release-reproduction/case-ledger.csv").open(encoding="utf-8") as f:
        ledger = list(csv.DictReader(f))
    paper = (ROOT / "_pdf_text/p34.txt").read_text(encoding="utf-8")
    assert [(r["mirna"], r["kind"]) for r in ledger] == re.findall(
        r"^(hsa-\S+)\s+(\w+)\s+(?:\d+|unconfirmed)\s*$", paper, re.MULTILINE)
    reverse = {name: i for i, name in names_by_id("miRNA name.xls").items()}
    diseases = names_by_id("disease name.xls")
    masks = {"all": (), "standard_unknown": triplets(""), "case_unknown": triplets("_forcasestudy")}
    if args.binary_candidates:
        grid = binary_pairs()
        masks = {"binary_unknown": (), "binary_known_type_unknown": masks["standard_unknown"]}
    paths = git("ls-tree", "-r", "--name-only", SOURCE, "results").decode().splitlines()
    tensors = [p for p in paths if p.endswith("/case_study_score.npy")]
    history = git("rev-list", "--objects", SOURCE, "--", "results/case_study_score.npy",
                  ":(glob)results/**/case_study_score.npy").decode().splitlines()
    blobs = {line.split()[0] for line in history if line.endswith("/case_study_score.npy")}
    assert blobs == {git("rev-parse", f"{SOURCE}:{p}").decode().strip() for p in tensors}
    result = {}
    for path in tensors:
        content = git("show", f"{SOURCE}:{path}")
        tensor = np.load(io.BytesIO(content))
        assert tensor.shape == (495, 383, 5) and np.isfinite(tensor).all()
        tables = {}
        for table in ("5", "6"):
            rows = [r for r in ledger if r["table"] == table]
            assert len(rows) == K
            disease_id, = {int(r["disease_id"]) for r in rows}
            scores = tensor[:, disease_id-1, 1:].astype(np.float64)
            target = np.zeros(scores.shape, dtype=bool)
            for r in rows:
                m = reverse.get(r["mirna"])
                assert diseases[disease_id] == r["disease"] and str(m or "") == r["mirna_id"]
                if m is not None:
                    target[m-1, types.index(r["kind"])] = True
            tables[table] = {}
            for name, known in masks.items():
                allowed = np.ones(scores.shape, dtype=bool)
                for m, disease, t in known:
                    if disease == disease_id:
                        allowed[m-1, t-1] = False
                if args.binary_candidates:
                    present = grid[:, disease_id-1, None]
                    allowed &= ~present if name == "binary_unknown" else present
                if args.existence:
                    existence = tensor[:, disease_id-1, 0].astype(np.float64)
                    tables[table][name] = existence_bounds(scores, existence, allowed, target,
                                                           include_positions=args.binary_candidates)
                else:
                    tables[table][name] = bounds(scores, allowed, target)
                if args.binary_candidates:
                    cell = tables[table][name]
                    cell["candidate_triplets"] = int(allowed.sum())
                    cell["eligible_paper_ranks"] = [int(r["listed_rank"]) for r in rows if r["mirna_id"]
                                                    and allowed[int(r["mirna_id"])-1, types.index(r["kind"])]]
                    assert len(cell["eligible_paper_ranks"]) == cell["eligible"]
        result[path] = dict(sha256=hashlib.sha256(content).hexdigest(), tables=tables)
    print(json.dumps(dict(source=SOURCE, types=types, tensors=result), indent=2))


if __name__ == "__main__":
    main()
