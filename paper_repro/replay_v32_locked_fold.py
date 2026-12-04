"""Replay fold 1 through the locked K*/T* CPU runner and compare its saved predictions."""
import argparse
from contextlib import chdir
import hashlib
import io
import json
import os
from pathlib import Path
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


def run(profile, scratch):
    os.environ["DHGCMDA_RUN_ROOT"] = str(scratch)
    import run_v20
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

    archived = saved(f"{run_name}/fold_1.npz")
    result = dict(archive_revision=REV, profile=profile, fold=1, seed=1234,
                  reference_npz_sha256=hashlib.sha256(archived).hexdigest(), arrays={})
    train = run_v20.train_full_fold

    def compare(train_epoch, model, fold, opt, args):
        actual = json.loads((scratch / run_name / "config.json").read_bytes())
        # The archived absolute checkout path is machine-specific. The runner
        # has verified the contents of every input file against its manifest.
        assert Path(actual["args"]["data_path"]).resolve() == data.parent.resolve()
        expected = {**config, "args": {**config["args"], "data_path": actual["args"]["data_path"]}}
        assert actual == expected
        with np.load(io.BytesIO(archived)) as reference:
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
            result["replayed_top1"] = top1_five_types(np.asarray(predictions[0]), np.asarray(predictions[2]))
            result["historical_top1"] = top1_five_types(reference["truth_pos"], reference["score_pos"])
        raise FoldChecked

    sys.argv = ["run_v20.py", "v32", "--profile", profile, "--seed", "1234", "--device", "cpu"]
    with chdir(scratch), patch.object(run_v20, "train_full_fold", compare):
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
