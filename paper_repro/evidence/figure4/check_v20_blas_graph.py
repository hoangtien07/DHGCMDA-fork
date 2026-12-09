"""Swap the four initial propagation matrices across OpenBLAS kernels, fold 0."""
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
from trace_v20_avf import EPOCH, fingerprint, load_experiment, trainer


def replay(path, donor=None):
    data, _, args, folds = load_experiment()
    cfg = args["none"]
    saved, loss, refreshes, validation = {}, [], [], []
    matrices = {} if donor is None else dict(donor)
    graph, sort = trainer.knn_G, np.argsort
    views = iter(("m1", "m2", "d1", "d2"))

    def build(features, k):
        view = next(views, None)
        if view is None:
            g = graph(features, k)
            refreshes.append({"features": fingerprint(torch.from_numpy(features)), "graph": fingerprint(g)})
            return g
        saved[f"x_{view}"] = features
        if matrices:
            np.testing.assert_array_equal(features, matrices[f"x_{view}"])
            return torch.from_numpy(matrices[f"g_{view}"])

        def rank(values, axis):
            order = sort(values, axis=axis)
            saved[f"neighbors_{view}"] = np.sort(order[:, :k+1], axis=1)
            return order

        with patch.object(np, "argsort", rank):
            g = graph(features, k)
        saved[f"g_{view}"] = g.numpy()
        return g

    class Validated(Exception):
        pass

    def log(message):
        loss.extend(map(float, EPOCH.search(message).groups()))

    scorer = trainer.top1

    def stop(y, p):
        np.testing.assert_array_equal(y, data["Y"][tuple(folds[0]["val"].T)])
        validation.append(scorer(y, p)["top1_f1"])
        raise Validated

    trainer.seed_all(cfg.seed)
    with patch.object(trainer, "knn_G", build), patch.object(trainer, "top1", stop):
        try:
            trainer.run_fold(data, folds[0], cfg, torch.device("cpu"), log)
        except Validated:
            pass
    assert len(refreshes) == 4 and len(validation) == 1 and len(loss) == 6
    if donor is None:
        np.savez(path, **saved)
    return {"loss": loss, "refreshes_m_d_at_5_10": refreshes, "validation_f1_epoch10": validation[0]}


def main():
    if len(sys.argv) == 4:
        kernel, directory, source = sys.argv[1:]
        assert {i["architecture"] for i in threadpool_info() if i["internal_api"] == "openblas"} == {kernel}
        directory = Path(directory)
        path = directory / f"{source}.npz"
        if kernel == source:
            result = replay(path)
        else:
            with np.load(path) as donor:
                result = replay(path, donor)
        (directory / f"{kernel}-{source}.json").write_text(json.dumps(result))
        return

    kernels = ("Prescott", "Haswell")
    with tempfile.TemporaryDirectory() as scratch:
        directory = Path(scratch)
        runs = {}
        for kernel, source in ((kernels[0], kernels[0]), (kernels[1], kernels[1]),
                               (kernels[0], kernels[1]), (kernels[1], kernels[0])):
            subprocess.run([sys.executable, "-B", __file__, kernel, scratch, source], check=True,
                           env=dict(os.environ, OPENBLAS_CORETYPE=kernel, OPENBLAS_NUM_THREADS="1"))
            runs[f"{kernel}-{source}"] = json.loads((directory / f"{kernel}-{source}.json").read_bytes())
        changed = {}
        with np.load(directory/"Prescott.npz") as a, np.load(directory/"Haswell.npz") as b:
            for view in ("m1", "m2", "d1", "d2"):
                np.testing.assert_array_equal(a[f"x_{view}"], b[f"x_{view}"])
                changed[view] = int(np.any(a[f"neighbors_{view}"] != b[f"neighbors_{view}"], axis=1).sum())
        for src in kernels:
            assert runs[f"Prescott-{src}"]["loss"] == runs[f"Haswell-{src}"]["loss"]
        assert runs["Prescott-Prescott"]["loss"] != runs["Haswell-Haswell"]["loss"]
        report = {"loss_fields": ["loss", "type", "ex", "intra", "inter", "rec"],
                  "runs_by_runtime_and_initial_graph_donor": runs, "changed_neighbor_sets_by_view": changed}
        (DEST/"blas-graph-swap.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
