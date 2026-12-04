"""Trace the four release matrices and resolve additional v2 MeSH entry terms."""
import argparse
import csv
import io
import json
import os
import sys
from collections import defaultdict
from contextlib import chdir, redirect_stdout
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from urllib.parse import quote
from urllib.request import urlopen

# Match the historical C1 runner before loading NumPy or the OpenMP runtime.
if __name__ == "__main__" and "--replay" in sys.argv:
    os.environ.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")

import numpy as np
from openpyxl import load_workbook

from check_s5_semantic import (
    REVISION, ROOT, TREE_2020, compare, disease_key, independent, names_by_id, release_file, score, trees,
)

RAW = "https://raw.githubusercontent.com/"
IMC = RAW + "lazywolf007/IMCMDA/1d1a63aed10c6ad560a3f14fa2fd4fab4520b390/IMCMDA source code/"
ILIOS = RAW + "ilios/ilios/c313822aad1c7da7eff714414f8c39ee79cfa213/config/dataimport/"
PMC = "https://pmc-oa-opendata.s3.amazonaws.com/PMC7029547.1/12859_2020_3409_MOESM"
SDSP = RAW + "FlyInsect/sdsp/5b5b1f17dd1f595cbf867805dbb3bb64d7594672/models_and_validation/mesh_files/mtrees2020.txt"


def read_source(cache, url, expected):
    path = cache / (expected + "-" + url.rsplit("/", 1)[-1])
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(quote(url, safe=":/"), timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {url}")
    if not path.exists():
        path.write_bytes(data)
    return data


def check_runtime(cache, public_inputs=None):
    report = {}
    for target, source in [
        ("D_SSM1.txt", "2.disease semantic similarity 1/disease semantic similarity matrix 1.txt"),
        ("D_SSM2.txt", "3.disease semantic similarity 2/disease semantic similarity matrix 2.txt"),
        ("M_FSM.txt", "4.miNA functional simialrity/functional similarity matrix.txt"),
    ]:
        release = release_file(target)
        digest = sha256(release).hexdigest()
        public = read_source(cache, IMC + source, digest)
        assert public == release
        if public_inputs:
            (public_inputs / target).write_bytes(public)
        report[target] = dict(imcmda_path=source, identical_bytes=len(release), sha256=digest)

    # Independent, journal-deposited tables carry names on both axes for SS1 and FSM.
    def supplement(i, ext, digest):
        return read_source(cache, f"{PMC}{i}_ESM.{ext}", digest)

    for axis, digest, index, journal_digest in [
        ("disease", "754843497bad833a8683d3fc7e7117682db771b445dca69804a7de28cc3cfba3",
         5, "65aadd46000a4d97e5fc77fbe2e884cdfe305824a5fa36db49f423fc05a31be4"),
        ("miRNA", "7acf8c3c1a89514ea48dc6adf57b622f18378c5210ee08b7b91fe31432245022",
         6, "c42e2e5df974bc84a8bf9d0e1f35301b6be682909efaaa8c4fcf0b7935d89846"),
    ]:
        expected = names_by_id(axis + " name.xls")
        blobs = [read_source(cache, IMC + f"1.miRNA-disease association/{axis} name.xlsx", digest),
                 supplement(index, "xlsx", journal_digest)]
        for archive, blob in zip(("imcmda", "journal"), blobs):
            book = load_workbook(io.BytesIO(blob), read_only=True, data_only=True)
            try:
                rows = [(int(i), n.strip().lower()) for i, n in book.active.values]
            finally:
                book.close()
            assert [i for i, _ in rows] == sorted(expected)
            differences = [(i, n, expected[i]) for i, n in rows if n != expected[i]]
            if archive == "journal" and axis == "disease":
                assert differences == [(59, "carcinoma, hepatocellular", "carcinoma hepatocellular")]
                report["journal_disease_spelling_difference"] = differences
            else:
                assert not differences
        report[axis + "_ids_confirmed"] = len(expected)

    for i, filename, axis, tolerance, digest in [
        (1, "D_SSM1.txt", "disease", 5e-10, "4978cbc76b4e68b98eb8ff47e48cc2d6c8ee8bf55636abbc32b360114de39291"),
        (3, "M_FSM.txt", "miRNA", 0, "9770d3981c34e5ad70beea506e46712ccbed5333caf6efeada005e7bf0439684"),
    ]:
        rows = list(csv.reader(io.StringIO(supplement(i, "txt", digest).decode()), delimiter="\t", quotechar="'"))
        labels = rows[0][1:]
        assert labels == [r[0] for r in rows[1:]]
        expected = names_by_id(axis + " name.xls")
        for j, label in enumerate(labels, 1):
            assert disease_key(label) == disease_key(expected[j].removeprefix("hsa-"))
        ref = np.loadtxt(io.BytesIO(release_file(filename)))
        journal = np.array([r[1:] for r in rows[1:]], dtype=float)
        np.testing.assert_allclose(journal, ref, rtol=0, atol=tolerance)
        report[filename]["journal_max_abs"] = float(abs(journal - ref).max())
    ref2 = release_file("D_SSM2.txt")
    assert supplement(2, "txt", sha256(ref2).hexdigest()) == ref2
    report["D_SSM2.txt"]["journal_identical_bytes"] = len(ref2)

    digest = "62d235e58c5680caf602b5ee1132695ce394764cc5c0086cc25403b38b895d61"
    pairs = read_source(cache, IMC + "1.miRNA-disease association/knowndiseasemirnainteraction.txt", digest)
    assert pairs == supplement(4, "txt", digest)
    ids = np.loadtxt(io.BytesIO(pairs), dtype=int)
    np.testing.assert_array_equal(ids, np.loadtxt(io.BytesIO(release_file("mirna-disease.txt")), dtype=int))
    profiles = np.zeros((495, 383))
    assert ids.shape == (5430, 2) and (ids >= 1).all()
    profiles[ids[:, 0] - 1, ids[:, 1] - 1] = 1
    assert profiles.sum() == len(ids)
    shared = profiles @ profiles.T
    counts = np.diag(shared)
    kernel = np.exp(-(counts[:, None] + counts - 2 * shared) / counts.mean())
    ref = np.loadtxt(io.BytesIO(release_file("M_GSM.txt")))
    np.testing.assert_allclose(kernel, ref, rtol=0, atol=1e-14)
    np.testing.assert_array_equal(kernel.astype("float32"), ref.astype("float32"))
    if public_inputs:
        np.savetxt(public_inputs / "M_GSM.txt", kernel, delimiter="\t", fmt="%.17g")
    report["M_GSM.txt"] = dict(pairs=len(ids), pair_sha256=digest, cells=ref.size,
                               max_abs=float(abs(kernel - ref).max()), float32_mismatches=0)
    return report


def replay_first_step(folder):
    import torch
    from audit_release import DATASET, HERE, RELEASE, prepare_release
    from run_v20 import train_full_fold

    prepare_release()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    assert not torch.cuda.is_available()
    sys.path.insert(0, str(RELEASE))
    import main_experiments_hetero1 as author

    triplets = "multi_all_mirna_disease_pairs_without_negative.csv"
    (folder / DATASET / triplets).write_bytes(release_file(triplets))
    config = json.loads((HERE / "evidence/cpu-plan/c1-cpu/config.json").read_text(encoding="utf8"))["args"]
    cfg = SimpleNamespace(**{**config, "epoch": 1, "device": "cpu", "data_path": str(folder)})
    with chdir(folder):
        batch = author.Dataset(cfg, author.prepare_data(cfg))[0]
        with np.load(HERE / "evidence/cpu-plan/c1-cpu/fold_1.npz") as archived:
            for actual, key in zip(batch[3], ("test_pos", "test_neg")):
                np.testing.assert_array_equal(actual, archived[key])
        sources = {"source/" + key: sha256(np.asarray(batch[idx]).tobytes()).hexdigest()
                   for key, idx in (("mi1", 9), ("mi2", 1), ("dis1", 8), ("dis2", 0), ("association", 4))}
        author.seed_torch(cfg.seed)
        model = author.HeterogenousGraphCLAMIR(cfg.mi_num, cfg.dis_num, [256, 256], 64, cfg)
        optimizer = torch.optim.AdamW(model.parameters(), lr=.0001, weight_decay=1e-5)
        before = {k: v.detach().clone() for k, v in model.named_parameters()}
        _, steps = train_full_fold(author.train_epoch_optimized, model, batch, optimizer, cfg)
        deltas = {"adamw/delta/" + k: sha256((v.detach() - before[k]).numpy().tobytes()).hexdigest()
                  for k, v in model.named_parameters()}
    # Digests of the sorted name-to-tensor-hash maps from the saved C1 release trace.
    def digest(table):
        return sha256(json.dumps(table, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert digest(sources) == "bfbc8cbb1c8e7bca2d5bd87b592f8349195a6184399f419f9800a30e0d5850ac"
    assert digest(deltas) == "7a29ebb9e89c9ff697b7fee769ef587d27419f86b5f70aeb39cdc20196130e68"
    return dict(seed=cfg.seed, fold=1, optimizer_steps=steps, source_tensors=len(sources),
                source_digest=digest(sources), parameter_deltas=len(deltas), delta_digest=digest(deltas))


def check_terms(cache, matrix):
    def records(name, digest):
        return csv.DictReader(io.StringIO(read_source(cache, ILIOS + "mesh_" + name + ".csv", digest).decode()))

    desc = {r["mesh_descriptor_uid"]: r["name"].lower() for r in records(
        "descriptor", "eaf39200c8e3654fca3a8aa095b8656169644999b55681a71806721d0f64efe1") if r["deleted"] == "0"}
    exported = {(desc[r["mesh_descriptor_uid"]], r["tree_number"]) for r in records(
        "tree", "a18ae2694e9b0138909afcfaa694290be3e0d19035c8c76f609664fe31ca145e") if r["mesh_descriptor_uid"] in desc}
    positions, labels = trees(read_source(cache, SDSP, TREE_2020), "\t")
    assert exported == {(n, c) for n, codes in positions.items() for c in codes}

    prior = ROOT / "paper_repro/evidence/s5-v20-partial.npz"
    with np.load(prior) as data:
        old_ids, old_headings, old_matrix = (data[k] for k in ("release_id_1based", "mesh_heading", "similarity"))
    mapping = dict(zip(old_ids, old_headings))
    dictionary = names_by_id("disease name.xls")
    remaining = {i: n for i, n in dictionary.items() if i not in mapping}
    wanted = {disease_key(n) for n in remaining.values()}
    terms = {r["mesh_term_id"]: r for r in records(
        "term", "0458ffdbc8e81e6f0443f656738cb7c665dc8a79593c0d97ad95da895dd5c7fc") if disease_key(r["name"]) in wanted}
    concepts = defaultdict(list)
    for r in records("concept_x_term", "7e4efddaff6ceceb6424e6e56730bc29814e0b1419db5713bbc39e3edf34ff50"):
        if r["mesh_term_id"] in terms:
            concepts[r["mesh_concept_uid"]].append(terms[r["mesh_term_id"]])
    matches = defaultdict(list)
    for r in records("descriptor_x_concept", "eea25361c48c9035fb5e72dab1ab77dc6e0cb987062d6c6fd86b511ff323d49b"):
        uid = r["mesh_descriptor_uid"]
        for term in concepts.get(r["mesh_concept_uid"], []):
            if uid in desc and desc[uid] in positions:
                matches[disease_key(term["name"])].append(dict(descriptor=uid, heading=desc[uid],
                    concept=r["mesh_concept_uid"], term=term["mesh_term_uid"], spelling=term["name"]))
    ledger = {}
    for i, n in sorted(remaining.items()):
        hits = matches[disease_key(n)]
        uids = {h["descriptor"] for h in hits}
        if len(uids) == 1:
            mapping[i] = hits[0]["heading"]
        ledger[i] = dict(release_name=n, candidates=hits, accepted=len(uids) == 1)
    ids = sorted(mapping)
    names = [mapping[i] for i in ids]
    result = score(names, positions, labels)
    np.testing.assert_array_equal(result, independent(names, positions, labels))
    old = np.searchsorted(ids, old_ids)
    np.testing.assert_array_equal(result[np.ix_(old, old)], old_matrix)
    if matrix:
        np.savez_compressed(matrix, release_id_1based=np.array(ids, dtype=np.int32), mesh_heading=np.array(names),
                            similarity=result)
    selected = np.array(ids) - 1
    uncovered = np.array(sorted(set(dictionary) - set(ids))) - 1
    heading_array = np.array(names)
    i, j = np.where(np.triu(heading_array[:, None] == heading_array, 1))
    runtime = {}
    for f in ("D_SSM1.txt", "D_SSM2.txt"):
        ref = np.loadtxt(io.BytesIO(release_file(f)))
        np.testing.assert_array_equal(ref[uncovered], np.eye(len(ref))[uncovered])
        np.testing.assert_array_equal(ref[selected[i]], ref[selected[j]])
        runtime[f] = compare(result, ref[np.ix_(selected, selected)])
        runtime[f].update(uncovered_identity_rows=int(len(uncovered)), alias_pairs_identical_rows=int(len(i)))
    return dict(tree_positions=len(exported), previous_ids=len(old_ids), projected_ids=len(ids),
                distinct_headings=len(set(names)), entry_term_review=ledger, runtime=runtime)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="download and reuse hash-verified public inputs")
    parser.add_argument("--matrix", type=Path)
    parser.add_argument("--replay", action="store_true", help="also replay the C1 CPU fold's first AdamW step")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="dhg-imcmda-") as tmp:
        data_dir = Path(tmp) / "v2.0_495m383D"
        data_dir.mkdir()
        result = dict(release=REVISION, v20_inputs=check_runtime(args.cache, data_dir if args.replay else None),
                      mesh2020_projection=check_terms(args.cache, args.matrix))
        if args.replay:
            with redirect_stdout(io.StringIO()):
                result["c1_replay"] = replay_first_step(Path(tmp))
    print(json.dumps(result, indent=2))
