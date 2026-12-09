"""Capture predictions and input exposure for the K=7 seed=1 fork."""
import io
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zipfile


ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "fork-round2"
SOURCE = "07fd9648d4e1bd3ef454322de09b02c0087e0e6b"


def capture(fit_only, capture_gip=False, fold_index=None):
    sys.path.insert(0, str(Path.cwd()))
    import main_experiments_hetero1 as fork
    import numpy as np
    from param import parameter_parser

    args = parameter_parser()
    assert (args.K_neigs, args.epoch, args.seed, fork.torch.get_num_threads()) == ([7], 650, 1, 14)
    # The original log records cache hits for similarity matrices and indices.
    first = fork.prepare_data(args)
    assert first is not None
    del first
    fork.seed_torch(args.seed)
    original_prepare, original_train = fork.prepare_data, fork.train_epoch_optimized
    saved = {}
    index = fold_index or 1

    def prepare(args):
        ds = original_prepare(args)
        scalar = ds["md_true"].cpu().numpy()
        np.testing.assert_array_equal(scalar, ds["md_p"].cpu().numpy())
        arrays = {"scalar": scalar.astype(np.int8)}
        for i, split in enumerate(ds["md"], 1):
            for part in ("test", "train"):
                arrays[f"{part}{i}"] = split[part][0].cpu().numpy()
        OUT.mkdir(exist_ok=True)
        path = OUT/"fork-splits.npz"
        if path.exists():
            with np.load(path) as old:
                for key, value in arrays.items():
                    np.testing.assert_array_equal(old[key], value)
        else:
            np.savez_compressed(path, **arrays)
        if fold_index:
            ds["md"] = [ds["md"][index-1]]
            if index > 1:
                with np.load(OUT/f"fork-fit-only-fold{index-1}-rng.npz") as state:
                    fork.torch.set_rng_state(fork.torch.from_numpy(state["torch_rng"]))
                    version, values, gaussian = json.loads(state["python_rng"].item())
                    random.setstate((version, tuple(values), gaussian))
                    algorithm, keys, pos, has_gauss, cached = json.loads(state["numpy_rng"].item())
                    np.random.set_state((algorithm, np.array(keys,dtype=np.uint32), pos, has_gauss, cached))
            print(f"Training masked fork fold {index}/5", flush=True)
        return ds

    def train(model, data, opt, args):
        test = data[3][0].cpu().numpy()
        if fit_only:
            data = list(data)
            original = data[4]
            ids = tuple(data[2][0].T)
            data[4] = fork.torch.zeros_like(original)
            data[4][ids] = original[ids]
            def gip(a):
                degree = a.sum(1)
                distance = degree[:, None]+degree[None, :]-2*(a@a.T)
                return fork.torch.from_numpy(np.exp(-distance/degree.mean())).float()
            rows = np.loadtxt("v2.0_495m383D/all_mirna_disease_pairs.csv", delimiter=",", dtype=int)
            background = np.zeros(original.shape, np.float64)
            background[rows[:,0]-1, rows[:,1]-1] = rows[:,2] > 0
            np.testing.assert_allclose(gip(background).numpy(), data[9].cpu().numpy(), atol=1e-7, rtol=0)
            background[(original.numpy()>0) & (data[4].numpy()==0)] = 0
            assert not background[tuple(test.T)].any()
            data[9] = gip(background)
            saved["gip_source_pairs_after_mask"] = int(background.sum())
        scalar = data[4].cpu().numpy()
        def first_input(module, inputs):
            np.testing.assert_array_equal(inputs[0][:, :scalar.shape[1]].detach().cpu().numpy(), scalar)
            np.testing.assert_array_equal(inputs[1][:, :scalar.shape[0]].detach().cpu().numpy(), scalar.T)
            saved["visible_in_first_forward"] = scalar[tuple(test.T)].copy()
            np.testing.assert_array_equal(inputs[0][:,scalar.shape[1]:].detach().cpu().numpy(), data[9].cpu().numpy())
            i, j = inputs[-1]["miRNA","associates","disease"].edge_index.cpu().numpy()
            adjacency = np.zeros(scalar.shape, bool)
            adjacency[i,j] = True
            np.testing.assert_array_equal(adjacency, scalar > 0)
            hook.remove()
            if capture_gip:
                np.savez_compressed(OUT/"fork-fit-gip.npz", source=background.astype(bool),
                                    gip=data[9].cpu().numpy())
                raise FoldComplete
        hook = model.register_forward_pre_hook(first_input)
        y, zero, p, pzero = original_train(model, data, opt, args)
        saved.update(test=test, fit=data[2][0].cpu().numpy(), labels=y.cpu().numpy(), scores=p.cpu().numpy())
        np.testing.assert_array_equal(np.zeros_like(saved["labels"]) if fit_only else saved["labels"],
                                      saved["visible_in_first_forward"])
        assert saved["scores"].shape == (268, 5)
        return y, zero, p, pzero

    class FoldComplete(Exception):
        pass

    evaluate = fork.evaluate_optimized_with_comprehensive_metrics
    def finish(*args):
        metrics = evaluate(*args)
        top1 = metrics[2]
        name = ("fork-fit-only" if fit_only else "fork") + f"-fold{index}"
        with np.load(OUT/"fork-splits.npz") as splits:
            np.testing.assert_array_equal(saved["test"], splits[f"test{index}"])
            np.testing.assert_array_equal(saved["fit"], splits[f"train{index}"])
        if fold_index and (OUT/f"{name}.npz").exists() and (OUT/f"{name}.json").exists():
            with np.load(OUT/f"{name}.npz") as old:
                for key, value in saved.items():
                    np.testing.assert_array_equal(value, old[key])
            assert top1 == json.loads((OUT/f"{name}.json").read_bytes())
        else:
            np.savez_compressed(OUT/f"{name}.npz", **saved)
            (OUT/f"{name}.json").write_text(json.dumps(top1, indent=2)+"\n", encoding="utf-8")
        if fold_index:
            assert saved["gip_source_pairs_after_mask"] == 5004
            algorithm, keys, pos, has_gauss, cached = np.random.get_state()
            path = OUT/f"{name}-rng.npz"
            pending = path.with_suffix(".tmp.npz")
            np.savez_compressed(pending, torch_rng=fork.torch.get_rng_state().numpy(),
                                python_rng=json.dumps(random.getstate()),
                                numpy_rng=json.dumps([algorithm, keys.tolist(), pos, has_gauss, cached]))
            pending.replace(path)
        raise FoldComplete

    with patch.object(fork, "prepare_data", prepare), patch.object(fork, "train_epoch_optimized", train), \
            patch.object(fork, "evaluate_optimized_with_comprehensive_metrics", finish):
        try:
            fork.main_optimized(args)
        except FoldComplete:
            return
        raise RuntimeError("Fork ended without the expected fold predictions")


if __name__ == "__main__":
    fit_only = "--fit-only" in sys.argv
    if fit_only:
        sys.argv.remove("--fit-only")
    all_folds = "--all-folds" in sys.argv
    if all_folds:
        sys.argv.remove("--all-folds")
        if not fit_only or "--capture-gip" in sys.argv:
            raise SystemExit("--all-folds requires --fit-only and a full training run")
    capture_gip = "--capture-gip" in sys.argv
    if capture_gip:
        sys.argv.remove("--capture-gip")
        if not fit_only:
            raise SystemExit("--capture-gip requires --fit-only")
    if sys.argv[1:]:
        capture(fit_only, capture_gip, int(os.environ["DHGCMDA_MASKED_FOLD"]) if all_folds else None)
    else:
        archive = subprocess.check_output(["git", "archive", "--format=zip", SOURCE,
                                           "*.py", "v2.0_495m383D"], cwd=ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(io.BytesIO(archive)) as z:
                z.extractall(tmp)
            command = [sys.executable, "-B", "-u", __file__, "--device", "cpu", "--seed", "1", "--K_neigs", "7",
                       *(["--fit-only"] if fit_only else []), *(["--capture-gip"] if capture_gip else []),
                       *(["--all-folds"] if all_folds else [])]
            env = dict(os.environ, PYTHONIOENCODING="utf-8", DHGCMDA_N_THREADS="14")
            for index in range(1, 6 if all_folds else 2):
                if all_folds:
                    env["DHGCMDA_MASKED_FOLD"] = str(index)
                    if all((OUT/f"fork-fit-only-fold{index}{suffix}").exists()
                           for suffix in (".npz", ".json", "-rng.npz")):
                        continue
                subprocess.run(command, cwd=tmp, env=env, check=True)
