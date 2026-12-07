"""Rebuild a source-deleted MISIM view and score matched K* fold predictions."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from replay_v32_locked_fold import ARCHIVE, HERE, REV, git, run
from check_v32_view_lineage import (DIGEST, PUBLISHED, confirmed_misim_pairs, export_score,
                                    functional_similarity, misim_source_pairs, read_source,
                                    semantic_similarity, similarity_csv, spld)
import numpy as np

LOCK = {
    1: (1408, 1401, "b73a8bb63d71a87e82e6c09af4e7819962af768bbf504689d0a7371b9b0275fe"),
    2: (1399, 1391, "b9d31be0e3ee69c7cb6481a99940ab3bc476fa9401b9e2a0d826f24a3926803f"),
}
BOUNDARY = HERE / "evidence/v32-misim-fold2/control-before-eval-1.npz"
DATASET = "v3.2_spld_paper"
VIEW = "M_FSM.txt"


def folder(number):
    return HERE / f"evidence/v32-misim-fold{number}"


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def archived(number):
    return np.load(io.BytesIO(git("show", f"{REV}:{ARCHIVE}/v32-K_star-1234-cpu/fold_{number}.npz")))


def removed_rows(number):
    text = (folder(number) / "removed.csv").read_text(encoding="utf-8")
    assert sha256(text.encode()).hexdigest() == LOCK[number][2]
    return list(csv.DictReader(io.StringIO(text)))


def rebuild(cache, number):
    cache.mkdir(parents=True, exist_ok=True)
    mir, disease, labels = spld()
    source, _, pairs = misim_source_pairs()
    headings = sorted({d for _, d in pairs})
    mapped, confirmed = confirmed_misim_pairs(mir, disease, labels.any(2), source, pairs)
    with archived(number) as z:
        intended = set(map(tuple, z["test_pos"])) & confirmed
    rows = removed_rows(number)
    assert len(rows) == len(intended) == LOCK[number][0]
    assert [(int(r["mirna_id0"]), int(r["disease_id0"])) for r in rows] == sorted(intended)
    for r, (i, j) in zip(rows, sorted(intended), strict=True):
        assert (r["mirna"], r["disease"], {r["descriptor"]}) == (mir[i], disease[j], mapped[j])
    removed = {(r["mirna"], r["descriptor"]) for r in rows}
    assert removed <= pairs and len(pairs) == 14250
    sem = semantic_similarity(headings, {**source, "term2uis": {}})
    assert len(headings) == 613 and sem.coverage.all()
    full = np.array([[(m, d) in pairs for d in headings] for m in mir])
    masked = full.copy()
    for m, d in removed:
        masked[mir.index(m), headings.index(d)] = False
    assert int(np.sum(full != masked)) == len(removed) == LOCK[number][1]
    # MISIM for a pair uses just its two miRNA profiles and the fixed descriptor vocabulary.
    before, after = (functional_similarity(x, sem).sim for x in (full, masked))
    # Independently sum ordered descriptor pairs, then subtract the duplicate
    # contribution for each distinct pair present in both miRNA profiles.
    m = masked.astype(float)
    weights = sem.T**2
    own = m @ (sem.dv**2)
    shared_dv = (m * sem.dv**2) @ m.T
    mass = (m @ weights) @ m.T
    for i, active in enumerate(masked):
        shared = m[:, active]
        block = weights[np.ix_(active, active)]
        mass[i] -= (((shared @ block) * shared).sum(axis=1) - shared @ block.diagonal()) / 2
    denom = np.sqrt((own[:, None] + mass) * (own[None, :] + mass))
    independent = np.divide(shared_dv + mass, denom, where=denom > 0, out=np.zeros_like(mass))
    np.fill_diagonal(independent, 1)
    np.testing.assert_allclose(after, independent, rtol=0, atol=1e-11)
    order = sorted({m for m, _ in pairs})
    idx = [order.index(m) for m in mir]
    s3 = np.loadtxt(io.BytesIO(read_source(cache, PUBLISHED, DIGEST)))[np.ix_(idx, idx)]
    np.testing.assert_allclose(before, s3, atol=1e-11, rtol=0)
    # S3 prints twelve significant digits before SPLD's final rounding.
    def encode(x):
        return np.vectorize(lambda v: export_score(float(format(v, ".12g"))), otypes=[float])(x).astype("float32")
    base, changed = encode(before), encode(after)
    distributed = similarity_csv("mi_fun_sim_3.2_3.csv", len(mir)).astype("float32")
    np.testing.assert_array_equal(base, distributed)
    np.testing.assert_array_equal(base, np.loadtxt(HERE / "data/standard" / DATASET / VIEW, dtype="float32"))
    np.testing.assert_array_equal(changed, changed.T)
    assert np.isfinite(changed).all() and np.all(changed.diagonal() == 1)
    unaffected = (full == masked).all(axis=1)
    np.testing.assert_array_equal(base[np.ix_(unaffected, unaffected)], changed[np.ix_(unaffected, unaffected)])
    np.save(folder(number) / "masked.npy", changed)
    save(folder(number) / "matrix.json", dict(source_files=source["provenance"]["files"], source_pairs=len(pairs),
         remaining_pairs=len(pairs-removed), removed_source_pairs=len(removed), test_rows=len(rows),
         affected_mirnas=int((~unaffected).sum()), newly_empty_profiles=int((full.any(1) & ~masked.any(1)).sum()),
         changed_cells=int((base != changed).sum()), total_cells=base.size,
         independent_max_abs=float(abs(after-independent).max()),
         max_abs=float(abs(changed-base).max()), mean_abs=float(abs(changed.astype(float)-base).mean()),
         source_matrix_sha256=sha256(base.tobytes()).hexdigest(), masked_matrix_sha256=sha256(changed.tobytes()).hexdigest()))


def train(arm, number):
    out = folder(number)
    with TemporaryDirectory(prefix="dhg-misim-K-") as temp:
        root = Path(temp)
        data = root / "inputs"
        dst = data / "standard" / DATASET
        shutil.copytree(HERE / "data/standard" / DATASET, dst)
        shutil.copyfile(HERE / "data/manifest.json", data / "manifest.json")
        manifest = json.loads((data / "manifest.json").read_bytes())
        if arm == "masked":
            mat = np.load(out / "masked.npy")
            matrix_report = json.loads((out / "matrix.json").read_bytes())
            assert sha256(mat.tobytes()).hexdigest() == matrix_report["masked_matrix_sha256"]
            np.savetxt(dst / VIEW, mat, fmt="%.17g")
            manifest["data"]["variants"]["standard"][VIEW] = sha256((dst / VIEW).read_bytes()).hexdigest()
            (data / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        else:
            mat = np.loadtxt(dst / VIEW, dtype="float32")
        result = run("K_star", root, data_root=data, fold_output=root / "scored.npz",
                     number=number, boundary=BOUNDARY if number == 2 else None)
        assert result["fold_inputs"][1] == sha256(mat.tobytes()).hexdigest()
        assert all(x["byte_equal"] for k, x in result["arrays"].items() if arm == "control" or not k.startswith("score_"))
        if arm == "masked":
            shutil.copyfile(root / "scored.npz", out / "masked-scores.npz")
        save(out / (arm + ".json"), result)


def compare(number):
    from v32_runs import top1_five_types
    directory = folder(number)
    ctrl, trial = [json.loads((directory / (name + ".json")).read_bytes()) for name in ("control", "masked")]
    for key in ("archive_revision", "profile", "seed", "fold", "initial_state", "torch_rng", "reference_npz_sha256"):
        assert ctrl[key] == trial[key]
    if number == 2:
        assert ctrl["control_rng_checkpoint_sha256"] == trial["control_rng_checkpoint_sha256"] == sha256(BOUNDARY.read_bytes()).hexdigest()
    assert ctrl["optimizer_steps"] == trial["optimizer_steps"] == 650
    matrix = json.loads((directory / "matrix.json").read_bytes())
    assert ctrl["fold_inputs"][1] == matrix["source_matrix_sha256"]
    assert trial["fold_inputs"][1] == matrix["masked_matrix_sha256"]
    assert sha256(np.load(directory / "masked.npy").tobytes()).hexdigest() == matrix["masked_matrix_sha256"]
    different = [i for i,(a,b) in enumerate(zip(ctrl["fold_inputs"],trial["fold_inputs"],strict=True)) if a != b]
    assert different == [1, 11]  # raw MISIM and loader-derived integrated miRNA similarity
    with archived(number) as a, np.load(directory / "masked-scores.npz") as b:
        for key in a.files:
            assert sha256(a[key].tobytes()).hexdigest() == ctrl["arrays"][key]["sha256"]
            assert sha256(b[key].tobytes()).hexdigest() == trial["arrays"][key]["sha256"]
            if not key.startswith("score_"):
                np.testing.assert_array_equal(a[key], b[key])
        assert sha256(b["fit_pos"].tobytes()).hexdigest() == ctrl["fold_inputs"][2][0]
        rows = removed_rows(number)
        ids = {(int(r["mirna_id0"]),int(r["disease_id0"])) for r in rows}
        known = np.array([tuple(pair) in ids for pair in a["test_pos"]])
        assert known.sum() == len(ids) == LOCK[number][0]
        mir, diseases, labels = spld()
        src, _, pairs = misim_source_pairs()
        mapped, _ = confirmed_misim_pairs(mir, diseases, labels.any(2), src, pairs)
        deleted = {(r["mirna"],r["descriptor"]) for r in rows}
        fit_alias = [(int(i),int(j)) for i,j in b["fit_pos"] if len(mapped[j]) == 1
                     and (mir[i],next(iter(mapped[j]))) in deleted]
        assert set(map(tuple,b["fit_pos"])).isdisjoint(map(tuple,a["test_pos"]))
        y = a["truth_pos"].astype(int)
        old, new = (z["score_pos"][:,1:].argmax(1)+1 for z in (a,b))
        out = dict(changed_fold_inputs=different, fit_ids_with_same_unique_descriptor=fit_alias, groups={})
        for name, mask in (("all", np.ones_like(known)), ("confirmed",known), ("other",~known)):
            hit0, hit1 = old[mask] == y[mask], new[mask] == y[mask]
            metrics = [top1_five_types(y[mask],z["score_pos"][mask]) for z in (a,b)]
            def counts(x):
                return np.bincount(x, minlength=6)[1:].tolist()
            out["groups"][name] = dict(n=int(mask.sum()), support=counts(y[mask]),
                control_tp=counts(y[mask][hit0]), masked_tp=counts(y[mask][hit1]),
                changed=int((old[mask]!=new[mask]).sum()), gained=int((~hit0&hit1).sum()), lost=int((hit0&~hit1).sum()),
                wrong_to_different_wrong=int(((old[mask] != new[mask]) & ~hit0 & ~hit1).sum()),
                control=metrics[0], masked=metrics[1], delta={k:metrics[1][k]-v for k,v in metrics[0].items()})
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("matrix","control","masked","compare","boundary"))
    p.add_argument("--fold", type=int, choices=LOCK, default=1)
    p.add_argument("--cache", type=Path, default=HERE / "runs/misim-source")
    args = p.parse_args()
    if args.mode == "matrix":
        rebuild(args.cache, args.fold)
    elif args.mode == "compare":
        save(folder(args.fold) / "paired.json", compare(args.fold))
    elif args.mode == "boundary":
        if args.fold != 1:
            p.error("boundary runs the fold 1 control")
        with TemporaryDirectory(prefix="dhg-K-boundary-") as temp:
            run("K_star", Path(temp), boundary=BOUNDARY)
    else:
        train(args.mode, args.fold)
