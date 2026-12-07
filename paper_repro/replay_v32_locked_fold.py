"""Replay fold 1 through the locked K*/T* CPU runner and compare its saved predictions."""
import argparse
from contextlib import chdir
import hashlib
import io
import json
import os
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", CUDA_VISIBLE_DEVICES="-1")
import numpy as np

from audit_release import git
from check_v32_view_lineage import similarity_csv

HERE = Path(__file__).resolve().parent
REV = "1e5cb0aca5940877e713fce039c483c2cae7f15f"
ARCHIVE = "paper_repro/evidence/cpu-plan"


class FoldChecked(Exception):
    """Exit after scoring fold 1 without advancing the runner's random stream."""


def run(profile, scratch, *, data_root=None, fold_output=None, number=1, boundary=None, train_fold=None, next_boundary=None):
    os.environ["DHGCMDA_RUN_ROOT"] = str(scratch)
    import run_v20
    import v32_runs
    from v32_runs import top1_five_types

    def saved(relative):
        return git("show", f"{REV}:{ARCHIVE}/{relative}")

    for mode in ("c1", "c2", "c3"):
        folder = scratch / f"{mode}-cpu"
        folder.mkdir()
        for filename in ("config.json", "completion.json", *(f"fold_{i}.npz" for i in range(1, 6))):
            (folder / filename).write_bytes(saved(f"{folder.name}/{filename}"))
    (scratch / "calibration_lock.json").write_bytes(saved("calibration_lock.json"))
    run_name = f"v32-{profile}-1234-cpu"
    config = json.loads(saved(f"{run_name}/config.json"))
    data = HERE / "data/standard/v3.2_spld_paper"
    manifest = json.loads((HERE / "data/manifest.json").read_bytes())
    for filename, count, expected in (("DSSM3.2_3.csv", 271, ("D_SSM1.txt", "D_SSM2.txt")),
                                      ("mi_fun_sim_3.2_3.csv", 411, ("M_FSM.txt",))):
        buf = io.StringIO()
        np.savetxt(buf, similarity_csv(filename, count).astype(np.float32), fmt="%.17g", newline="\r\n")
        for target in expected:
            raw = buf.getvalue().encode()
            assert raw == (data / target).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == manifest["data"]["variants"]["standard"][target]

    runtime_root = data_root if data_root is not None else HERE / "data"
    if data_root is not None:
        assert hashlib.sha256((HERE / "data/manifest.json").read_bytes()).hexdigest() == config["input_manifest"]["dataset_sha256"]
        runtime_manifest = (runtime_root / "manifest.json").read_bytes()
        manifest["data"]["variants"]["standard"]["M_FSM.txt"] = hashlib.sha256(
            (runtime_root / "standard" / data.name / "M_FSM.txt").read_bytes()).hexdigest()
        assert json.loads(runtime_manifest) == manifest
        config["input_manifest"]["dataset_sha256"] = hashlib.sha256(runtime_manifest).hexdigest()
    if number not in range(1, 6) or (number > 1 and boundary is None):
        raise ValueError("A later fold needs the preceding control's pre-evaluation RNG state")
    archived = saved(f"{run_name}/fold_{number}.npz")
    result = dict(archive_revision=REV, profile=profile, fold=number, seed=1234,
                  reference_npz_sha256=hashlib.sha256(archived).hexdigest(), arrays={})
    train = train_fold or run_v20.train_full_fold
    current = 0

    def compare(train_epoch, model, fold, opt, args):
        nonlocal current
        current += 1
        if current < number:
            import torch
            with np.load(io.BytesIO(saved(f"{run_name}/fold_{current}.npz"))) as prev:
                for name, ids in zip(("test_pos","test_neg"), fold[3], strict=True):
                    np.testing.assert_array_equal(ids, prev[name])
                predictions = tuple(torch.from_numpy(prev[k]) for k in ("truth_pos","truth_neg","score_pos","score_neg"))
            if current == number - 1:
                result["control_rng_checkpoint_sha256"] = hashlib.sha256(boundary.read_bytes()).hexdigest()
                with np.load(boundary) as rng:
                    torch.set_rng_state(torch.from_numpy(rng["torch"]))
                    np.random.set_state(("MT19937", rng["words"], int(rng["offset"]), int(rng["cached"]), float(rng["value"])))
                    random.setstate((int(rng["version"]), tuple(map(int, rng["py"])), None))
            return predictions, 0
        actual = json.loads((scratch / run_name / "config.json").read_bytes())
        # The archived absolute checkout path is machine-specific. The runner
        # has verified the contents of every input file against its manifest.
        assert Path(actual["args"]["data_path"]).resolve() == (runtime_root / "standard").resolve()
        expected = {**config, "args": {**config["args"], "data_path": actual["args"]["data_path"]}}
        assert actual == expected
        with np.load(io.BytesIO(archived)) as reference:
            if fold_output is not None:
                import torch
                def digest_tensor(t):
                    return hashlib.sha256(t.detach().cpu().numpy().tobytes()).hexdigest()
                result["initial_state"] = {k: digest_tensor(t) for k, t in model.state_dict().items()}
                result["torch_rng"] = digest_tensor(torch.get_rng_state())
                result["fold_inputs"] = [[digest_tensor(v) for v in t] if isinstance(t, (list, tuple))
                                         else digest_tensor(t) for t in fold]
                result["input_manifest"] = actual["input_manifest"]
                output = {"fit_pos": fold[2][0].detach().cpu().numpy()}
            for key, ids in zip(("test_pos", "test_neg"), fold[3]):
                np.testing.assert_array_equal(ids.cpu().numpy() if hasattr(ids, "cpu") else ids, reference[key])
            predictions, result["optimizer_steps"] = train(train_epoch, model, fold, opt, args)
            for key, values in zip(("test_pos", "test_neg", "truth_pos", "truth_neg", "score_pos", "score_neg"),
                                   (*fold[3], *predictions), strict=True):
                value = np.asarray(values.detach().cpu() if hasattr(values, "detach") else values)
                ref = reference[key]
                assert value.shape == ref.shape and value.dtype == ref.dtype and np.isfinite(value).all()
                result["arrays"][key] = dict(shape=list(value.shape), dtype=str(value.dtype),
                    byte_equal=value.tobytes() == ref.tobytes(), max_abs=float(abs(value-ref).max()),
                    sha256=hashlib.sha256(value.tobytes()).hexdigest())
                if fold_output is not None:
                    output[key] = value
            if fold_output is not None:
                np.savez_compressed(fold_output, **output)
            result["replayed_top1"] = top1_five_types(np.asarray(predictions[0]), np.asarray(predictions[2]))
            result["historical_top1"] = top1_five_types(reference["truth_pos"], reference["score_pos"])
            destination = next_boundary or (boundary if number == 1 else None)
            if destination is not None:
                import torch
                assert all(row["byte_equal"] for row in result["arrays"].values())
                alg, words, offset, cached, value = np.random.get_state()
                version, py, gauss = random.getstate()
                assert alg == "MT19937" and gauss is None
                np.savez(destination, torch=torch.get_rng_state().numpy(), words=words, offset=offset,
                         cached=cached, value=value, version=version, py=py)
        raise FoldChecked

    sys.argv = ["run_v20.py", "v32", "--profile", profile, "--seed", "1234", "--device", "cpu"]
    with chdir(scratch), patch.object(v32_runs, "DATA", runtime_root), patch.object(run_v20, "train_full_fold", compare):
        try:
            run_v20.main()
        except FoldChecked:
            return result
    raise RuntimeError("The runner did not reach the fold comparison")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("K_star", "T_star"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="dhg-v32-fold1-") as folder:
        result = run(args.profile, Path(folder))
    args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    differences = [key for key, row in result["arrays"].items() if not row["byte_equal"]]
    if differences:
        raise SystemExit("Fold replay differs from the archive in " + ", ".join(differences))
