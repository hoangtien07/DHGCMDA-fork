# /// script
# requires-python = ">=3.11"
# dependencies = ["pyreadr==0.5.4", "rdflib==7.1.4", "openpyxl==3.1.5", "xlrd==2.0.2"]
# ///
"""Test versioned lexical mappings against the archived SPLD disease scores."""
import argparse
import io
import json
import pickle
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import pyreadr
from rdflib import Graph, SKOS

from check_s5_semantic import independent
from check_v20_view_lineage import RAW, read_source
from check_v32_disease_ids import metadata
from check_v32_disease_paths import conflicts, mesh2022, similarity_csv, spld

SOURCES = {
    "concepts": ("nicolemwhite/prediction_clinicaltrials/da7e84e89f3f8ef0bcb4f8bbbf5996eaeb298335/"
                 "data/mesh/mesh_term_info.rda", "44e8be367d254f3c51be469d487efdb2e84d00c8af6edd438c24a3dda62a0681"),
    "finto": ("NatLibFi/Finto-data/59e3b0102b945ca5c4e3563c517f795112229adc/vocabularies/mesh/mesh-skos.ttl",
              "d6593e2a03293a1cf6cfb8f7554bdcbc391b0121597eb9daefd4d93fa83b5f46"),
    "gwas": ("Thomas-Rowlands/GWAS-Miner/8aa8b33b35aacf5effad110648589bfa4172cb7f/ontology_data/lexicon.lexi",
             "c5ee749ac1462413a48be2fe279649a37656a346eb9c97008395697b3cc9e36a"),
}


class Record:
    """Inert container for fields from the pinned GWAS Miner export."""


class LexiconReader(pickle.Unpickler):
    def find_class(self, module, name):
        if module == "DataStructures" and name in {"MasterLexicon", "Lexicon", "LexiconEntry"}:
            return Record
        raise pickle.UnpicklingError(f"Unexpected lexicon type {module}.{name}")


def run(cache):
    def fetch(key):
        path, digest = SOURCES[key]
        return read_source(cache, RAW + path, digest)

    _, names, _ = spld()
    matrix = similarity_csv("DSSM3.2_3.csv", len(names))
    labels = {n.casefold(): defaultdict(set) for n in names}
    def match(name, source, uid):
        if name.casefold() in labels:
            labels[name.casefold()][source].add(uid)

    fetch("concepts")
    path, digest = SOURCES["concepts"]
    tables = pyreadr.read_r(str(cache / (digest + "-" + Path(path).name)))
    descriptors = dict(tables["mesh_descriptor_tree"][["descriptor_ui", "descriptor_name"]]
                       .drop_duplicates().itertuples(index=False, name=None))
    for uid, name in descriptors.items():
        match(name, "xml_heading", uid)
    concepts = defaultdict(dict)
    for row in tables["mesh_concept_tree"].itertuples():
        concepts[row.descriptor_ui][row.concept_ui] = (row.concept_name, row.preferred_yn)
        match(row.concept_name, "xml_concept", row.descriptor_ui)

    graph = Graph().parse(data=fetch("finto"), format="turtle")
    for subject, uri in graph.subject_objects(SKOS.exactMatch):
        if not str(uri).startswith("http://id.nlm.nih.gov/mesh/2022/"):
            continue
        uid = str(uri).rsplit("/", 1)[1]
        if uid in descriptors:
            for prop in (SKOS.prefLabel, SKOS.altLabel):
                for term in graph.objects(subject, prop):
                    if term.language == "en":
                        match(str(term), "finto", uid)
    del graph

    lexicons = LexiconReader(io.BytesIO(fetch("gwas"))).load()._MasterLexicon__lexicons
    mesh, = [lex for lex in lexicons if lex.name == "MESH"]
    for entry in mesh._Lexicon__entries:
        if entry.identifier in descriptors:
            match(entry._LexiconEntry__name, "gwas", entry.identifier)
            for synonym in entry._LexiconEntry__synonyms:
                match(synonym["name"], "gwas", entry.identifier)

    axes = {"descriptor": {}, "concept": {}}
    details = []
    missing, ambiguous = [], []
    for i, name in enumerate(names):
        sources = labels[name.casefold()]
        candidates = set().union(*sources.values())
        if len(candidates) != 1:
            (ambiguous if candidates else missing).append(i+1)
            continue
        uid, = candidates
        axes["descriptor"][i] = uid
        options = concepts[uid]
        exact = [k for k, (label, _) in options.items() if label.casefold() == name.casefold()]
        selected = exact
        if not selected and len(options) == 1:
            selected = list(options)
        if len(selected) == 1:
            axes["concept"][i] = (uid, selected[0])
        if i+1 in (113, 118, 166, 230):
            details.append(dict(id=i+1, name=name, descriptor=uid, heading=descriptors[uid],
                sources=sorted(sources), concepts=options, identified_concept=selected,
                direct_concept_name_match=bool(exact)))

    bounds = {}
    for axis, keys in axes.items():
        grouped = defaultdict(list)
        members = defaultdict(list)
        for i, key in keys.items():
            members[key].append(i+1)
        for i, j in combinations(keys, 2):
            grouped[tuple(sorted((keys[i], keys[j])))].append((float(matrix[i,j]), i+1, j+1))
        bounds[axis] = dict(identified_names=len(keys), pairs=sum(map(len,grouped.values())),
                            ids_used=[i+1 for i in keys], shared_keys=[dict(key=k, ids=v)
                            for k, v in members.items() if len(v) > 1],
                            **conflicts(grouped))
    a, b = 112, 117
    raw = metadata(names)
    common = [i for i in axes["concept"] if raw.get(i, ("", ""))[0]]
    matched_bounds = {}
    for label, keys in {"hmdd": {i: raw[i][0] for i in common}, **axes}.items():
        groups = defaultdict(list)
        for i, j in combinations(common, 2):
            groups[tuple(sorted((keys[i], keys[j])))].append((float(matrix[i,j]), i+1, j+1))
        matched_bounds[label] = conflicts(groups)
    third = [k for k in axes["concept"] if axes["concept"][k] != axes["concept"][a]]
    deltas = [abs(float(matrix[a,k] - matrix[b,k])) for k in third]
    k = third[deltas.index(max(deltas))]
    witness = dict(ids=[a+1,b+1], between=float(matrix[a,b]), third_ids=len(third),
                   third_differing=sum(d>1e-9 for d in deltas), largest_gap=max(deltas),
                   witness_id=k+1, scores=[float(matrix[a,k]), float(matrix[b,k])])
    assert axes["concept"][a] == axes["concept"][b] and max(deltas) > 2e-9

    positions, tree_labels = mesh2022(cache)
    anchors = [i for i,n in enumerate(names) if n.lower() in positions and i+1 not in (166,230)]
    candidates = ["D009442", "D018319"]
    headings = [names[i].lower() for i in anchors] + [descriptors[uid].lower() for uid in candidates]
    s1 = independent(headings, positions, tree_labels, use_max=True)
    intervals = []
    for col, uid in enumerate(candidates, len(anchors)):
        for row_id in (166,230):
            violations = []
            support_errors = 0
            for j, anchor in enumerate(anchors):
                observed = float(matrix[row_id-1,anchor])
                first = float(s1[col,j])
                support_errors += int((first > 0) != (observed > 0))
                # Bounds for an averaged score with a nonnegative, normalized second component.
                lo, hi = first/2, (first+1)/2
                gap = max(lo-observed, observed-hi, 0)
                if gap > 1e-9:
                    violations.append(dict(anchor=anchor+1, observed=observed, low=lo, high=hi, gap=gap))
            intervals.append(dict(id=row_id, descriptor=uid, anchors=len(anchors), support_errors=support_errors,
                interval_errors=len(violations), worst=max(violations, key=lambda v:v["gap"], default=None)))
    return dict(sources=SOURCES, focus=details, bounds=bounds, unresolved_ids=missing,
                ambiguous_ids=ambiguous, shared_concept_witness=witness, dss_interval_controls=intervals,
                matched_axis=dict(ids=[i+1 for i in common], pairs=len(common)*(len(common)-1)//2,
                                  bounds=matched_bounds))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    print(json.dumps(run(args.cache), indent=2))
