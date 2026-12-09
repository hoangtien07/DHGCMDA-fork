"""Intervene once, at epoch 5, on neighbor selection and propagation arithmetic."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_info

from check_v20_direct_hgt import DEST
from trace_v20_avf import load_experiment, trainer


KERNELS = ("Haswell", "Prescott")
NODES = ("miRNA", "disease")


def digest(a):
    return hashlib.sha256(a.tobytes()).hexdigest()


def train(directory, cell):
    data, _, configs, folds = load_experiment()
    cfg, fold = configs["none"], folds[0]
    graph, score = trainer.knn_G, trainer.top1
    initial_then_refresh = iter((None, None, None, None, *NODES))
    features, probabilities = {}, []

    class Finished(Exception):
        pass

    def build(x, k):
        node = next(initial_then_refresh, None)
        if node is None:
            return graph(x, k)
        if cell == "capture":
            features[node] = x.copy()
            if node == "disease":
                np.savez(directory/"features.npz", **features)
                raise Finished
            return graph(x, k)
        with np.load(directory/"features.npz") as source:
            np.testing.assert_array_equal(x, source[node])
        with np.load(directory/f"{cell}.npz") as z:
            return torch.from_numpy(z[node])

    def validate(y, p):
        np.testing.assert_array_equal(y, data["Y"][tuple(fold["val"].T)])
        probabilities.append(p.copy())
        if len(probabilities) == 5:
            raise Finished
        return score(y, p)

    trainer.seed_all(cfg.seed)
    with patch.object(trainer, "knn_G", build), patch.object(trainer, "top1", validate):
        try:
            trainer.run_fold(data, fold, cfg, torch.device("cpu"), lambda _: None)
        except Finished:
            pass
    if cell != "capture":
        assert len(probabilities) == 5
        np.save(directory/f"val-{cell}.npy", probabilities)


def construct(directory, selector, runtime):
    # The trainer consumes just the first K+1 IDs in each argsort row.
    sorter, out, selected = np.argsort, {}, {}
    with np.load(directory/"features.npz") as features:
        for node in NODES:
            def rank(values, axis):
                if runtime == selector:
                    ids = sorter(values, axis=axis)[:, :14].copy()
                else:
                    with np.load(directory/f"ids-{selector}.npz") as donor:
                        ids = donor[node]
                selected[node] = ids
                return ids

            with patch.object(np, "argsort", rank):
                g = trainer.knn_G(features[node], 13).numpy()
            if runtime == selector:
                np.testing.assert_array_equal(g, trainer.knn_G(features[node], 13).numpy())
            out[node] = g
    if runtime == selector:
        np.savez(directory/f"ids-{selector}.npz", **selected)
    np.savez(directory/f"{selector}-{runtime}.npz", **out)


def child(directory, kernel, stage, arg):
    subprocess.run([sys.executable, "-B", __file__, str(directory), stage, arg], check=True,
                   env=dict(os.environ, OPENBLAS_CORETYPE=kernel, OPENBLAS_NUM_THREADS="1"))


def experiment(directory):
    child(directory, "Haswell", "train", "capture")
    cells = [f"{s}-{r}" for s in KERNELS for r in KERNELS]
    for s in KERNELS:
        child(directory, s, "build", s)
    for s, r in (KERNELS, KERNELS[::-1]):
        child(directory, r, "build", s)
    graphs, raw = {}, {}
    for c in cells:
        with np.load(directory/f"{c}.npz") as z:
            graphs[c] = dict(z)
    report = {"fold": 0, "seed": 1234, "train_runtime": "Haswell", "intervention_epoch": 5,
              "validation_epochs": [10, 20, 30, 40, 50], "nodes": {}, "validation": {}}
    prior_swap = json.loads((DEST/"blas-graph-swap.json").read_bytes())["runs_by_runtime_and_initial_graph_donor"]
    for node_index, node in enumerate(NODES):
        masks = {}
        for s in KERNELS:
            with np.load(directory/f"ids-{s}.npz") as z:
                ids = z[node]
            raw[f"{s}_{node}_neighbors"] = ids
            n = len(ids)
            mask = np.zeros((n, n), dtype=np.int32)
            mask[ids, np.arange(n)[:, None]] = 1
            assert np.all(mask.sum(0) == 14) and np.all(mask.diagonal())
            masks[s] = mask
            old = prior_swap[f"{s}-Haswell"]["refreshes_m_d_at_5_10"][node_index]
            with np.load(directory/"features.npz") as inputs:
                assert digest(inputs[node]) == old["features"]
            assert digest(graphs[f"{s}-{s}"][node]) == old["graph"]
            degrees = mask.sum(1).astype(np.float64)
            exact = (mask @ mask.T) / (14 * np.sqrt(degrees[:, None] * degrees[None, :]))
            for r in KERNELS:
                np.testing.assert_allclose(graphs[f"{s}-{r}"][node], exact, rtol=2e-6, atol=1e-10)
        report["nodes"][node] = {
            "changed_neighbor_sets": int((masks["Prescott"] != masks["Haswell"]).any(0).sum()),
            "graph_sha256": {c: digest(graphs[c][node]) for c in cells},
            "fixed_ids": {s: difference(graphs[f"{s}-Haswell"][node], graphs[f"{s}-Prescott"][node])
                          for s in KERNELS},
            "fixed_arithmetic": {r: difference(graphs[f"Haswell-{r}"][node], graphs[f"Prescott-{r}"][node])
                                 for r in KERNELS}}

    data, _, _, folds = load_experiment()
    raw["val_ids"] = folds[0]["val"]
    truth = data["Y"][tuple(raw["val_ids"].T)]
    unique = {}
    for c in cells:
        key = tuple(digest(graphs[c][node]) for node in NODES)
        if key not in unique:
            child(directory, "Haswell", "train", c)
            unique[key] = c
        p = np.load(directory/f"val-{unique[key]}.npy")
        raw[c] = p
        ref = raw[cells[0]]
        report["validation"][c] = {"graph_source": unique[key],
                                  "f1": [trainer.top1(truth, v)["top1_f1"] for v in p],
                                  "changed_calls_vs_native": (ref.argmax(2) != p.argmax(2)).sum(1).tolist(),
                                  "max_probability_delta_vs_native": np.abs(ref-p).max(axis=(1,2)).tolist()}
    prior = json.loads((DEST/"checkpoint-path-haswell.json").read_bytes())
    np.testing.assert_array_equal(report["validation"][cells[0]]["f1"],
                                  prior["fold0"]["none"]["replay_validation_prefix"])
    np.savez_compressed(DEST/"refresh-neighbors.npz", **raw)
    (DEST/"refresh-neighbors.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


def difference(a, b):
    return {"different_cells": int((a != b).sum()), "max_abs": float(np.abs(a-b).max())}


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with tempfile.TemporaryDirectory() as scratch:
            experiment(Path(scratch))
    else:
        directory, stage, arg = sys.argv[1:]
        kernel = os.environ["OPENBLAS_CORETYPE"]
        assert {i["architecture"] for i in threadpool_info() if i["internal_api"] == "openblas"} == {kernel}
        if stage == "build":
            construct(Path(directory), arg, kernel)
        else:
            assert stage == "train" and kernel == "Haswell"
            train(Path(directory), arg)
