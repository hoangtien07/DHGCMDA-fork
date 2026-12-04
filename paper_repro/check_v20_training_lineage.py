"""Compare the pinned v2 triples with named TDRC matrices and the numeric RBMMMDA supplement."""
import argparse
import hashlib
import io
import json
from itertools import permutations, product
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import xlrd
from scipy.optimize import linear_sum_assignment

from audit_release import git
from check_historical_case_labels import disease_key
from check_release_anchors import names_by_id, release_file


def named_tdrc(release):
    mi, dis = names_by_id("miRNA name.xls"), names_by_id("disease name.xls")
    released = [{(mi[m], disease_key(dis[d])) for m, d, t in release if t == code}
                for code in range(1, 5)]
    archive = git("show", "479abfe:faithful_repro/lit/TDRC/datav2.zip")
    prefix = "datav2.0/datav2.0/"
    tdrc = []
    with ZipFile(io.BytesIO(archive)) as z:
        ms = z.read(prefix + "miRNA_name_of_type_data.txt").decode().lower().splitlines()
        ds = [disease_key(s) for s in z.read(prefix + "disease_name_of_type_data.txt").decode().splitlines()]
        assert len(ms) == len(set(ms)) == 324 and len(ds) == len(set(ds)) == 169
        for t in range(1, 5):
            matrix = np.loadtxt(io.BytesIO(z.read(prefix + f"Type{t}_matrix.csv")), delimiter=",")
            assert matrix.shape == (len(ms), len(ds)) and np.isin(matrix, [0, 1]).all()
            tdrc.append({(ms[m], ds[d]) for m, d in np.argwhere(matrix)})
    overlap = np.array([[len(a & b) for b in released] for a in tdrc])
    totals = sorted((sum(int(overlap[t, p[t]]) for t in range(4)), p)
                    for p in permutations(range(4)))
    highest, mapping = totals[-1]
    cases = {}
    for disease in ("breast neoplasms", "carcinoma hepatocellular"):
        a = {(m, t) for t, group in enumerate(tdrc) for m, d in group if d == disease}
        b = {(m, t) for t, code in enumerate(mapping) for m, d in released[code] if d == disease}
        cases[disease] = [len(a), len(b), len(a & b)]
    return dict(overlap=overlap.tolist(), matched=highest, second=totals[-2][0],
                tdrc_to_release=[k + 1 for k in mapping], named_release=sum(map(len, released)),
                named_tdrc=sum(map(len, tdrc)), cases=cases)


def as_tensor(rows, shape):
    axes = [np.unique(rows[:, axis], return_inverse=True) for axis in (0, 1)]
    x = np.zeros(shape)
    x[axes[0][1], axes[1][1], rows[:, 2] - 1] = 1
    assert x.sum() == len(rows)
    return x, [a[0] for a in axes]


def assignment_max(cost):
    """Check the assignment value against feasible integer row and column prices."""
    cost = np.asarray(cost, dtype=np.int64)
    rows, cols = linear_sum_assignment(cost, maximize=True)
    assert cost.shape == (len(rows), len(rows)) and np.array_equal(rows, np.arange(len(rows)))
    matched = cost[rows, cols]
    gains = cost[:, cols] - matched
    prices = np.zeros(len(rows), dtype=np.int64)
    for _ in rows:
        updated = (gains + prices).max(axis=1)
        if np.array_equal(updated, prices):
            break
        prices = updated
    column_prices = matched - prices  # in matched column order
    assert np.all(prices[:, None] + column_prices >= cost[:, cols])
    assert prices.sum() + column_prices.sum() == matched.sum()
    return int(matched.sum())


def fixed_blocks(tensor, fixed_m, fixed_d):
    """Split triples by whether their miRNA and disease have fixed images."""
    free_m = np.setdiff1d(np.arange(tensor.shape[0]), fixed_m)
    free_d = np.setdiff1d(np.arange(tensor.shape[1]), fixed_d)
    return (tensor[fixed_m][:, fixed_d], tensor[free_m][:, fixed_d],
            tensor[fixed_m][:, free_d].swapaxes(0, 1), tensor[free_m][:, free_d])


def exact_bound(a, b, caps, old_ids, new_ids):
    # IDs and type subsets are a certificate for these two pinned datasets.
    def excluding(axis, old, new, types):
        i, = np.flatnonzero(old_ids[axis] == old)
        j, = np.flatnonzero(new_ids[axis] == new)
        mask = np.isin(np.arange(1, 5), types)
        cost = caps[axis][:, :, mask].sum(axis=2)
        cost[i, j] = -int(a.sum()) - 1
        return assignment_max(cost) + assignment_max(caps[1-axis][:, :, ~mask].sum(axis=2))

    anchors = [(0, 40, 14, (1, 2, 3, 4)), (1, 18, 145, (1, 2)), (1, 20, 364, (1, 2, 3, 4))]
    without = [excluding(*anchor) for anchor in anchors]
    blocks = []
    for tensor, axes, field in [(a, old_ids, 1), (b, new_ids, 2)]:
        fixed = [[int(np.flatnonzero(ids == row[field]).item()) for row in anchors if row[0] == axis]
                 for axis, ids in enumerate(axes)]
        blocks.append(fixed_blocks(tensor, *fixed))
    (ac, am, ad, af), (bc, bm, bd, bf) = blocks
    # For free/free triples, charge RB types 1-3 to miRNA assignments and type 4 to diseases.
    parts = [int((ac * bc).sum())]
    for left, right, degrees_a, degrees_b in [
        (am, bm, af[:, :, :3].sum(axis=1), bf[:, :, :3].sum(axis=1)),
        (ad, bd, af[:, :, 3:].sum(axis=0), bf[:, :, 3:].sum(axis=0)),
    ]:
        known_end = left.reshape(len(left), -1) @ right.reshape(len(right), -1).T
        free_end = np.minimum(degrees_a[:, None, :], degrees_b[None, :, :]).sum(axis=2)
        parts.append(assignment_max(known_end + free_end))
    diseases = {old: (new, excluding(1, old, new, (1, 2, 3, 4))) for old, new in [(3, 50), (2, 59)]}
    return max(*without, sum(parts)), without, parts, diseases


def numeric_rb(release, path):
    content = path.read_bytes()
    assert hashlib.sha256(content).hexdigest() == "ae6e3c79714237c1f1eb5b362ffeebec1d184725bec13dfb8b49163900545f00"
    sheet = xlrd.open_workbook(file_contents=content).sheet_by_index(0)
    rb = np.asarray([sheet.row_values(i) for i in range(sheet.nrows)], dtype=int)
    shape = tuple(max(len(np.unique(x[:, k])) for x in (rb, release)) for k in (0, 1)) + (4,)
    a, old_ids = as_tensor(rb, shape)
    b, new_ids = as_tensor(release, shape)
    profiles = [(a.sum(axis), b.sum(axis)) for axis in (1, 0)]

    # Each matched edge consumes a count at both ends in its own type.
    bounds = []
    for perm in permutations(range(4)):
        caps = [np.minimum(x[:, None, :], y[:, perm][None, :, :]) for x, y in profiles]
        upper = min(assignment_max(c.sum(2)) for c in caps)
        bounds.append((upper, perm))
    bounds.sort(reverse=True)
    _, perm = bounds[0]
    assert perm == (3, 0, 1, 2)  # RB types used by the fixed-block certificate below.
    b = b[:, :, perm]
    caps = [np.minimum(x[:, None, :], y[:, perm][None, :, :]) for x, y in profiles]
    # Allocate each type wholly to one axis, then add the two valid bounds.
    axis_bounds = []
    for bits in product((False, True), repeat=4):
        mask = np.array(bits)
        axis_bounds.append(assignment_max(caps[0][:, :, mask].sum(2)) +
                           assignment_max(caps[1][:, :, ~mask].sum(2)))
    upper = min(axis_bounds)

    # Alternate assignments with the other axis fixed. Only a constructive lower bound.
    rng = np.random.default_rng(1234)
    def assign(cost):
        return linear_sum_assignment(cost + 1e-5 * rng.random(cost.shape), maximize=True)[1]

    best = -1
    for _ in range(4):
        d = assign(caps[1].sum(2))
        for _step in range(5):
            m = assign(a.reshape(shape[0], -1) @ b[:, d].reshape(shape[0], -1).T)
            d = assign(a.swapaxes(0, 1).reshape(shape[1], -1) @
                       b[m].swapaxes(0, 1).reshape(shape[1], -1).T)
            score = int((a * b[m][:, d]).sum())
            if score > best:
                best, witness_m, witness_d = score, m.copy(), d.copy()
    # Verify on the original integer rows, independently of the dense overlap calculation.
    maps = [dict(zip(ids.tolist(), new[p[:len(ids)]].tolist(), strict=True))
            for ids, new, p in zip(old_ids, new_ids, (witness_m, witness_d), strict=True)]
    mapped = {(maps[0][m], maps[1][d], perm[t - 1] + 1) for m, d, t in rb}
    released = set(map(tuple, release))
    assert len(mapped & released) == best
    certified, without, parts, diseases = exact_bound(a, b, caps, old_ids, new_ids)
    assert bounds[1][0] < best == certified <= upper
    cases = {}
    for old, (new, excluded_upper) in diseases.items():
        assert excluded_upper < best and maps[1][old] == new
        old_case = {key for key in mapped if key[1] == new}
        new_case = {key for key in released if key[1] == new}
        cases[old] = dict(release_id=new, upper_if_excluded=excluded_upper,
                          rb=len(old_case), release=len(new_case), witness_matches=len(old_case & new_case))
    # Both release IDs occur in the witness. Swapping them preserves the whole score.
    twins = (144, 253)
    assert set(twins) <= set(maps[0].values())
    profiles = [{(d, t) for m, d, t in released if m == i} for i in twins]
    assert len(profiles[0]) == 4 and profiles[0] == profiles[1]
    return dict(rb_active=[len(ids) for ids in old_ids], release_active=[len(ids) for ids in new_ids],
                rb_to_release=[i + 1 for i in perm], witness_overlap=best, upper_overlap=certified,
                degree_upper=upper, upper_without_each_anchor=without, fixed_block_bounds=parts, cases=cases,
                largest_upper_other_permutations=bounds[1][0], interchangeable_release_mirna_ids=twins,
                witness_id_maps=maps)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rb-xls", type=Path, help="srep13877-s5.xls (Supplementary Table 4)")
    args = parser.parse_args()
    raw = release_file("multi_all_mirna_disease_pairs_without_negative.csv")
    release = np.loadtxt(io.BytesIO(raw), delimiter=",", dtype=int)
    result = {"tdrc": named_tdrc(release)}
    if args.rb_xls:
        result["rbmmmda"] = numeric_rb(release, args.rb_xls)
    print(json.dumps(result, indent=2))
