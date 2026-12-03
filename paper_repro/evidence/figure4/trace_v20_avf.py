"""Trace the archived v2.0 round-2 models to their first HGT graph refresh."""
import hashlib
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
import torch_geometric

HISTORY = Path(__file__).resolve().parents[3] / "faithful_repro"
sys.path.insert(0, str(HISTORY / "code"))
import faithful_round2 as trainer


def fingerprint(tensor):
    return hashlib.sha256(tensor.detach().contiguous().numpy().tobytes()).hexdigest()


def relation_ids(edges, sm, sd):
    return [np.ravel_multi_index(edges[k].numpy(), sim.shape)
            for k, sim in zip(trainer.META[1][2:], (sm, sd), strict=True)]


class RefreshObserved(Exception):
    pass


def trace(data, split, args, fold):
    trace_data = {}
    capture = []
    original_forward, original_edges = trainer.DHGCMDA.forward, trainer.edges

    def forward(model, x, g, edges):
        if trace_data:
            return original_forward(model, x, g, edges)
        trace_data["inputs"] = {k: (fingerprint(x[k]), fingerprint(g[k])) for k in x}
        trace_data["counts"] = {k: sum(p.numel() for p in m.parameters())
                                for k, m in model.named_children()}
        trace_data["weights"] = {k: fingerprint(p) for k, p in model.named_parameters()}
        trace_data["rng"] = fingerprint(torch.get_rng_state())

        def record_views(module, inputs, output):
            capture.extend(fingerprint(t) for t in output[:2])

        handles = [m.register_forward_hook(record_views) for m in (model.clm, model.cld)]
        try:
            result = original_forward(model, x, g, edges)
        finally:
            for handle in handles:
                handle.remove()
        trace_data["widths"] = (result[3].shape[1], model.rec_m.W2.out_features,
                                 model.inp["miRNA"].out_features)
        with torch.no_grad():
            sm, sd = result[-2:]
            a = x["m1"][:, -len(sd):]
            proposed = original_edges(a, trainer.mm01(sm), trainer.mm01(sd), args.theta)
            trace_data["initial_proposal"] = relation_ids(proposed, sm, sd)
        return result

    graphs = []

    def observe_edges(a, sm, sd, theta):
        edges = original_edges(a, sm, sd, theta)
        graphs.append(relation_ids(edges, sm, sd))
        if len(graphs) == 2:
            raise RefreshObserved
        return edges

    messages = []
    trainer.seed_all(args.seed + fold)
    with patch.object(trainer.DHGCMDA, "forward", forward), patch.object(trainer, "edges", observe_edges):
        try:
            trainer.run_fold(data, split, args, torch.device("cpu"), messages.append)
        except RefreshObserved:
            pass
    assert len(graphs) == 2 and len(capture) == 4 and len(messages) == 1
    trace_data.update(graphs=graphs, views=capture, log=messages[0])
    return trace_data


EPOCH = re.compile(r"ep 1 loss ([\d.]+) type ([\d.]+) ex ([\d.]+) intra ([\d.]+) "
                   r"inter ([\d.]+) rec ([\d.]+)")


def load_experiment():
    with np.load(HISTORY / "data/v2.0.npz") as archive:
        data = {k: archive[k] for k in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
    records, args = {}, {}
    for mode, suffix in (("none", ""), ("no_avf", "_ablation_no_avf")):
        saved = json.loads((HISTORY / f"results/v2.0_type_{mode}_s1234.json").read_text())
        args[mode] = SimpleNamespace(**{"recon_reduction": "sum", "diag_leak": 0, **saved["args"]})
        lines = (HISTORY / f"logs/data_v2.0_protocol_type_seed_1234{suffix}.log").read_text()
        records[mode] = np.array(EPOCH.findall(lines), dtype=float)
        assert records[mode].shape == (5, 6)
    assert vars(args["none"]) | {"ablation": "no_avf"} == vars(args["no_avf"])
    base = args["none"]
    assert (base.seed, base.update_every, base.threads) == (1234, 5, 1)
    torch.set_num_threads(base.threads)
    folds = trainer.make_splits(data["Y"], base, np.random.default_rng(base.seed))
    assert len(folds) == 5
    return data, records, args, folds


def audit():
    data, records, args, folds = load_experiment()
    print("Python", sys.version.split()[0], "torch", torch.__version__,
          "PyG", torch_geometric.__version__, "numpy", np.__version__)
    for f, fold in enumerate(folds):
        full, concat = (trace(data, fold, args[m], f) for m in ("none", "no_avf"))
        assert full["inputs"] == concat["inputs"] and full["views"] == concat["views"]
        assert full["rng"] != concat["rng"]
        for k, value in full["weights"].items():
            if k.startswith(("clm.", "cld.")):
                assert value == concat["weights"][k]
        for prefix in ("hgt.", "pred."):
            assert any(value != concat["weights"][k] for k, value in full["weights"].items()
                       if k.startswith(prefix))
        for e, other in zip(full["graphs"][0], concat["graphs"][0], strict=True):
            np.testing.assert_array_equal(e, other)
        if f == 0:
            for row in (full, concat):
                print("widths (fusion/recon/HGT input)", row["widths"], "parameters", row["counts"],
                      "total", sum(row["counts"].values()))
        for mode, row in (("none", full), ("no_avf", concat)):
            live = np.array(EPOCH.search(row["log"]).groups(), dtype=float)
            old = records[mode][f]
            print(f"fold {f} {mode} epoch1 archived/local rec {old[-1]:.2f}/{live[-1]:.2f}",
                  "archived/local total", old[0], live[0])
        for stage, left, right in (("epoch1 proposal", full["initial_proposal"], concat["initial_proposal"]),
                                   ("epoch5 update", full["graphs"][1], concat["graphs"][1])):
            for kind, e, other in zip(("miRNA", "disease"), left, right, strict=True):
                overlap = np.intersect1d(e, other).size
                union = np.union1d(e, other).size
                print(f"fold {f} {stage} {kind} full/concat/intersection/union", len(e), len(other),
                      overlap, union, "Jaccard", f"{overlap/union:.6f}" if union else "both empty")


if __name__ == "__main__":
    audit()
