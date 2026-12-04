"""Recalculate the released S4 similarity and its identifiable v2 submatrix."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from Bio.Align import PairwiseAligner

from check_case_loci import ARCHIVE_SHA, EVIDENCE
from check_large_case_axes import git, release_large, xlsx_rows
from check_release_anchors import names_by_id, release_file


def score_matrix(signatures):
    seeds = sorted({seed for signature in signatures for seed in signature})
    assert all(len(s) == 7 for s in seeds)
    index = {seed: i for i, seed in enumerate(seeds)}
    align = PairwiseAligner(mode="global", match_score=2, mismatch_score=-1, gap_score=-1)
    table = np.empty((len(seeds), len(seeds)), dtype=np.uint8)
    for i, left in enumerate(seeds):
        for j in range(i + 1):
            value = int(align.score(left, seeds[j])) + 7
            assert 0 <= value <= 21
            table[i, j] = table[j, i] = value
    first = [index[s[0]] for s in signatures]
    last = [index[s[-1]] for s in signatures]
    two = np.array([len(s) == 2 for s in signatures])
    main = table[np.ix_(first, first)]
    return main + np.where(np.logical_and.outer(two, two), table[np.ix_(last, last)], main)


def main(archive, output):
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA
    db = rdata.read_rda(archive)
    syms, acc = db["SYM"], db["ACC"]
    current = {str(syms[r.Precursor-1]): r for r in db["miRNA_data"]["v22"].itertuples()
               if str(syms[r.Precursor-1]).startswith("hsa-")}
    signatures = {}
    for name, row in current.items():
        signatures[name] = tuple(str(db["SEQ"][i-1])[1:8] for i in (row.Mature1_Seq, row.Mature2_Seq)
                                 if pd.notna(i) and i > 0)
    large = [r["published_name"] for r in csv.DictReader(io.StringIO(
        git("show", EVIDENCE + "large-axes-v20.csv").decode())) if r["axis"] == "miRNA"]
    current_accessions = {row.Precursor_Acc: name for name, row in current.items()}
    old_ids = defaultdict(set)
    for frame in db["miRNA_data"].values():
        for symbol, accession in frame[["Precursor", "Precursor_Acc"]].itertuples(index=False, name=None):
            name = str(syms[symbol-1])
            if name.startswith("hsa-"):
                old_ids[name].add(accession)

    # Exact v22 names take priority. Otherwise test every numeric locus;
    # if none exists, follow the original precursor accession(s) into v22.
    small_ids, small_signatures, mapping = [], [], {}
    for i, name in sorted(names_by_id("miRNA name.xls").items()):
        old = set()
        route = "exact_v22"
        if name in current:
            candidates = [name]
        else:
            pattern = re.compile(re.escape(name) + r"-[0-9]+")
            candidates = sorted(n for n in current if pattern.fullmatch(n))
            route = "numbered_v22"
            if not candidates:
                old = {a for n, ids in old_ids.items() if n == name or pattern.fullmatch(n) for a in ids}
                candidates = sorted(current_accessions[a] for a in old if a in current_accessions)
                route = "historical_accession"
        options = {signatures[n] for n in candidates}
        if not candidates or any(a not in current_accessions for a in old):
            status = "unresolved"
        elif len(options) != 1:
            status = "ambiguous"
        else:
            signature, = options
            assert 1 <= len(signature) <= 2 and all(len(s) == 7 for s in signature)
            small_ids.append(i)
            small_signatures.append(signature)
            status = "included"
        mapping[i] = dict(name=name, route=route, status=status, candidates=candidates,
                          historical_accessions=sorted(str(acc[a-1]) for a in old))

    assert len(large) == 853 and len(mapping) == 495
    large_signatures = [signatures[n] for n in large]
    calculated = score_matrix(large_signatures + small_signatures)
    large_n = calculated[:853, :853]
    release = np.array(xlsx_rows(release_large("m_ss.xlsx"), "m_ss"), dtype=float)[1:, 1:]
    error = abs(large_n / 42 - release)
    np.testing.assert_allclose(large_n / 42, release, atol=1e-12, rtol=0)
    small_n = calculated[853:, 853:]
    ids = np.array(small_ids, dtype=np.int32)
    if output:
        np.savez_compressed(output, release_id_1based=ids, numerator=small_n, denominator=np.uint8(42))
    runtime = np.loadtxt(io.BytesIO(release_file("M_GSM.txt")))[np.ix_(ids-1, ids-1)]
    lower = np.tril_indices(len(ids), -1)
    delta = abs(runtime[lower] - small_n[lower] / 42)
    pair_counts = Counter(len(s) for s in large_signatures)
    return dict(archive_sha256=ARCHIVE_SHA, reference="06f9ba3:HMDD_data/MDAv2.0/m_ss.xlsx",
                single_product_rows=pair_counts[1], two_product_rows=pair_counts[2],
                reference_cells=large_n.size, max_abs_error=float(error.max()),
                distinct_numerators=np.unique(large_n).tolist(), included_v20=len(ids),
                v20_status=dict(Counter(r["status"] for r in mapping.values())),
                runtime_pairs=len(delta), runtime_mean_abs=float(delta.mean()),
                runtime_max_abs=float(delta.max()), runtime_above_1e_6=int((delta > 1e-6).sum()),
                included_routes=dict(Counter(r["route"] for r in mapping.values() if r["status"] == "included")),
                nonexact_v20_mappings={i: row for i, row in mapping.items() if row["route"] != "exact_v22"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="pinned miRBaseConverter R/sysdata.rda")
    parser.add_argument("--matrix", type=Path, help="write the identified v2 submatrix as NPZ")
    args = parser.parse_args()
    print(json.dumps(main(args.archive, args.matrix), indent=2))
