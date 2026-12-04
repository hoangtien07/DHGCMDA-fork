"""Rebuild MISIM from the archived association workbook and audit the four K*/T* inputs."""
import argparse
import csv
import io
import json
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

from audit_release import ROOT, git
from check_case_universes import spld
from check_s5_semantic import PACKAGE
from check_v20_view_lineage import read_source
from functional import functional_similarity
from prepare_v32 import gip
from semantic import load_mesh_source, semantic_similarity

SNAPSHOT = "75b9c6bac20e6d11f8f4f2bd3f4df5aeaee7e9fb"
PUBLISHED = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10185877.1/Table3.XLSX"
DIGEST = "68550662e73309b4122aa94b29a5ec377ab90a69c780c58eb0d605029a5331b2"


def snapshot(path):
    return git("show", f"{SNAPSHOT}:{path}")


def similarity_csv(name, size):
    blob = snapshot("HMDD_data/MDAv3.2-3/" + name)
    rows = csv.reader(io.StringIO(blob.decode("utf-8-sig")))
    assert list(map(int, next(rows)[1:])) == list(range(size))
    a = np.asarray(list(rows), dtype=float)
    np.testing.assert_array_equal(a[:, 0], np.arange(size))
    assert a.shape == (size, size + 1)
    np.testing.assert_array_equal(a[:, 1:], a[:, 1:].T)
    return a[:, 1:]


def misim_source_pairs():
    inputs = PACKAGE / "inputs"
    workbook = inputs / "HMDDv3.xlsx"
    source = load_mesh_source(workbook, inputs / "meshToID.csv", inputs / "mtrees2019.bin")
    for filename, digest in source["provenance"]["files"].items():
        assert sha256(snapshot((inputs / filename).relative_to(ROOT).as_posix())).hexdigest() == digest
    book = load_workbook(workbook, read_only=True, data_only=True)
    try:
        rows = book.worksheets[1].values
        next(rows)
        raw = {(mir, name) for _, mir, name, _, _ in rows}
    finally:
        book.close()
    # Retain the workbook's case, including the separate capitalized miRNA entry.
    pairs = {(mir, source["ui2name"][ui]) for mir, name in raw
             for ui in source["term2uis"].get(name, ()) if ui in source["ui2name"]}
    return source, raw, pairs


def confirmed_misim_pairs(mirnas, diseases, binary, source, pairs):
    mapped = [{source["ui2name"][ui] for ui in source["term2uis"].get(n, ()) if ui in source["ui2name"]}
              for n in diseases]
    confirmed = {(i, j) for i, j in np.argwhere(binary)
                 if len(mapped[j]) == 1 and (mirnas[i], next(iter(mapped[j]))) in pairs}
    return mapped, confirmed


def misim(mirnas, diseases, binary, distributed, cache):
    source, raw, pairs = misim_source_pairs()
    all_mir = sorted({m for m, _ in pairs})
    headings = sorted({d for _, d in pairs})
    assert (len(all_mir), len(headings), len(pairs)) == (1044, 613, 14250)
    mask = np.array([[(m, d) in pairs for d in headings] for m in all_mir])
    # These columns are already descriptor names resolved through MeSH UI.
    sem = semantic_similarity(headings, {**source, "term2uis": {}})
    assert sem.coverage.all()
    reconstructed = functional_similarity(mask, sem).sim
    # Despite the publisher's extension the supplement is a tab-separated numeric table.
    reference = np.loadtxt(io.BytesIO(read_source(cache, PUBLISHED, DIGEST)))
    np.testing.assert_allclose(reconstructed, reference, atol=1e-11, rtol=0)

    idx = [all_mir.index(n) for n in mirnas]
    sub = reconstructed[np.ix_(idx, idx)]
    err = abs(distributed - sub)
    np.testing.assert_allclose(sub, distributed, atol=5e-8, rtol=0)
    small = (sub > 0) & (sub < 0.0001)
    # Infer a sufficient export rule on the published numeric precision.
    def export_score(value):
        if value < 1e-4:
            return float(format(value, ".3g"))
        return float(Decimal(str(value)).quantize(Decimal("1e-9"), rounding=ROUND_HALF_UP))

    from_supplement = np.vectorize(export_score)(reference[np.ix_(idx, idx)])
    np.testing.assert_array_equal(from_supplement, distributed)
    exact_raw = sum((mirnas[i], diseases[j]) in raw for i, j in np.argwhere(binary))
    mapped, prior = confirmed_misim_pairs(mirnas, diseases, binary, source, pairs)
    by_fold = []
    tested = set()
    for fold in range(1, 6):
        test_ids = []
        for profile in ("K_star", "T_star"):
            path = f"paper_repro/evidence/cpu-plan/v32-{profile}-1234-cpu/fold_{fold}.npz"
            with np.load(io.BytesIO(snapshot(path))) as archive:
                test_ids.append(archive["test_pos"])
        np.testing.assert_array_equal(*test_ids)
        fold_ids = set(map(tuple, test_ids[0]))
        assert len(fold_ids) == len(test_ids[0]) and tested.isdisjoint(fold_ids)
        assert all(binary[i, j] for i, j in fold_ids)
        by_fold.append(dict(fold=fold, positive_pairs=len(fold_ids), in_misim=len(fold_ids & prior)))
        tested.update(fold_ids)
    return dict(source_sha256=source["provenance"]["files"], association_pairs=len(pairs),
                source_mirnas=len(all_mir), descriptors=len(headings), supplement_sha256=DIGEST,
                full_cells=reference.size, supplement_max_abs=float(abs(reconstructed - reference).max()),
                spld_cells=sub.size, spld_max_abs=float(err.max()), spld_above_1e_9=int((err > 1e-9).sum()),
                supplement_after_export_mismatches=int(np.count_nonzero(from_supplement != distributed)),
                nonzero_cells_below_1e_4=int(small.sum()),
                above_1e_9_outside_small_values=int(((err > 1e-9) & ~small).sum()),
                raw_exact_name_pair_overlap=int(exact_raw), uniquely_mapped_disease_ids=sum(len(x)==1 for x in mapped),
                resolved_descriptor_pair_overlap=len(prior), test_overlap=by_fold, tested_pairs=len(tested),
                tested_in_misim=len(tested & prior),
                spld_mirna_to_misim_row_1based=dict(zip(mirnas, (i + 1 for i in idx))))


def run(cache):
    mirnas, diseases, tensor = spld()
    binary = tensor.any(axis=2)
    assert binary.sum() == 8735 and tensor.sum() == 11748
    functional = similarity_csv("mi_fun_sim_3.2_3.csv", len(mirnas))
    semantic = similarity_csv("DSSM3.2_3.csv", len(diseases))
    views = {}
    for filename, matrix, source in (("M_FSM.txt", functional, "M_MISIM.npy"),
                                     ("D_SSM1.txt", semantic, "D_MESH.npy")):
        stored = np.load(io.BytesIO(snapshot("v3.2_spld_paper/" + source)), allow_pickle=False)
        np.testing.assert_array_equal(matrix.astype(np.float32), stored)
        views[filename] = stored
    views["D_SSM2.txt"] = views["D_SSM1.txt"]
    views["M_GSM.txt"] = gip(binary.astype(float))
    manifest = snapshot("paper_repro/data/manifest.json")
    hashes = json.loads(manifest)["data"]["variants"]["standard"]
    for filename, matrix in views.items():
        buf = io.StringIO()
        np.savetxt(buf, matrix, fmt="%.17g", newline="\r\n")
        assert sha256(buf.getvalue().encode()).hexdigest() == hashes[filename], filename
    for profile in ("K_star", "T_star"):
        cfg = json.loads(snapshot(f"paper_repro/evidence/cpu-plan/v32-{profile}-1234-cpu/config.json"))
        assert cfg["input_manifest"]["dataset_sha256"] == sha256(manifest).hexdigest()
        assert cfg["input_manifest"]["variant"] == "standard"
    outside = np.argwhere(semantic > 1)
    assert outside.tolist() == [[diseases.index("Metabolic Syndrome")]*2]
    i, j = outside[0]
    return dict(snapshot=SNAPSHOT, shape=list(tensor.shape), positive_pairs=int(binary.sum()),
                profile_manifest_sha256=sha256(manifest).hexdigest(), inputs={k:hashes[k] for k in views},
                disease_above_one=dict(row_1based=int(i+1), name=diseases[i], value=float(semantic[i,j])),
                misim=misim(mirnas, diseases, binary, functional, cache))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    print(json.dumps(run(args.cache), indent=2))
