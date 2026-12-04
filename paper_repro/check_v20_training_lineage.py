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


def numeric_rb(release, path):
    content = path.read_bytes()
    assert hashlib.sha256(content).hexdigest() == "ae6e3c79714237c1f1eb5b362ffeebec1d184725bec13dfb8b49163900545f00"
    sheet = xlrd.open_workbook(file_contents=content).sheet_by_index(0)
    rb = np.asarray([sheet.row_values(i) for i in range(sheet.nrows)], dtype=int)
    shape = tuple(max(len(np.unique(x[:, k])) for x in (rb, release)) for k in (0, 1)) + (4,)
    a, old_ids = as_tensor(rb, shape)
    b, new_ids = as_tensor(release, shape)
    profiles = [(a.sum(axis), b.sum(axis)) for axis in (1, 0)]

    def optimum(cost):
        i, j = linear_sum_assignment(cost, maximize=True)
        return int(cost[i, j].sum())

    # Each matched edge consumes a count at both ends in its own type.
    bounds = []
    for perm in permutations(range(4)):
        caps = [np.minimum(x[:, None, :], y[:, perm][None, :, :]) for x, y in profiles]
        upper = min(optimum(c.sum(2)) for c in caps)
        bounds.append((upper, perm))
    bounds.sort(reverse=True)
    _, perm = bounds[0]
    b = b[:, :, perm]
    caps = [np.minimum(x[:, None, :], y[:, perm][None, :, :]) for x, y in profiles]
    # Allocate each type wholly to one axis, then add the two valid bounds.
    axis_bounds = []
    for bits in product((False, True), repeat=4):
        mask = np.array(bits)
        axis_bounds.append(optimum(caps[0][:, :, mask].sum(2)) + optimum(caps[1][:, :, ~mask].sum(2)))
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
    assert len(mapped & set(map(tuple, release))) == best
    assert bounds[1][0] < best <= upper
    return dict(rb_active=[len(ids) for ids in old_ids], release_active=[len(ids) for ids in new_ids],
                rb_to_release=[i + 1 for i in perm], witness_overlap=best, upper_overlap=upper,
                largest_upper_other_permutations=bounds[1][0], witness_id_maps=maps)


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
