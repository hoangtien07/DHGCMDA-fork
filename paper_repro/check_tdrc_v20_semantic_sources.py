"""Test historical TDRC inputs and named candidate matrices against the observed v2.0 block."""
import argparse
import csv
import hashlib
import io
import subprocess
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from check_historical_case_labels import disease_key
from check_release_anchors import names_by_id, release_file
from check_s5_semantic import PACKAGE, TREE_2019, checked, independent, trees
from check_v20_view_lineage import read_source
from check_v32_disease_ids import tdrc
from research_score import HERE, digest, write_json


def compare(names, target, axis, candidate, count_by_name=False):
    by_name = defaultdict(list)
    for i, name in enumerate(axis):
        by_name[disease_key(name)].append(i)
    selected = [(i, by_name[disease_key(n)][0]) for i, n in enumerate(names)
                if len(by_name[disease_key(n)]) == 1]
    projected = np.full_like(target, np.nan)
    rows, cols = np.array(selected).T
    projected[np.ix_(rows, rows)] = candidate[np.ix_(cols, cols)]
    np.testing.assert_allclose(projected, projected.T, rtol=0, atol=1e-12)
    mask = np.triu(np.isfinite(target) & np.isfinite(projected), 1)
    err = np.abs(projected[mask] - target[mask])
    nz = target[mask] > 0
    i, j = np.unravel_index(np.argmax(np.where(mask, np.abs(projected - target), -1)), target.shape)
    mismatch = mask & (np.abs(projected - target) > 1e-9)
    degree = mismatch.sum(0) + mismatch.sum(1)
    result = dict(unique_mapped_known=int(np.isfinite(target.diagonal()[rows]).sum()),
                missing_rows_with_unique_name=[names[i] for i in rows if np.isnan(target[i, i])],
                duplicate_candidates={n: by_name[disease_key(n)] for n in names if len(by_name[disease_key(n)]) > 1},
                pairs=len(err), nonzero=int(nz.sum()), agree_1e9=int((err <= 1e-9).sum()),
                agree_nonzero_1e9=int((err[nz] <= 1e-9).sum()), disagree_1e6=int((err > 1e-6).sum()),
                max_abs=float(err.max()), example=dict(names=[names[i], names[j]], target=float(target[i,j]),
                                                       candidate=float(projected[i,j])))
    if count_by_name:
        result["mismatches_per_name"] = {n: int(v) for n, v in zip(names, degree) if v}
    return result


def historical_trees(cache):
    def records(root, name, sha):
        blob = read_source(cache, root + name, sha)
        table = csv.DictReader(io.StringIO(blob.decode("utf-8-sig")))
        table.fieldnames = [k.strip("`") for k in table.fieldnames]
        return table
    for version, revision, desc_sha, filename, tree_sha in (
        ("snapshot2015", "2e3821e1af6477141606d030a6239778fdbd14d7",
         "bc63c8c69000919bb7b12c50d8e1e40f0f9859336eef349868c560c346cc69ba",
         "mesh_tree_x_descriptor.csv", "3a400d53e1e55fbe6077f8c171238369a23bab81118d2474eea51ee8d5ce42f8"),
        ("2017", "cf0b53c559da6326bef20fe83b8dc61eb6d9d856",
         "a0f4446dee8536baf8e99ad23ebfab1c5046b450ef81ddde316725c604cb00d8",
         "mesh_tree.csv", "69af605820e3608a026dcd9bc96e477659c3faa0818ec37565b260b3e401bb03"),
    ):
        root = f"https://raw.githubusercontent.com/ilios/ilios/{revision}/src/Ilios/CoreBundle/Resources/dataimport/"
        desc = {r["mesh_descriptor_uid"]: r["name"] for r in records(root, "mesh_descriptor.csv", desc_sha)
                if r.get("deleted", "0") == "0"}
        tree = records(root, filename, tree_sha)
        content = "\n".join(desc[r["mesh_descriptor_uid"]] + ";" + r["tree_number"]
                            for r in tree if r["mesh_descriptor_uid"] in desc)
        yield version, trees(content.encode(), ";")
    url = ("https://raw.githubusercontent.com/italodovalle/polyphenols/"
           "6822ced08fe10e5463a3706eaac1b5bc5caba815/data/mtrees2018.bin")
    yield 2018, trees(read_source(cache, url, "c5a6779c4b2d65e8d88974f714484a001e821f8bd2214fb87b7c534f2c00f0d6"), ";")
    yield 2019, trees(checked(PACKAGE / "inputs/mtrees2019.bin", TREE_2019), ";")


def run(old_rar, nmc_rar, cache):
    path = HERE.parent / "faithful_repro/lit/TDRC/datav2.zip"
    prefix = "datav2.0/datav2.0/"
    with ZipFile(path) as archive:
        names = archive.read(prefix + "disease_name_of_type_data.txt").decode().splitlines()
        target = np.loadtxt(archive.open(prefix + "semantic_similarity_matrix.txt"))
        archive_hashes = {}
        for member in ["semantic_similarity_matrix.txt", *(f"Type{k}_matrix.csv" for k in range(1, 5))]:
            payload = subprocess.check_output(["tar", "-xOf", old_rar, "datav2.0/" + member])
            assert payload == archive.read(prefix + member)
            archive_hashes[member] = hashlib.sha256(payload).hexdigest()
    assert len(set(map(disease_key, names))) == len(names) == 169
    assert np.isfinite(target.diagonal()).sum() == 158
    candidates = {}
    ids, matrix = tdrc()
    candidates["tdrc_v32"] = compare(names, target, sorted(ids, key=ids.get), matrix)
    release = names_by_id("disease name.xls")
    for f in ("D_SSM1.txt", "D_SSM2.txt"):
        candidates[f] = compare(names, target, [release[i] for i in sorted(release)],
                                np.loadtxt(io.BytesIO(release_file(f))))
    wanted = {disease_key(n) for n in names}
    for year, (pos, labels) in historical_trees(cache):
        for branch in ("all", "C"):
            selected = {n: [p for p in paths if branch == "all" or p.startswith("C")] for n, paths in pos.items()}
            headings = [n for n, paths in selected.items() if paths and disease_key(n) in wanted]
            incomplete = {}
            for n in headings:
                absent = {p for path in selected[n] for p in [path, *ancestor_paths(path)] if p not in labels}
                if absent:
                    incomplete[n] = sorted(absent)
            headings = [n for n in headings if n not in incomplete]
            wang = independent(headings, selected, labels, use_max=True)
            detailed = branch == "C" and str(year) == "2017"
            candidates[f"mesh{year}_{branch}"] = dict(**compare(names, target, headings, wang, detailed),
                                                      incomplete_paths=incomplete)
            if branch == "C" and str(year) == "2017":
                # Independently identify the subset by tree membership, before comparing scores.
                dual = [n for n in headings if len(selected[n]) < len(pos[n])]
                single = [i for i, n in enumerate(headings) if n not in dual]
                candidates["mesh2017_C_only_headings"] = compare(names, target, [headings[i] for i in single],
                                                                 wang[np.ix_(single, single)])
                candidates["mesh2017_C"]["headings_with_other_branches"] = dual
                by_name = {disease_key(n): i for i, n in enumerate(names)}
                observed = [by_name[disease_key(headings[i])] for i in single]
                np.testing.assert_array_equal(wang[np.ix_(single, single)], target[np.ix_(observed, observed)])
    nmc = np.loadtxt(io.BytesIO(subprocess.check_output(["tar", "-xOf", nmc_rar, "data/MCD4/dis_sim.csv"])), delimiter=",")
    assoc = np.loadtxt(io.BytesIO(subprocess.check_output(["tar", "-xOf", nmc_rar, "data/MCD4/circulation.csv"])), delimiter=",")
    zero_ref = np.count_nonzero(np.triu((target == 0), 1))
    return dict(zip_sha256=digest(path), rar_archive_sha256=digest(old_rar),
                rar_revision="358297577556a29a67a1f2bda4ab2ffbfd0e267b", byte_identical_members=archive_hashes,
                known_pairs=158*157//2, known_zero_pairs=int(zero_ref), tolerance=1e-9,
                sources=dict(release="06f9ba3", tdrc_v32="18d165e", mesh2019_sha256=TREE_2019),
                candidates=candidates, nmcmda=dict(revision="f6941e3eff73f126eb86cfa294529a25ae639479",
                    archive_sha256=digest(nmc_rar), mcd4_disease_shape=list(nmc.shape),
                    mcd4_circulation_shape=list(assoc.shape), finite=bool(np.isfinite(nmc).all()),
                    zero_offdiagonal_pairs=int(np.count_nonzero(np.triu(nmc == 0, 1)))))


def ancestor_paths(path):
    while "." in path:
        path = path.rsplit(".", 1)[0]
        yield path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tdrc_rar", type=Path)
    parser.add_argument("nmcmda_rar", type=Path)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    write_json(HERE / "evidence/table4-v20/tdrc-semantic-sources.json", run(args.tdrc_rar, args.nmcmda_rar, args.cache))
