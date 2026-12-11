"""Compare candidate axes using named v3.2 R4 inputs and the distributed TDRC matrices."""
import argparse
import csv
import io
from itertools import permutations, product
import subprocess

import numpy as np

from check_case_universes import disease_key, source, spld
from check_r4_tdrc_candidate_axes import align, score_axes
from check_r4_negative_population import ROOT
from prepare_v32 import SOURCE_TYPES
from research_score import HERE, digest, write_json


DATA = ROOT / "data/v3.2_ref_MDAv3.2-3.npz"
HISTORY = ROOT / "results_r4/v3.2_ref_MDAv3.2-3_triplet_none_s1234.json"
OUT = HERE / "evidence/table4-v32"
RAR = ROOT / "lit/TDRC/HMDD3.2_processed.rar"
FILENAMES = ("genetic", "epic", "circu", "target", "tissue")  # ordered by R4 channel


def table(stem):
    name = stem + ".csv"
    payload = subprocess.check_output(["tar", "-xOf", str(RAR), "HMDD3.2_processed/" + name])
    assert payload.splitlines() == source("HMDD_data/TDRC_v3.2_processed/" + name).splitlines()
    return list(csv.reader(io.StringIO(payload.decode("utf-8-sig"))))


def crosswalk(names, stem, key):
    rows = table(stem)[1:]
    assert [int(i) for i, _ in rows] == list(range(len(rows)))
    return align(dict(enumerate(names, 1)), [n for _, n in rows], key)


def populations(labels):
    mi, dis, ref = spld()
    with np.load(DATA) as z:
        for name, expected in (("mir_names", mi), ("dis_names", dis), ("type_names", SOURCE_TYPES)):
            np.testing.assert_array_equal(z[name], expected)
    np.testing.assert_array_equal(labels, ref)
    (m, tm), _ = crosswalk(mi, "mi_name", str.lower)
    (d, td), _ = crosswalk(dis, "di_name", disease_key)
    native = []
    for stem in FILENAMES:
        header, *rows = table(stem)
        assert list(map(int, header[1:])) == list(range(447))
        values = np.asarray(rows, dtype=float)
        np.testing.assert_array_equal(values[:,0], np.arange(713))
        assert np.isin(values[:,1:], [0,1]).all()
        native.append(values[:,1:].astype(bool))
    other = np.stack(native, axis=2)
    projected = np.zeros_like(labels)
    projected[np.ix_(m,d)] = other[np.ix_(tm,td)]
    mm, dd = np.isin(np.arange(len(mi)),m), np.isin(np.arange(len(dis)),d)
    common = mm[:,None,None] & dd[None,:,None]
    retained, eligible = labels & projected, ~(labels | projected)
    groups = {(a,b): eligible & (mm == a)[:,None,None] & (dd == b)[None,:,None] for a,b in product((False,True), repeat=2)}
    # Compare every alternative channel permutation against the named alignment.
    overlaps = np.array([[np.sum(labels[:,:,i] & projected[:,:,j]) for j in range(5)] for i in range(5)])
    runner_up = max(sum(overlaps[i,j] for i,j in enumerate(p)) for p in permutations(range(5)) if p != tuple(range(5)))
    assert np.trace(overlaps) == retained.sum() > runner_up
    counts = dict(shared=retained, r4_only_on_shared=labels & common & ~projected,
                  tdrc_only_on_shared=projected & ~labels, r4_outside=labels & ~common)
    by_type = {k:v.sum((0,1)).tolist() for k,v in counts.items()}
    by_type["tdrc_outside"] = (other.sum((0,1))-projected.sum((0,1))).tolist()
    info = dict(r4_shape=list(labels.shape), tdrc_shape=list(other.shape), tdrc_archive_sha256=digest(RAR),
                r4_types=list(SOURCE_TYPES), tdrc_files_in_r4_order=list(FILENAMES),
                r4_positives=int(labels.sum()), tdrc_positives=int(other.sum()), shared_positives=int(retained.sum()),
                common_mirnas=len(m), common_diseases=len(d), by_type=by_type, overlap_matrix=overlaps.tolist(),
                best_alternative_permutation_matches=int(runner_up), r4_mirnas_without_match=np.asarray(mi)[~mm].tolist(),
                r4_diseases_without_match=np.asarray(dis)[~dd].tolist())
    return retained, eligible, groups, info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matched-fit", action="store_true")
    args = parser.parse_args()
    if args.matched_fit:
        from check_tdrc_on_r4_fit import run
        baseline = ROOT / "results_r5/B7_tdrc_v3.2_ref_MDAv3.2-3_triplet_s1234.json"
        write_json(OUT / "tdrc-r4-fit.json", run(DATA, HISTORY, OUT, populations, baseline))
    else:
        with np.load(DATA) as z:
            labels = z["Y"].astype(bool)
        write_json(OUT / "r4-tdrc-candidate-axes.json", score_axes(labels, *populations(labels), DATA, HISTORY, OUT))
