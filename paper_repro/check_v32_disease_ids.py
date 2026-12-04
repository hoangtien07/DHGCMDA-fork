"""Trace shared HMDD disease identifiers through SPLD, TDRC, and dated DO cross-references."""
import argparse
import csv
import io
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

from check_case_universes import source, spld
from check_v20_view_lineage import RAW, read_source
from check_v32_disease_paths import conflicts, heading_key, mesh2022, profile, similarity_csv, stats

DO_URL = (RAW + "DiseaseOntology/HumanDiseaseOntology/c378e0ac303c482a7957892a9e111fd1709b78fd/"
          "src/ontology/doid.obo")
DO_SHA = "1df933ad383752c82f51370e1ac80ac69701b32f2bc295cb67850976eb8489ac"
INPUTS = "faithful_repro/colab_package_f0_selection_20261115/inputs/"


def metadata(names):
    raw = defaultdict(set)
    data = source("HMDD_data/MDAv3.2/v3_alldata.txt").decode("utf-8", "surrogateescape")
    for row in csv.DictReader(io.StringIO(data), delimiter="\t", quoting=csv.QUOTE_NONE):
        raw[row["disease"].casefold()].add((row["mesh"], row["doid"]))
    book = load_workbook(io.BytesIO(source(INPUTS + "HMDDv3.xlsx")), read_only=True, data_only=True)
    try:
        workbook = defaultdict(set)
        rows = iter(book.worksheets[0].values)
        assert next(rows)[:4] == ("TERM", "DO", "ICD10CM", "MESH")
        for name, doid, _, mesh, *_ in rows:
            if name:
                workbook[name.casefold()].add(tuple("" if v in (None, "N/A") else v for v in (mesh, doid)))
    finally:
        book.close()
    records = {}
    for i, name in enumerate(names):
        matches = raw[name.casefold()]
        assert matches == workbook[name.casefold()] and len(matches) <= 1
        if matches:
            records[i], = matches
    return records


def tdrc():
    def table(filename):
        data = source("HMDD_data/TDRC_v3.2_processed/" + filename).decode("utf-8-sig")
        return list(csv.reader(io.StringIO(data)))
    names = table("di_name.csv")[1:]
    ids = [int(i) for i, _ in names]
    assert ids == list(range(len(names))) and len(set(n for _, n in names)) == len(names)
    rows = table("Dis_sim.csv")
    assert list(map(int, rows[0][1:])) == [int(r[0]) for r in rows[1:]] == ids
    matrix = np.asarray([r[1:] for r in rows[1:]], dtype=float)
    np.testing.assert_array_equal(matrix, matrix.T)
    return {n: int(i) for i, n in names}, matrix


def entry_terms(cache, wanted):
    base = RAW + "ilios/ilios/4bf4087097bb14b75688da403869a775e91e2070/config/dataimport/mesh_"
    def rows(table, digest):
        data = read_source(cache, base + table + ".csv", digest)
        return csv.DictReader(io.StringIO(data.decode()))
    terms = {r["mesh_term_id"]: r for r in rows("term",
        "7f6a3d63c65564e279a8a520f88600bb7c39ac4fef09d15b16c329c54d5de99f") if r["name"].casefold() in wanted}
    concepts = defaultdict(list)
    for r in rows("concept_x_term", "883fbf48cd8c50924f79ba746eb16db63d56b3ef0327025655713d461148f5bb"):
        if r["mesh_term_id"] in terms:
            concepts[r["mesh_concept_uid"]].append(terms[r["mesh_term_id"]])
    matches = defaultdict(list)
    for r in rows("descriptor_x_concept", "be3f1ec5c5aeea27c9848d7a13f9730a74931e96571f9d2d6a55f7f4b3a23405"):
        concept = r["mesh_concept_uid"]
        for term in concepts.get(concept, []):
            matches[term["name"].casefold()].append(dict(mesh=r["mesh_descriptor_uid"], concept=concept,
                                                         term=term["mesh_term_uid"]))
    return matches


def crosswalk_controls(cache, records, duplicates, names, matrix):
    ontology = {}
    for block in read_source(cache, DO_URL, DO_SHA).decode().split("\n[Term]\n")[1:]:
        lines = block.split("\n\n", 1)[0].splitlines()
        if "is_obsolete: true" in lines:
            continue
        xrefs = sorted(line.split()[1][5:] for line in lines if line.startswith("xref: MESH:"))
        for line in lines:
            if line.startswith(("id: DOID:", "alt_id: DOID:")):
                ontology[line.split()[1]] = xrefs
    rows = csv.DictReader(io.StringIO(source(INPUTS + "meshToID.csv").decode("utf-8-sig")))
    descriptors = {r["DescriptorUI"]: r["DescriptorName"].casefold() for r in rows}
    positions, labels = mesh2022(cache)
    def as_profile(headings):
        codes = sorted({code for n in headings for code in positions[n]})
        return profile([tuple(code.split(".")) for code in codes], labels)
    anchors = {i: as_profile([n.casefold()]) for i,n in enumerate(names) if n.casefold() in positions}
    entries = entry_terms(cache, {names[i].casefold() for i in duplicates})
    alternatives = []
    for i in duplicates:
        mesh, doid = records[i]
        refs = ontology.get(doid, [])
        terms = entries[names[i].casefold()]
        row = dict(id=i+1, doid=doid, found_in_do=doid in ontology, mesh_xrefs=refs, terms_2021=terms, tests=[])
        alternatives.append(row)
        extra = (set(refs) | {t["mesh"] for t in terms}) - {mesh}
        if not extra:
            continue
        others = [k for k in anchors if records.get(k, ("", ""))[0] != mesh and k != i]
        lookup = defaultdict(list)
        for k,l in combinations(others, 2):
            if matrix[k,l] > 0:
                lookup[heading_key(anchors[k], anchors[l])].append(matrix[k,l])
        for codes in sorted({(x,) for x in extra} | {tuple(sorted(extra | {mesh}))}):
            headings = [descriptors.get(code) for code in codes]
            test = dict(mesh_ids=codes, headings=headings)
            row["tests"].append(test)
            if not all(n in positions for n in headings):
                continue
            hyp = as_profile(headings)
            disagreements = 0
            errors = []
            for k in others:
                shared = bool(hyp.keys() & anchors[k].keys())
                observed = matrix[i,k]
                disagreements += int(shared != bool(observed))
                if shared and observed > 0:
                    values = lookup.get(heading_key(hyp, anchors[k]))
                    if values and max(values)-min(values) <= 1e-9:
                        errors.append(abs(values[0] - observed))
            test.update(anchors=len(others), support_mismatches=disagreements, numeric=stats(errors))
    return alternatives


def run(cache):
    _, names, _ = spld()
    matrix = similarity_csv("DSSM3.2_3.csv", len(names))
    records = metadata(names)
    by_ui = defaultdict(list)
    for i, (mesh, _) in records.items():
        if mesh:
            by_ui[mesh].append(i)
    ids = sorted(i for group in by_ui.values() for i in group)
    groups = defaultdict(list)
    for i,j in combinations(ids, 2):
        key = tuple(sorted((records[i][0], records[j][0])))
        groups[key].append((float(matrix[i,j]), i+1, j+1))
    bound = conflicts(groups)
    worst = bound["largest_conflict"]
    bound["minimax_abs"] = worst["spread"]/2
    bound["largest_conflict_names"] = [[names[k-1] for k in worst[edge][1:]] for edge in ("low","high")]

    td_names, td = tdrc()
    common = [i for i,n in enumerate(names) if n in td_names]
    td_ids = [td_names[names[i]] for i in common]
    p,q = np.triu_indices(len(common), 1)
    s = matrix[np.ix_(common,common)][p,q]
    t = td[np.ix_(td_ids,td_ids)][p,q]
    pairs = []
    duplicates = []
    for mesh, group in by_ui.items():
        if len(group) == 1:
            continue
        duplicates.extend(group)
        for i,j in combinations(group, 2):
            a,b = td_names[names[i]], td_names[names[j]]
            third = [k for k in ids if records[k][0] != mesh]
            gaps = abs(matrix[i,third] - matrix[j,third])
            witness = third[int(np.argmax(gaps))]
            pairs.append(dict(mesh=mesh, ids=[i+1,j+1], names=[names[i],names[j]],
                doids=[records[i][1],records[j][1]], tdrc_ids_0based=[a,b], tdrc_between=float(td[a,b]),
                tdrc_max_full_row_gap=float(abs(td[a]-td[b]).max()), spld_between=float(matrix[i,j]),
                third_ids_checked=len(third), third_ids_differing=int(sum(gaps > 1e-9)),
                max_third_gap=float(max(gaps)), witness_id=witness+1,
                witness_scores=[float(matrix[i,witness]),float(matrix[j,witness])]))
    controls = crosswalk_controls(cache, records, sorted(duplicates), names, matrix)
    terms = {r["id"]: r["terms_2021"] for r in controls}
    for pair in pairs:
        left, right = (terms[i] for i in pair["ids"])
        assert len(left) == len(right) == 1
        pair["same_2021_descriptor"] = left[0]["mesh"] == right[0]["mesh"]
        pair["same_2021_concept"] = left[0]["concept"] == right[0]["concept"]
    return dict(exact_names_in_raw_and_workbook=len(records), names_with_mesh_id=len(ids),
                missing_names=[n for i,n in enumerate(names) if i not in records],
                empty_ids=[names[i] for i, (mesh, _) in records.items() if not mesh],
                distinct_mesh_ids=len(by_ui), unordered_scored_pairs=sum(map(len,groups.values())),
                raw_mesh_id_bound=bound, shared_ids=pairs, tdrc=dict(size=len(td_names),
                shared_names=len(common), shared_pairs=len(s), spld_positive=int(sum(s>0)),
                spld_positive_also_positive=int(sum((s>0)&(t>0))),
                spld_positive_equal_1e_9=int(sum((s>0)&(abs(s-t)<=1e-9)))),
                crosswalk_controls=controls)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    print(json.dumps(run(args.cache), indent=2))
