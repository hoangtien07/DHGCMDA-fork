"""Recompute GCAEMDA S5 from MeSH trees and project identified v2 disease IDs."""
import argparse
import io
import json
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np

from audit_release import ROOT, REVISION
from check_large_case_axes import HASHES, disease_key, indexed_csv, xlsx_rows
from check_release_anchors import names_by_id, release_file

PACKAGE = ROOT / "faithful_repro/colab_package_f0_selection_20261115"
sys.path.insert(0, str(PACKAGE / "src"))
from semantic import disease_dv_tree

TREE_2020 = "5b0a44beff14d101afcecdddb13e51a47d29e94eb6e370599b2a9af18710293b"
TREE_2019 = "e91914166058e0440a697930a04148482f39672f70ec6046ccbec8a8c7785c09"


def checked(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Input SHA-256 mismatch: {path}")
    return data


def trees(content, separator):
    positions = defaultdict(list)
    labels = {}
    for line in content.decode("utf-8").splitlines():
        name, position = line.rsplit(separator, 1)
        assert position not in labels
        labels[position] = [name.lower()]
        positions[name.lower()].append(position)
    return positions, labels


def score(names, positions, labels):
    profiles = [disease_dv_tree(positions.get(n, []), labels) for n in names]
    matrix = np.eye(len(names))
    for i, (mass_i, a) in enumerate(profiles):
        if a:
            assert sum(a.values()) == mass_i
        for j in range(i):
            mass_j, b = profiles[j]
            numerator = sum(a[k] + b[k] for k in a.keys() & b.keys())
            matrix[i, j] = matrix[j, i] = numerator / (mass_i + mass_j)
    return matrix


def independent(names, positions, labels, use_max=False):
    # Visit each path once. Distinct positions with the same heading may
    # contribute different weights. Keep position order until the name join.
    rows = []
    for name in names:
        by_position = {}
        for pos in positions.get(name, []):
            path = pos.split(".")
            for depth in range(len(path)):
                prefix = ".".join(path[:len(path) - depth])
                by_position[prefix] = max(by_position.get(prefix, 0), 2.0 ** -depth)
        weights = {}
        for prefix, value in by_position.items():
            heading = labels[prefix][0]
            if use_max:
                weights[heading] = max(weights.get(heading, 0), value)
            else:
                weights.setdefault(heading, value)
        rows.append(weights)
    axis = {key: i for i, key in enumerate(sorted({k for row in rows for k in row}))}
    weights = np.zeros((len(rows), len(axis)))
    for i, row in enumerate(rows):
        for key, value in row.items():
            weights[i, axis[key]] = value
    overlap = weights @ (weights > 0).T
    total = weights.sum(axis=1)
    denom = total[:, None] + total
    out = np.divide(overlap + overlap.T, denom, out=np.zeros_like(denom), where=denom > 0)
    np.fill_diagonal(out, 1)
    return out


def compare(predicted, target):
    assert target.shape == predicted.shape
    idx = np.triu_indices(len(target), 1)
    p, t = predicted[idx], target[idx]
    error = abs(p - t)
    return dict(cells=target.size, max_abs_all=float(np.max(abs(predicted - target))),
                distinct_pairs=t.size, reference_positive=int((t > 0).sum()),
                mismatch_pairs=int((error > 1e-12).sum()),
                mismatch_reference_positive=int(((t > 0) & (error > 1e-12)).sum()),
                false_positive_support=int(((p > 0) & (t == 0)).sum()),
                false_negative_support=int(((p == 0) & (t > 0)).sum()),
                mean_abs_pairs=float(error.mean()), above_1e_6=int((error > 1e-6).sum()))


def main(tree_file, supplements, matrix_file):
    names = [r[0].strip().lower() for r in xlsx_rows(
        checked(supplements / "pcbi.1009655.s003.xlsx", HASHES[2]), "Sheet1 (3)")[1:]]
    target = np.asarray(xlsx_rows(checked(supplements / "pcbi.1009655.s005.xlsx", HASHES[4]),
                                  "Sheet3"), dtype=float)
    assert target.shape == (591, 591) and len(set(names)) == len(names) == 591
    np.testing.assert_array_equal(target, target.T)
    positions, labels = trees(checked(tree_file, TREE_2020), "\t")
    missing = [n for n in names if n not in positions]
    assert missing == ["infection"]
    predicted = score(names, positions, labels)
    np.testing.assert_array_equal(predicted, independent(names, positions, labels))
    np.testing.assert_allclose(predicted, target, atol=1e-12, rtol=0)
    release = indexed_csv("dis_sem_sim_2.0.csv", (591, 591))
    np.testing.assert_allclose(predicted, release, atol=1e-12, rtol=0)

    older = trees(checked(PACKAGE / "inputs/mtrees2019.bin", TREE_2019), ";")
    assert all(n in older[0] for n in names)
    alternative = ["infections" if n == "infection" else n for n in names]
    controls = dict(mesh2019=compare(score(names, *older), target),
                    maximum_per_heading=compare(independent(names, positions, labels, use_max=True), target),
                    pluralize_infection=compare(score(alternative, positions, labels), target))

    dictionary = names_by_id("disease name.xls")
    normalized = defaultdict(list)
    for n in positions:
        normalized[disease_key(n)].append(n)
    ids, headings, unresolved, normalized_matches = [], [], {}, {}
    for i, n in sorted(dictionary.items()):
        choices = [n] if n in positions else normalized.get(disease_key(n), [])
        if len(choices) != 1:
            unresolved[i] = n
            continue
        heading, = choices
        if n != heading:
            normalized_matches[i] = [n, heading]
        ids.append(i)
        headings.append(heading)
    assert len(ids) + len(unresolved) == len(dictionary) == 383
    sub = score(headings, positions, labels)
    np.testing.assert_array_equal(sub, independent(headings, positions, labels))
    if matrix_file:
        np.savez_compressed(matrix_file, release_id_1based=np.array(ids, dtype=np.int32),
                            mesh_heading=np.array(headings), similarity=sub)
    selection = np.ix_(np.array(ids) - 1, np.array(ids) - 1)
    runtime = {f: compare(sub, np.loadtxt(io.BytesIO(release_file(f)))[selection])
               for f in ["D_SSM1.txt", "D_SSM2.txt"]}
    return dict(release=REVISION, tree2020_sha256=TREE_2020, s3_sha256=HASHES[2],
                s5_sha256=HASHES[4], s5=compare(predicted, target),
                release_large=compare(predicted, release), missing=missing, controls=controls,
                v20=dict(included=len(ids), distinct_headings=len(set(headings)),
                         normalized_matches=normalized_matches, unresolved=unresolved, runtime=runtime))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path, help="pinned sdsp mtrees2020.txt")
    parser.add_argument("supplements", type=Path, help="folder containing GCAEMDA S3 and S5")
    parser.add_argument("--matrix", type=Path, help="write the identified v2.0 submatrix")
    args = parser.parse_args()
    print(json.dumps(main(args.tree, args.supplements, args.matrix), indent=2))
