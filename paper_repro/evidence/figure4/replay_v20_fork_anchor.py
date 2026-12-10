"""Capture predictions and input exposure for the K=7 seed=1 fork."""
import io
import hashlib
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


def end_rng_equal(fold):
    import numpy as np
    with (np.load(OUT/f"fork-fold{fold}-rng.npz") as a,
          np.load(OUT/f"fork-fit-only-fold{fold}-rng.npz") as b):
        return {key: np.array_equal(a[key], b[key]) for key in ("python_rng", "numpy_rng", "torch_rng")}


def expanded_ids(splits, index):
    import numpy as np
    added = json.loads((OUT/"cl-coverage-inventory.json").read_bytes())["extension"]["added_test_ids"]
    fit = np.concatenate([splits[f"train{index}"], *(pairs for i, pairs in enumerate(added, 1) if i != index)])
    test = np.concatenate([splits[f"test{index}"], added[index-1]])
    np.testing.assert_array_equal(np.unique(np.concatenate([fit, test]), axis=0), np.argwhere(splits["scalar"] > 0))
    assert len(fit) + len(test) == 1498
    return fit, test


def capture(fit_only, capture_gip=False, fold_index=None, matched_starts=False, original_gip=False, mask_gip_only=False, no_hgt=False, direct_fusion=False, train_seed=None, expanded=False):
    sys.path.insert(0, str(Path.cwd()))
    import main_experiments_hetero1 as fork
    import numpy as np
    from param import parameter_parser

    args = parameter_parser()
    if no_hgt:
        args.ablation = "no_hgt"
    assert (args.K_neigs, args.epoch, args.seed, fork.torch.get_num_threads()) == ([7], 650, 1, 14)
    # The original log records cache hits for similarity matrices and indices.
    first = fork.prepare_data(args)
    assert first is not None
    del first
    fork.seed_torch(args.seed)
    original_prepare, original_train = fork.prepare_data, fork.train_epoch_optimized
    saved = {}
    index = fold_index or 1
    prefix = "fork-fit-only" if fit_only else "fork"
    rng_source = prefix
    if args.ablation == "no_cl":
        prefix = "fork-fit-only-no-cl"
    if no_hgt:
        prefix = "fork-fit-only-direct-fusion" if direct_fusion else "fork-fit-only-no-hgt"
    if original_gip:
        prefix = "fork-fit-original-gip"
    if matched_starts:
        prefix, rng_source = "fork-matched-start", "fork-fit-only"
    if mask_gip_only:
        prefix, rng_source = "fork-original-types-fit-gip", "fork-fit-only"
    if train_seed is not None:
        prefix += f"-seed{train_seed}"
        rng_source = f"fork-fit-only-seed{train_seed}"
    if expanded:
        prefix += "-1498"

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
            if index == 1 and train_seed is not None:
                fork.seed_torch(train_seed)
            if index > 1:
                with np.load(OUT/f"{rng_source}-fold{index-1}-rng.npz") as state:
                    fork.torch.set_rng_state(fork.torch.from_numpy(state["torch_rng"]))
                    version, values, gaussian = json.loads(state["python_rng"].item())
                    random.setstate((version, tuple(values), gaussian))
                    algorithm, keys, pos, has_gauss, cached = json.loads(state["numpy_rng"].item())
                    np.random.set_state((algorithm, np.array(keys,dtype=np.uint32), pos, has_gauss, cached))
            print(f"Training {prefix} fold {index}/5", flush=True)
        return ds

    def train(model, data, opt, args):
        if expanded:
            with np.load(OUT/"fork-splits.npz") as splits:
                fit, test = expanded_ids(splits, index)
                for slot, part, ids in ((2, "train", fit), (3, "test", test)):
                    np.testing.assert_array_equal(data[slot][0].numpy(), splits[f"{part}{index}"])
                    assert not splits["scalar"][tuple(data[slot][1].numpy().T)].any()
            data = list(data)
            data[2] = [fork.torch.as_tensor(fit), data[2][1]]
            data[3] = [fork.torch.as_tensor(test), data[3][1]]
        test = data[3][0].cpu().numpy()
        if train_seed is not None:
            digest = hashlib.sha256()
            for parameter in model.parameters():
                digest.update(parameter.detach().cpu().numpy().tobytes())
            saved["initial_parameters_sha256"] = digest.hexdigest()
            saved["training_seed"] = train_seed
            if expanded:
                with np.load(OUT/f"{rng_source}-fold{index}.npz") as old:
                    assert digest.hexdigest() == old["initial_parameters_sha256"].item()
        if fit_only or mask_gip_only:
            data = list(data)
            original = data[4]
            ids = tuple(data[2][0].T)
            fit_types = fork.torch.zeros_like(original)
            fit_types[ids] = original[ids]
            if fit_only:
                data[4] = fit_types
            def gip(a):
                degree = a.sum(1)
                distance = degree[:, None]+degree[None, :]-2*(a@a.T)
                return fork.torch.from_numpy(np.exp(-distance/degree.mean())).float()
            rows = np.loadtxt("v2.0_495m383D/all_mirna_disease_pairs.csv", delimiter=",", dtype=int)
            background = np.zeros(original.shape, np.float64)
            background[rows[:,0]-1, rows[:,1]-1] = rows[:,2] > 0
            np.testing.assert_allclose(gip(background).numpy(), data[9].cpu().numpy(), atol=1e-7, rtol=0)
            if original_gip:
                assert background.sum() == 5430 and background[original.numpy()>0].all()
                assert (data[4].numpy()>0).sum() == 1072
                saved["gip_source_pairs"] = int(background.sum())
                saved["gip_test_pairs"] = int(background[tuple(test.T)].sum())
                saved["gip_sha256"] = hashlib.sha256(data[9].cpu().numpy().tobytes()).hexdigest()
            else:
                background[(original.numpy()>0) & (fit_types.numpy()==0)] = 0
                assert not background[tuple(test.T)].any()
                data[9] = gip(background)
                saved["gip_source_pairs_after_mask"] = int(background.sum())
                if expanded:
                    assert background.sum() == 5430-len(test) and (fit_types > 0).sum() == len(fit)
                if mask_gip_only:
                    assert background.sum() == 5004 and (data[4].numpy()>0).sum() == 1498
                    saved["gip_sha256"] = hashlib.sha256(data[9].numpy().tobytes()).hexdigest()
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
        if args.ablation == "no_cl":
            assert model.ablation_mode == "no_cl" and model.enable_inter_view_cl
            audit = dict(zero_cl_forwards=0, cl_leaf_backward_calls=0)
            def check_backward(grad):
                assert grad.item() == 1.0
                audit["cl_leaf_backward_calls"] += 1
            def check_cl(module, inputs, result):
                if module.training:
                    for loss in result[1:3]:
                        assert loss.is_leaf and loss.requires_grad and loss.item() == 0.0
                        loss.register_hook(check_backward)
                    audit["zero_cl_forwards"] += 1
            model.register_forward_hook(check_cl)
        if no_hgt:
            assert model.ablation_mode == "no_hgt" and len(model.hgt_layers) > 0
            source_key = "directly_from_fusion" if direct_fusion else "directly_from_transforms"
            calls = dict(hgt=0, predictor_train=0, predictor_eval=0)
            calls[source_key] = 0
            source_tensors = {}
            def hgt_call(module, inputs):
                calls["hgt"] += 1
            def predictor_call(module, inputs):
                calls["predictor_train" if module.training else "predictor_eval"] += 1
                if all(x is source_tensors.get(key) for key,x in zip(("miRNA","disease"),inputs,strict=True)):
                    calls[source_key] += 1
                source_tensors.clear()
            for layer in model.hgt_layers:
                layer.register_forward_pre_hook(hgt_call)
            if direct_fusion:
                # Replace after construction so the shared modules retain the same initialization.
                for key in model.node_transformers:
                    layer = model.node_transformers[key]
                    assert isinstance(layer, fork.torch.nn.Linear) and layer.in_features == layer.out_features
                    model.node_transformers[key] = fork.torch.nn.Identity()
                sources = {"miRNA":model.AM_mi, "disease":model.AM_dis}
            else:
                sources = model.node_transformers
            for key, layer in sources.items():
                layer.register_forward_hook(lambda m, x, y, k=key: source_tensors.update({k:y}))
            model.association_predictor.register_forward_pre_hook(predictor_call)
        y, zero, p, pzero = original_train(model, data, opt, args)
        if args.ablation == "no_cl":
            assert audit == dict(zero_cl_forwards=args.epoch, cl_leaf_backward_calls=2*args.epoch)
            saved.update(audit)
        if no_hgt:
            assert calls["hgt"] == 0 and calls["predictor_train"] == args.epoch and calls["predictor_eval"] >= 1
            assert calls[source_key] == calls["predictor_train"] + calls["predictor_eval"]
            saved.update(calls)
        saved.update(test=test, fit=data[2][0].cpu().numpy(), labels=y.cpu().numpy(), scores=p.cpu().numpy())
        np.testing.assert_array_equal(np.zeros_like(saved["labels"]) if fit_only else saved["labels"],
                                      saved["visible_in_first_forward"])
        assert saved["scores"].shape == (len(test) if expanded else 268, 5)
        return y, zero, p, pzero

    class FoldComplete(Exception):
        pass

    evaluate = fork.evaluate_optimized_with_comprehensive_metrics
    def finish(*args):
        metrics = evaluate(*args)
        top1 = metrics[2]
        name = f"{prefix}-fold{index}"
        with np.load(OUT/"fork-splits.npz") as splits:
            fit, test = expanded_ids(splits, index) if expanded else (splits[f"train{index}"], splits[f"test{index}"])
            np.testing.assert_array_equal(saved["test"], test)
            np.testing.assert_array_equal(saved["fit"], fit)
            if expanded:
                np.testing.assert_array_equal(saved["labels"], splits["scalar"][tuple(test.T)])
        if fold_index and (OUT/f"{name}.npz").exists() and (OUT/f"{name}.json").exists():
            with np.load(OUT/f"{name}.npz") as old:
                for key, value in saved.items():
                    np.testing.assert_array_equal(value, old[key])
            assert top1 == json.loads((OUT/f"{name}.json").read_bytes())
        else:
            np.savez_compressed(OUT/f"{name}.npz", **saved)
            (OUT/f"{name}.json").write_text(json.dumps(top1, indent=2)+"\n", encoding="utf-8")
        if fold_index:
            if fit_only and not original_gip:
                assert saved["gip_source_pairs_after_mask"] == (5430-len(test) if expanded else 5004)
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
    no_hgt = "--no-hgt" in sys.argv
    no_cl = "--no-cl" in sys.argv
    if no_cl:
        sys.argv.remove("--no-cl")
        if not (fit_only and all_folds) or no_hgt or "--original-gip" in sys.argv:
            raise SystemExit("--no-cl requires --fit-only --all-folds and masked GIP")
    direct_fusion = "--direct-fusion" in sys.argv
    if direct_fusion:
        sys.argv.remove("--direct-fusion")
        if not no_hgt:
            raise SystemExit("--direct-fusion requires --no-hgt")
    if no_hgt:
        sys.argv.remove("--no-hgt")
        if not (fit_only and all_folds) or "--original-gip" in sys.argv:
            raise SystemExit("--no-hgt requires --fit-only --all-folds and masked GIP")
    mask_gip_only = "--mask-gip-only" in sys.argv
    if mask_gip_only:
        sys.argv.remove("--mask-gip-only")
        if not all_folds or fit_only or "--matched-starts" in sys.argv:
            raise SystemExit("--mask-gip-only uses original types and matched starts with --all-folds")
    original_gip = "--original-gip" in sys.argv
    if original_gip:
        sys.argv.remove("--original-gip")
        if not (fit_only and all_folds):
            raise SystemExit("--original-gip requires --fit-only --all-folds")
    matched_starts = "--matched-starts" in sys.argv
    if matched_starts:
        sys.argv.remove("--matched-starts")
        if fit_only or not all_folds:
            raise SystemExit("--matched-starts compares original inputs with --all-folds")
    if all_folds:
        sys.argv.remove("--all-folds")
        if "--capture-gip" in sys.argv:
            raise SystemExit("--all-folds requires a full training run")
    capture_gip = "--capture-gip" in sys.argv
    if capture_gip:
        sys.argv.remove("--capture-gip")
        if not fit_only:
            raise SystemExit("--capture-gip requires --fit-only")
    train_seed = None
    if "--train-seed" in sys.argv:
        pos = sys.argv.index("--train-seed")
        train_seed = int(sys.argv[pos+1])
        del sys.argv[pos:pos+2]
        if not (all_folds and fit_only) or no_hgt or original_gip:
            raise SystemExit("--train-seed requires masked full/no_cl five-fold runs")
    expanded = "--expanded" in sys.argv
    if expanded:
        sys.argv.remove("--expanded")
        if train_seed != 1234:
            raise SystemExit("--expanded requires --fit-only --all-folds --train-seed 1234")
    if sys.argv[1:]:
        capture(fit_only, capture_gip, int(os.environ["DHGCMDA_FORK_FOLD"]) if all_folds else None,
                matched_starts, original_gip, mask_gip_only, no_hgt, direct_fusion, train_seed, expanded)
    else:
        archive = subprocess.check_output(["git", "archive", "--format=zip", SOURCE,
                                           "*.py", "v2.0_495m383D"], cwd=ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(io.BytesIO(archive)) as z:
                z.extractall(tmp)
            command = [sys.executable, "-B", "-u", __file__, "--device", "cpu", "--seed", "1", "--K_neigs", "7",
                       *(["--fit-only"] if fit_only else []), *(["--capture-gip"] if capture_gip else []),
                       *(["--all-folds"] if all_folds else []), *(["--matched-starts"] if matched_starts else []),
                       *(["--original-gip"] if original_gip else []), *(["--mask-gip-only"] if mask_gip_only else []),
                       *(["--no-hgt"] if no_hgt else []), *(["--direct-fusion"] if direct_fusion else []),
                       *(["--train-seed", str(train_seed)] if train_seed is not None else []),
                       *(["--expanded"] if expanded else []),
                       *(["--ablation", "no_cl"] if no_cl else [])]
            env = dict(os.environ, PYTHONIOENCODING="utf-8", DHGCMDA_N_THREADS="14")
            for index in range(1, 6 if all_folds else 2):
                if all_folds:
                    env["DHGCMDA_FORK_FOLD"] = str(index)
                    prefix = "fork-fit-only" if fit_only else "fork"
                    if no_cl:
                        prefix = "fork-fit-only-no-cl"
                    if train_seed is not None:
                        prefix += f"-seed{train_seed}"
                    if expanded:
                        prefix += "-1498"
                    if no_hgt:
                        prefix = "fork-fit-only-direct-fusion" if direct_fusion else "fork-fit-only-no-hgt"
                    if original_gip:
                        prefix = "fork-fit-original-gip"
                    if mask_gip_only:
                        prefix = "fork-original-types-fit-gip"
                    if matched_starts:
                        if index == 1 or all(end_rng_equal(index-1).values()):
                            continue
                        prefix = "fork-matched-start"
                    if all((OUT/f"{prefix}-fold{index}{suffix}").exists()
                           for suffix in (".npz", ".json", "-rng.npz")):
                        continue
                subprocess.run(command, cwd=tmp, env=env, check=True)
