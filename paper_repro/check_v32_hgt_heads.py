"""Compare the paper's four HGT heads with the eight-head K* control on paired folds."""
import argparse
from copy import copy
import json
import os
from pathlib import Path
from shutil import copyfile
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from replay_v32_locked_fold import HERE, run
from check_v20_view_routing import digest, write_json
import numpy as np
import torch

OUT = HERE / "evidence/type-graph"


def capture(number, scratch, use_adam=False):
    os.environ["DHGCMDA_RUN_ROOT"] = str(scratch)
    sys.path.insert(0, str(HERE / "v32_release"))
    import main_experiments_hetero1 as author
    from torch_geometric.nn import HGTConv
    from run_v20 import train_full_fold

    ref = json.loads((OUT / f"fold{number}-A.json").read_bytes())
    four_head_ref = json.loads((OUT / f"fold{number}-four-heads.json").read_bytes()) if use_adam else None
    constructor = author.HeterogenousGraphCLAMIR
    meta = {}
    calls = 0

    def paired(mi, dis, widths, proj, args):
        nonlocal calls
        calls += 1
        assert args.n_head == 8 and widths == [256, 256] and proj == 64
        if calls != number:
            return constructor(mi, dis, widths, proj, args)
        with torch.random.fork_rng(devices=[]):
            control = constructor(mi, dis, widths, proj, args)
            assert {k: digest(t) for k, t in control.state_dict().items()} == ref["initial_state"]
            assert digest(torch.get_rng_state()) == ref["torch_rng"]
        variant = copy(args)
        variant.n_head = 4
        model = constructor(mi, dis, widths, proj, variant)
        for net, heads in ((control, 8), (model, 4)):
            layers = [layer.hgt for layer in net.hgt_layers]
            assert len(layers) == 2 and net.hidden_dim == 256
            assert all(isinstance(x, HGTConv) and (x.heads, x.out_channels) == (heads, 256)
                       for x in layers)
            meta[str(heads)] = dict(width=256, heads=heads, layers=len(layers),
                                    parameters=sum(p.numel() for p in net.parameters()))
        return model

    def train(trainer, model, fold, opt, args):
        hashes = [[digest(v) for v in item] if isinstance(item, (list, tuple)) else digest(item)
                  for item in fold]
        assert hashes == ref["fold_inputs"] and args.epoch == 650
        assert isinstance(opt, torch.optim.AdamW) and not opt.state
        variant = copy(args)
        variant.n_head = 4
        if use_adam:
            assert {k: digest(t) for k, t in model.state_dict().items()} == four_head_ref["initial_state"]
            assert digest(torch.get_rng_state()) == four_head_ref["torch_rng"]
            assert hashes == four_head_ref["fold_inputs"]
            assert opt.defaults["lr"] == 1e-4 and opt.defaults["weight_decay"] == 1e-5
            assert getattr(opt, "scheduler", None) is None
            opt = torch.optim.Adam(model.parameters(), **opt.defaults)
        return train_full_fold(trainer, model, fold, opt, variant)

    boundary = None if number == 1 else HERE / "evidence/v32-misim-fold2/control-before-eval-1.npz"
    scores = scratch / "four-heads.npz"
    with patch.object(author, "HeterogenousGraphCLAMIR", paired):
        result = run("K_star", scratch, number=number, boundary=boundary, train_fold=train,
                     fold_output=scores)
    assert result["optimizer_steps"] == 650 and result["input_manifest"] == ref["input_manifest"]
    assert all(result["arrays"][k]["byte_equal"] for k in ("test_pos","test_neg","truth_pos","truth_neg"))
    if use_adam:
        result["heads"] = 4
        result["optimizer"] = "Adam"
        target = HERE / "evidence/v32-optimizer" / f"fold{number}-adam-four-heads"
        copyfile(scores, target.with_suffix(".npz"))
        write_json(target.with_suffix(".json"), result)
        return
    from score_type_graph import metrics
    with np.load(scores) as alt, np.load(HERE / f"evidence/cpu-plan/v32-K_star-1234-cpu/fold_{number}.npz") as base:
        y = alt["truth_pos"]
        for heads, row, expected in ((4, alt, result["replayed_top1"]), (8, base, result["historical_top1"])):
            m = metrics(y, row["score_pos"])
            for k in ("precision", "recall", "f1"):
                np.testing.assert_allclose(m[k], expected["top1_" + k], rtol=0, atol=1e-14)
            meta[str(heads)]["metrics"] = m
        meta["changed_top1"] = int((alt["score_pos"][:,1:].argmax(1) != base["score_pos"][:,1:].argmax(1)).sum())
        np.savez_compressed(OUT / f"fold{number}-four-heads.npz", **{k: alt[k] for k in alt.files})
    write_json(OUT / f"fold{number}-four-heads.json", {**result, "paired_architectures":meta})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fold", type=int, choices=(1, 2))
    parser.add_argument("--adam", action="store_true", help="Run the fourth cell of the paired optimizer comparison")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="dhg-hgt-heads-") as directory:
        capture(args.fold, Path(directory), args.adam)
