"""Run one arm of the paired C1 view-routing experiment, or compare both arms."""
import argparse
from contextlib import chdir
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", CUDA_VISIBLE_DEVICES="-1")
import numpy as np

from audit_release import HERE, git

ARCHIVE = "c4f0a3c:paper_repro/evidence/cpu-plan/c1-cpu/"
OUT = HERE / "evidence/v20-view-routing"
KEYS = ("test_pos", "test_neg", "truth_pos", "truth_neg", "score_pos", "score_neg")


def digest(value):
    return sha256(np.asarray(value).tobytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def train_arm(arm, scratch, reference):
    os.environ["DHGCMDA_RUN_ROOT"] = str(scratch)
    import run_v20
    import torch

    full_fold = run_v20.train_full_fold
    meta = {}

    class FoldComplete(Exception):
        pass

    def observe(trainer, model, fold, optimizer, args):
        cfg = json.loads((scratch / "c1-cpu/config.json").read_bytes())
        expected = json.loads(git("show", ARCHIVE + "config.json"))
        assert Path(cfg["args"]["data_path"]).resolve() == run_v20.RELEASE
        expected["args"]["data_path"] = cfg["args"]["data_path"]
        assert cfg == expected and args.epoch == 650
        meta["initial_state"] = {k: digest(t.detach()) for k, t in model.state_dict().items()}
        meta["fold_inputs"] = [[digest(v) for v in t] if isinstance(t, (list, tuple)) else digest(t)
                               for t in fold]
        meta["torch_rng"] = digest(torch.get_rng_state())
        for key, ids in zip(KEYS[:2], fold[3], strict=True):
            np.testing.assert_array_equal(reference[key], ids)
        meta["first_graphs"], meta["calls"] = {}, {}

        def route(name, association, source1, source2):
            first = torch.cat((association, source1), dim=1).float()
            second = torch.cat((association, source2), dim=1).float()
            assert not torch.equal(first, second)
            counts = meta["calls"][name] = {"train": 0, "eval": 0}

            def hook(layer, inputs):
                features1, graph1, features2, graph2 = inputs
                assert features1 is features2
                if not counts["train"]:
                    assert torch.equal(features1, first)
                    meta["first_graphs"][name] = [digest(graph1), digest(graph2)]
                counts["train" if layer.training else "eval"] += 1
                if arm == "own-view":
                    return features1, graph1, second, graph2
            return hook

        model.CL_HGCN_mi.register_forward_pre_hook(route("mi", fold[4], fold[9], fold[1]))
        model.CL_HGCN_dis.register_forward_pre_hook(route("dis", fold[4].T, fold[8], fold[0]))
        predictions, meta["optimizer_steps"] = full_fold(trainer, model, fold, optimizer, args)
        arrays = {key: np.asarray(t.detach() if torch.is_tensor(t) else t)
                  for key, t in zip(KEYS, (*fold[3], *predictions), strict=True)}
        meta["output_sha256"] = {}
        for key, value in arrays.items():
            ref = reference[key]
            assert value.shape == ref.shape and value.dtype == ref.dtype and np.isfinite(value).all()
            if arm == "release" or not key.startswith("score_"):
                assert value.tobytes() == ref.tobytes(), key
            meta["output_sha256"][key] = digest(value)
        assert all(c == {"train": 650, "eval": 1} for c in meta["calls"].values())
        if arm == "own-view":
            np.savez_compressed(OUT / "own-view.npz", **arrays)
        write_json(OUT / (arm + ".json"), meta)
        raise FoldComplete

    sys.argv = ["run_v20.py", "c1", "--device", "cpu"]
    with chdir(scratch), patch.object(run_v20, "train_full_fold", observe):
        try:
            run_v20.main()
        except FoldComplete:
            return
    raise RuntimeError("C1 did not reach the fold comparison")


def compare(reference):
    control, variant = (json.loads((OUT / (name + ".json")).read_bytes()) for name in ("release", "own-view"))
    for key in ("initial_state", "fold_inputs", "torch_rng", "first_graphs", "calls", "optimizer_steps"):
        assert control[key] == variant[key], key
    assert control["optimizer_steps"] == 650
    with np.load(OUT / "own-view.npz") as candidate:
        for k in KEYS:
            assert digest(reference[k]) == control["output_sha256"][k]
            assert digest(candidate[k]) == variant["output_sha256"][k]
            if not k.startswith("score_"):
                np.testing.assert_array_equal(reference[k], candidate[k])
        truth = reference["truth_pos"].astype(int)
        assert set(truth) == {1, 2, 3, 4}
        result, choices = {}, []
        for name, data in (("release", reference), ("own-view", candidate)):
            pred = data["score_pos"][:, 1:].argmax(axis=1) + 1
            choices.append(pred)
            matrix = np.zeros((4, 4), dtype=int)
            np.add.at(matrix, (truth - 1, pred - 1), 1)
            correct, support = matrix.diagonal(), matrix.sum(axis=1)
            p, r = correct.sum() / support.sum(), np.mean(correct / support)
            result[name] = dict(confusion=matrix.tolist(), correct=correct.tolist(), support=support.tolist(),
                                precision=p, recall=r, f1=2*p*r/(p+r))
        old, new = choices
        result["paired"] = dict(changed=int(sum(old != new)), gained=int(sum((old != truth) & (new == truth))),
                                lost=int(sum((old == truth) & (new != truth))),
                                wrong_to_different_wrong=int(sum((old != new) & (old != truth) & (new != truth))))
        result["delta"] = {k: result["own-view"][k]-result["release"][k] for k in ("precision", "recall", "f1")}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("release", "own-view", "compare"))
    mode = parser.parse_args().mode
    blob = git("show", ARCHIVE + "fold_1.npz")
    assert sha256(blob).hexdigest() == "7efb61a45f7d015ff648572a62416c5e8702ad3766ce09d3eab7007433e33edb"
    with np.load(io.BytesIO(blob)) as archive:
        if mode == "compare":
            result = compare(archive)
            write_json(OUT / "paired.json", result)
            print(json.dumps(result, indent=2))
        else:
            with TemporaryDirectory(prefix="dhg-c1-routing-") as workdir:
                train_arm(mode, Path(workdir), archive)
