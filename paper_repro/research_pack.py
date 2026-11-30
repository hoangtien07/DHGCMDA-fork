"""Export the locally archived scores with provenance and aligned IDs."""

from pathlib import Path

import numpy as np
import torch
import xlrd

from research_score import (BUNDLE, HERE, HISTORY, REF_FOLDS, RUNS, SEEDS, SPLD, digest, read_json,
                            read_npz, write_json)

ROOT = HERE.parent
CPU = HERE / "runs" / "cpu"
V20 = "v2.0_495m383D"
V32 = "v3.2_spld_paper"
CHANNELS = ("circulation", "epigenetics", "target", "genetics", "tissue")


def pack():
    BUNDLE.mkdir(exist_ok=True)
    sources = {}

    def checked(path, expected=None):
        actual = digest(path)
        if expected is not None and actual != expected:
            raise ValueError(f"SHA-256 differs: {path}")
        sources[path.relative_to(ROOT).as_posix()] = actual
        return path

    v32 = ROOT / V32
    columns = [2, 1, 3, 0, 4]
    labels = np.load(checked(v32 / "Y_multilabel.npy"), allow_pickle=False)[..., columns].astype(bool)
    np.savez_compressed(BUNDLE / "v32-labels.npz", labels=labels, channels=CHANNELS,
                        mirna=checked(v32 / "miRNA_names.txt").read_text(encoding="utf-8").splitlines(),
                        disease=checked(v32 / "disease_names.txt").read_text(encoding="utf-8").splitlines())

    v20 = ROOT / V20
    rows = np.loadtxt(checked(v20 / "all_mirna_disease_pairs.csv"), delimiter=",", dtype=int)
    known = np.zeros((495, 383), dtype=bool)
    known[tuple((rows[:, :2] - 1).T)] = rows[:, 2] == 1
    positives = np.loadtxt(checked(v20 / "multi_all_mirna_disease_pairs_without_negative.csv"),
                           delimiter=",", dtype=int) - 1
    typed = np.zeros((*known.shape, 4), dtype=bool)
    typed[tuple(positives.T)] = True
    assert (known.sum(), typed.any(2).sum()) == (5430, 1498)
    assert not (typed.any(2) & ~known).any()
    names = {}
    for entity in ("miRNA", "disease"):
        sheet = xlrd.open_workbook(str(checked(v20 / f"{entity} name.xls"))).sheet_by_index(0)
        assert sheet.col_values(0) == list(range(1, sheet.nrows + 1))
        names[entity] = sheet.col_values(1)
    np.savez_compressed(BUNDLE / "v20-labels.npz", labels=typed, known=known,
                        channels=CHANNELS[:4], **names)

    protocol = read_json(checked(CPU / "clean_protocol" / "protocol.json"))
    for seed in SEEDS:
        for fold in range(1, 6):
            for dataset, short in ((V20, "v20"), (V32, "v32")):
                name = f"{dataset}-{seed}-fold{fold}"
                path = CPU / "clean_protocol" / f"{name}.npz"
                split_hash = protocol["datasets"][dataset]["split_sha256"][path.name]
                out = read_npz(checked(path, split_hash))
                ordered = np.concatenate([out[key] for key in ("val_pos", "val_neg", "test_pos", "test_neg")])
                is_val = len(out["val_pos"]) + len(out["val_neg"])
                for method in (("spld",) if short == "v20" else ("logistic", "prior", "spld")):
                    directory = CPU / "clean_baselines" / f"{name}-{method}"
                    record = read_json(checked(directory / "completion.json"))
                    assert record["split_sha256"] == split_hash
                    scores = read_npz(checked(directory / "scores.npz", record["scores_sha256"]))
                    np.testing.assert_array_equal(scores["pairs"], ordered)
                    if method == "spld":
                        out["spld_existence"] = scores["scores"].max(1)
                    if method == "logistic":
                        out["logistic_val"] = scores["scores"][:len(out["val_pos"])]
                    out[method + "_test"] = scores["scores"][is_val:is_val + len(out["test_pos"])]
                if short == "v32":
                    for method, variant in (("graph", "clean-multilabel"),
                                            ("simplified", "simplified"), ("clean", "clean")):
                        directory = CPU / "clean_models" / f"{name}-{variant}-cpu"
                        record = read_json(checked(directory / "completion.json"))
                        assert record["split_sha256"] == split_hash
                        scores = read_npz(checked(directory / "test_scores.npz", record["scores_sha256"]))
                        np.testing.assert_array_equal(scores["pairs"], ordered[is_val:])
                        out[method + "_test"] = scores["scores"][:len(out["test_pos"]), 1:]
                        if method == "graph":
                            ready = read_json(checked(directory / "ready.json"))
                            assert ready["split_sha256"] == split_hash
                            checkpoint = torch.load(checked(directory / "best.pt", ready["checkpoint_sha256"]),
                                                    map_location="cpu", weights_only=True)
                            val = checkpoint["validation_scores"].numpy()
                            assert val.shape == (is_val, 6)
                            out["graph_val"] = val[:len(out["val_pos"]), 1:]
                    counts = labels[tuple(out["fit_pos"].T)].sum(0)
                    out["global_test"] = np.broadcast_to(counts, out["graph_test"].shape)
                assert all(np.isfinite(a).all() for a in out.values())
                np.savez_compressed(BUNDLE / f"{short}-{seed}-{fold}.npz", **out)

    tracked = [path for run in RUNS for path in (HISTORY / run).iterdir() if path.is_file()]
    files = [*BUNDLE.glob("*.npz"), *tracked, SPLD,
             *(REF_FOLDS.glob("fold?_seed1234_static.npz")),
             *(HERE.glob("research_*.py")), HERE / "clean_protocol.py", HERE / "train_controls.py",
             BUNDLE / "PROTOCOL.md", ROOT / V32 / "D_MESH.npy",
             ROOT / "faithful_repro/track_n/baselines.py",
             ROOT / "faithful_repro/independent_v32_outer_refit_20261117/prior.py",
             ROOT / "faithful_repro/independent_v20_trainfunc_20261117/functional.py"]
    write_json(BUNDLE / "manifest.json", {
        "base_commit": "08f72f1", "id_base": 0, "seeds": SEEDS, "folds_per_seed": 5,
        "nested_score_order": ["val_pos", "val_neg", "test_pos", "test_neg"],
        "files": {path.relative_to(ROOT).as_posix(): digest(path) for path in sorted(files)},
        "sources": dict(sorted(sources.items())),
    })


if __name__ == "__main__":
    pack()
