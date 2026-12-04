"""Check which case inputs depend on choosing a numbered precursor."""
import argparse
import csv
import hashlib
import io
import json
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

from audit_release import git
from check_large_case_axes import indexed_csv, release_large, xlsx_rows
from check_release_anchors import names_by_id, release_file


EVIDENCE = "a727348:paper_repro/evidence/"
ARCHIVE_SHA = "e5370efd3f7fbe16c56cb278a74f75d2ef277a810baf4756fcca444569d6398c"


def main(archive):
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA
    db = rdata.read_rda(archive)
    records = {db["SYM"][r.Precursor-1]: r for r in db["miRNA_data"]["v22"].itertuples()}

    def products(row):
        return {str(db["ACC"][idx-1]): str(db["SYM"][sym-1])
                for idx, sym in ((row.Mature1_Acc, row.Mature1), (row.Mature2_Acc, row.Mature2))
                if pd.notna(idx) and idx > 0}

    cases = json.loads(git("show", EVIDENCE + "large-axes-check.json"))["cases"]
    axes = list(csv.DictReader(io.StringIO(git("show", EVIDENCE + "large-axes-v20.csv").decode())))
    anchors = {axis: [int(r["large_id_1based"])-1 for r in axes
                      if r["axis"] == axis and len(r["v20_ids_1based"].split()) == 1]
               for axis in ("miRNA", "disease")}
    assert [len(anchors[k]) for k in ("miRNA", "disease")] == [406, 287]
    signed = indexed_csv("mi_dis_mat_2.0.csv", (853, 591)).astype(int)
    seq = np.array(xlsx_rows(release_large("m_ss.xlsx"), "m_ss"), dtype=float)[1:, 1:]
    functional = indexed_csv("mi_fun_sim_2.0.csv", (853, 853))
    # Compare known-pair profiles without either case disease or any column
    # that disagreed with GCAEMDA S1 in the previous audit.
    pairs20 = np.zeros((495, 383), dtype=bool)
    edges = np.loadtxt(io.BytesIO(release_file("mirna-disease.txt")), dtype=int) - 1
    pairs20[tuple(edges.T)] = True
    ids20 = {name: i for i, name in names_by_id("miRNA name.xls").items()}
    excluded = {19, 64, 77, 244, 245, 582}
    columns = [(int(r["large_id_1based"])-1, int(r["v20_ids_1based"])-1) for r in axes
               if r["axis"] == "disease" and len(r["v20_ids_1based"].split()) == 1
               and int(r["large_id_1based"]) not in excluded]
    large, small = zip(*columns)
    known = signed[:, large] != 0
    groups, rows = [], []
    for case in cases:
        numbered = case.get("numbered_name_candidates")
        if not numbered:
            continue
        names = sorted(numbered)
        a, b = [numbered[n]-1 for n in names]
        groups.append((a, b))
        ra, rb = (records[n] for n in names)
        shared = products(ra).keys() & products(rb).keys()
        d = case["large_disease_id"]-1
        observed = pairs20[ids20[case["mirna"]]-1, list(small)]
        x, y = known[[a, b]]
        rules = {"locus1": x, "locus2": y, "either": x | y, "both": x & y}
        errors = {rule: int((v != observed).sum()) for rule, v in rules.items()}
        held_out = {}
        for entry in axes:
            i = int(entry["large_id_1based"])
            if entry["axis"] == "disease" and i in excluded and len(entry["v20_ids_1based"].split()) == 1:
                j = int(entry["v20_ids_1based"])-1
                held_out[entry["published_name"]] = dict(v20=int(pairs20[ids20[case["mirna"]]-1, j]),
                                                         large_codes=signed[[a, b], i-1].tolist())
        rows.append(dict(table=case["table"], rank=case["rank"], mirna=case["mirna"], names=names,
                         large_ids=[a+1, b+1], precursor_ids=[str(db["ACC"][r.Precursor_Acc-1]) for r in (ra, rb)],
                         mature_products=[products(ra), products(rb)], shared_mature_ids=sorted(shared),
                         case_codes=signed[[a, b], d].tolist(),
                         v20_positive_count=int(observed.sum()), v20_binary_mismatches=errors, held_out=held_out,
                         distinguishing_diseases=int((x != y).sum()),
                         all_large_ids_matching_v20=(np.flatnonzero((known == observed).all(1))+1).tolist(),
                         signed_differences=int((signed[a] != signed[b]).sum()),
                         binary_differences=int(((signed[a] != 0) != (signed[b] != 0)).sum()),
                         sequence_differences=int((np.abs(seq[a]-seq[b]) > 1e-12).sum()),
                         functional_differences=int((np.abs(functional[a]-functional[b]) > 1e-12).sum())))
    assert len(groups) == 7
    assert not (set(anchors["miRNA"]) & {i for g in groups for i in g})
    # The 406-by-406 anchor block stays fixed. Include the selected rows
    # against both anchors and each other to distinguish the complete projection.
    assert np.array_equal(seq, seq.T) and np.array_equal(functional, functional.T)
    hashes = {k: set() for k in ("sequence", "functional", "signed", "binary", "joint")}
    for choice in product(*groups):
        mix = np.ix_(choice, [*anchors["miRNA"], *choice])
        interactions = signed[np.ix_(choice, anchors["disease"])]
        arrays = (seq[mix], functional[mix], interactions, interactions != 0)
        signature = [hashlib.sha256(m.tobytes()).digest() for m in arrays]
        for key, value in zip(("sequence", "functional", "signed", "binary"), signature):
            hashes[key].add(value)
        hashes["joint"].add(tuple(signature))

    # Look up the same precursor or either of its v22 mature accessions
    # in every archived version, then intersect those names with the 853 axis.
    ref = records["hsa-mir-217"]
    product_ids = [ref.Mature1_Acc, ref.Mature2_Acc]
    aliases = set()
    for version in db["miRNA_data"].values():
        matched = version[(version.Precursor_Acc == ref.Precursor_Acc) |
                          version.Mature1_Acc.isin(product_ids) | version.Mature2_Acc.isin(product_ids)]
        for col in ("Precursor", "Mature1", "Mature2"):
            for idx in matched[col].dropna():
                if idx > 0:
                    aliases.add(str(db["SYM"][idx-1]).lower())
    axis_names = {r["published_name"].lower() for r in axes if r["axis"] == "miRNA"}
    return dict(archive_sha256=ARCHIVE_SHA, compared_disease_count=len(columns),
                excluded_large_disease_ids=sorted(excluded), cases=rows, choices=2**len(groups),
                distinct_projections={key: len(value) for key, value in hashes.items()},
                mir217=dict(versions=list(db["miRNA_data"]), precursor_id=str(db["ACC"][ref.Precursor_Acc-1]),
                            mature_products=products(ref), names_checked=sorted(aliases),
                            names_on_large_axis=sorted(aliases & axis_names)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="pinned miRBaseConverter R/sysdata.rda")
    print(json.dumps(main(parser.parse_args().archive), indent=2))
