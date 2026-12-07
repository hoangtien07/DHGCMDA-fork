"""Compare HMDD source order and SPLD's described filters against named frozen axes."""
import argparse
import csv
import hashlib
import tempfile
from pathlib import Path

import numpy as np
import rdata

from check_case_universes import SOURCE_TYPES, spld
from check_case_loci import ARCHIVE_SHA
from check_v32_degree_cohort import HERE, ROOT, prune
from check_v32_disease_weights import mesh2022
from check_v32_view_lineage import misim_source_pairs
from research_score import read_json, write_json

OLD = ROOT / "faithful_repro/lit/cuilab_old"


def records(path):
    with path.open(encoding="latin-1", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            yield row["mir"].strip().casefold(), row["disease"].strip().casefold(), row["category"]


def counts(actual, reference):
    return dict(total=len(actual), shared=len(actual & reference),
                missing=len(reference - actual), extra=len(actual - reference))


def compare(actual, reference):
    return {key: counts({t[i] for t in actual}, {t[i] for t in reference})
            for i, key in enumerate(("mir", "disease"))} | {"triplets": counts(actual, reference)}


def order_check(rows, axes):
    result = {}
    for i, (key, axis) in enumerate(zip(("mir", "disease"), axes)):
        ranks = {name: rank for rank, name in enumerate(dict.fromkeys(row[i] for row in rows))}
        present = [name for name in axis if name in ranks]
        projected = sorted(present, key=ranks.__getitem__)
        result[key] = dict(raw_unique=len(ranks), covered=len(present), total=len(axis),
                           same_position_within_covered=sum(x == y for x, y in zip(present, projected)),
                           last_raw_rank_1based=max(ranks[x] for x in present) + 1)
    return result


def run(archive):
    cache = Path(tempfile.gettempdir()) / "dhg-v32-views"
    cache.mkdir(exist_ok=True)
    source, _, pairs = misim_source_pairs()
    mirnas = {m.strip().casefold() for m, _ in pairs}
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA
    db = rdata.read_rda(archive)
    precursors = {str(db["SYM"][i-1]).strip().casefold() for i in db["miRNA_data"]["v22"].Precursor}
    positions, _ = mesh2022(cache)
    direct = {n for n, codes in positions.items() if any(c.startswith("C") for c in codes)}
    aliases = {term.strip().casefold() for term, uis in source["term2uis"].items()
               if any(source["ui2name"].get(ui, "").strip().casefold() in direct for ui in uis)}
    raw = set()
    category_kind = {}
    for kind in SOURCE_TYPES:
        for m, d, category in records(OLD / f"{kind}.txt"):
            assert category_kind.setdefault(category, kind) == kind
            raw.add((m, d, kind))
    circulating = {m for m, _, kind in raw if kind == "circulation"}

    # All candidate membership decisions precede loading the reference.
    candidates = {}
    for vocabulary, diseases in (("direct", direct), ("direct_or_alias", direct | aliases)):
        gated = {t for t in raw if t[0] in mirnas and t[1] in diseases}
        for minimum in (2, 3):
            candidates[f"{vocabulary}_typed_{minimum}"] = prune(gated, True, False, minimum)
        candidates[f"{vocabulary}_typed_3_iterated"] = prune(gated, True, True, 3)
        candidates[f"{vocabulary}_pair_3"] = prune(gated, False, False, 3)
        candidates[f"{vocabulary}_raw_degree_first_3"] = prune(raw, True, False, 3) & gated
        assert candidates[f"{vocabulary}_typed_3"] <= candidates[f"{vocabulary}_typed_2"]

    approx = ROOT / "v3.2_lineage_approx"
    am, ad = [(approx / f"{name}_names.txt").read_text(encoding="utf8").splitlines()
              for name in ("miRNA", "disease")]
    kinds = read_json(approx / "manifest.json")["type_order"]
    candidates["prior_approx"] = {(am[i].strip().casefold(), ad[j].strip().casefold(), kinds[k])
                                  for i, j, k in np.argwhere(np.load(approx / "Y_multilabel.npy"))}
    mir, dis, tensor = spld()
    axes = [[n.strip().casefold() for n in axis] for axis in (mir, dis)]
    mset, dset = map(set, axes)
    ref = {(axes[0][i], axes[1][j], SOURCE_TYPES[k]) for i, j, k in np.argwhere(tensor)}
    assert (len(mset), len(dset), len(ref)) == (411, 271, 11748)
    # Every exact reconstruction must admit these diseases. The iterated 3-core
    # on unique pairs is contained in every tested threshold-2/3 variant.
    required = prune({t for t in raw if t[0] in mirnas and t[1] in dset}, False, True, 3)
    # Independent dense adjacency check of the lower bound.
    mrank = {n: i for i, n in enumerate(sorted(mirnas))}
    drank = {n: i for i, n in enumerate(axes[1])}
    adj = np.zeros((len(mrank), len(drank)), dtype=bool)
    for m, d, _ in raw:
        if m in mrank and d in drank:
            adj[mrank[m], drank[d]] = True
    while True:
        supported = adj & (adj.sum(axis=1) >= 3)[:, None] & (adj.sum(axis=0) >= 3)
        if np.array_equal(supported, adj):
            break
        adj = supported
    assert {(mrank[m], drank[d]) for m, d, _ in required} == set(zip(*np.nonzero(adj)))
    unavoidable = sorted({m for m, _, _ in required} - mset)
    witnesses = {m: sorted({d for name, d, _ in required if name == m}) for m in unavoidable}
    for diseases in (dset, direct | dset, direct | aliases | dset):
        gated = {t for t in raw if t[0] in mirnas and t[1] in diseases}
        assert required <= prune(gated, False, True, 3) <= prune(gated, True, False, 2)
    extra_gates = {}
    for name, allowed in (("precursor_v22", precursors), ("circulation", circulating),
                          ("precursor_v22_and_circulation", precursors & circulating)):
        eligible = mirnas & allowed
        restricted = {t for t in raw if t[0] in eligible and t[1] in dset}
        core = prune(restricted, False, True, 3)
        extra_gates[name] = dict(excluded_reference_mirnas=sorted(mset - allowed),
                                 core=compare(core, ref),
                                 extra_mirnas=sorted({m for m, _, _ in core} - mset))
    order, projected = {}, {}
    for filename in ("alldata.txt", "alldata_bak210505.txt", "v3_alldata.txt", "circulation.txt"):
        rows = list(records(OLD / filename))
        order[filename] = order_check(rows, axes)
        if filename != "circulation.txt":
            typed = {(m, d, category_kind[cat]) for m, d, cat in rows
                     if m in mset and d in dset and cat in category_kind}
            if filename == "alldata.txt":
                assert typed == {t for t in raw if t[0] in mset and t[1] in dset}
            projected[filename] = counts(typed, ref)
            if len(typed ^ ref) <= 10:
                projected[filename].update(extra_ids=sorted(typed-ref), missing_ids=sorted(ref-typed))
    return dict(order=order, alldata_on_reference_axes=projected,
                oracle_disease_pair_3_core=compare(required, ref),
                unavoidable_extra_mirnas_with_neighbors=witnesses,
                oracle_disease_with_additional_mir_filters=extra_gates,
                misim_normalized_mirnas=len(mirnas), ref_outside_misim=sorted(mset-mirnas),
                ref_outside_direct_C=sorted(dset-direct),
                ref_outside_direct_or_alias_C=sorted(dset-direct-aliases),
                candidates={k: compare(v, ref) for k, v in candidates.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="pinned miRBaseConverter R/sysdata.rda")
    write_json(HERE / "evidence/table3-v32/axis-selection.json", run(parser.parse_args().archive))
