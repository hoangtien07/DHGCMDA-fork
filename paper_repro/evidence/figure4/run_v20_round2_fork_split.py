"""Round 2 on the first fork split, at epoch 650 and with validation-only selection."""
import argparse
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_info
from scipy.spatial.distance import pdist, squareform

from compare_v20_fork_round2 import OUT, HISTORY, prf, trainer


def run_scalar_target(data, fold, cfg, scalar, log):
    """Change only the tensor used as the type-loss target, after constructing the fit graph."""
    train = tuple(fold["train"].T)
    multi = np.zeros_like(data["Y"])
    multi[train] = data["Y"][train]
    single = np.zeros_like(multi)
    single[train] = np.eye(4, dtype=multi.dtype)[scalar[train]-1]
    assert np.all(single <= multi) and np.array_equal(single.any(2),multi.any(2))
    as_tensor = torch.tensor
    forward = trainer.DHGCMDA.forward
    audit = {}

    class AtFirstForward(Exception):
        pass

    def execute(probe):
        weights, targets, initial = [], [], {}
        def tensor(a, *args, **kwargs):
            if isinstance(a,np.ndarray) and a.shape == multi.shape:
                np.testing.assert_array_equal(a, multi)
                a = multi if probe else single
                targets.append(a[train].sum(0).astype(int).tolist())
            if isinstance(a,np.ndarray) and a.shape == (4,) and kwargs.get("dtype") == torch.float32:
                weights.append(a.astype(np.float32).tolist())
            return as_tensor(a, *args, **kwargs)

        def first(model,x,g,edges):
            for group, tensors in (("features",x),("graphs",g),("edges",edges),("parameters",model.state_dict())):
                h = hashlib.sha256()
                for t in tensors.values():
                    h.update(t.detach().contiguous().numpy().tobytes())
                initial[group] = h.hexdigest()
            initial["torch_rng"] = hashlib.sha256(torch.get_rng_state().numpy().tobytes()).hexdigest()
            assert len(weights) == len(targets) == 1
            if probe:
                audit.update(initial=initial, weights=weights[0], multilabel_counts=targets[0])
                raise AtFirstForward
            assert initial == audit["initial"] and weights[0] == audit["weights"]
            audit.update(scalar_counts=targets[0],
                         changed_fit_pairs=int((multi[train].sum(1)>1).sum()))
            return forward(model,x,g,edges)

        def observe(model,x,g,edges):
            return forward(model,x,g,edges) if initial else first(model,x,g,edges)

        trainer.seed_all(cfg.seed)
        with patch.object(torch,"tensor",tensor), patch.object(trainer.DHGCMDA,"forward",observe):
            return trainer.run_fold(data,fold,cfg,torch.device("cpu"),log)

    try:
        execute(True)
    except AtFirstForward:
        pass
    result = execute(False)
    return result, audit


def run(seed, scalar_fit=False, gip_variant=None):
    anchor = OUT.parent / "v20-direct-hgt/haswell-none.json"
    cfg = SimpleNamespace(**json.loads(anchor.read_bytes())["args"])
    libs = [lib for lib in threadpool_info() if lib["internal_api"] == "openblas"]
    assert libs and all((lib["architecture"],lib["num_threads"]) == ("Haswell",1) for lib in libs)
    assert (cfg.seed,cfg.epochs,cfg.eval_every,cfg.patience,cfg.early_stop,cfg.diag_leak,cfg.ablation) == (
        1234,650,10,10,1,0,"none")
    patience = cfg.patience
    cfg.seed = seed
    filename = "round2-fork-split" if seed == 1234 else f"round2-fork-split-seed{seed}"
    if scalar_fit:
        filename += "-scalar-fit"
    if gip_variant:
        previous = json.loads((OUT/f"{filename}.json").read_bytes())["fit_target_check"]
        filename += "-"+gip_variant
    cfg.patience = cfg.epochs // cfg.eval_every + 1  # Continue training past the ordinary stopping time.
    torch.set_num_threads(cfg.threads)
    trainer.seed_all(cfg.seed)
    with np.load(HISTORY/"data/v2.0.npz", allow_pickle=True) as ds:
        data = dict(ds)
    with np.load(OUT/"fork-splits.npz") as ds:
        fit, test, scalar = ds["train1"], ds["test1"], ds["scalar"]
    known = data["Y"].any(2)
    np.testing.assert_array_equal(known, scalar > 0)
    fit_mask = np.zeros_like(known)
    fit_mask[tuple(fit.T)] = True
    test_mask = np.zeros_like(known)
    test_mask[tuple(test.T)] = True
    val = np.argwhere(known & ~fit_mask & ~test_mask)
    assert (fit_mask.sum(),test_mask.sum(),len(val)) == (1072,268,158)
    assert not (fit_mask & test_mask).any() and (fit_mask | test_mask)[~known].sum() == 0
    with np.load(OUT/"joined-fold1.npz") as ds:
        np.testing.assert_array_equal(test, ds["ids_zero_based"])
        np.testing.assert_array_equal(scalar[tuple(test.T)], ds["scalar_code"])
        np.testing.assert_array_equal(data["Y"][tuple(test.T)] > 0, ds["all_types"])
    fold = {"train":fit, "test":test, "val":val}
    fit_gip = trainer.gip(fit_mask.astype(np.float32))
    if gip_variant:
        assert data["sim_m1"].ndim == 0
        if gip_variant == "fork-gip":
            with np.load(OUT/"fork-fit-gip.npz") as ds:
                source, supplied = ds["source"], ds["gip"]
            assert source.sum() == 5004
        else:
            source = fit_mask
            a = source.astype(np.float64)
            degree = a.sum(1)
            distance = degree[:, None]+degree[None, :]-2*(a@a.T)
            supplied = np.exp(-distance/degree.mean()).astype(np.float32)
        assert source.dtype == np.bool_ and supplied.dtype == np.float32
        np.testing.assert_array_equal(source & known, fit_mask)
        distance = squareform(pdist(source, metric="sqeuclidean"))
        np.testing.assert_array_equal(np.exp(-distance/source.sum(1).mean()).astype(np.float32), supplied)
        data["sim_m1"] = supplied
    forward, scorer = trainer.DHGCMDA.forward, trainer.top1
    val_scores, test_scores = [], []
    curve = []
    guard = []

    def capture(model, x, g, edges):
        if not guard:
            for view in ("m1", "m2", "d1", "d2"):
                expected = fit_mask if view.startswith("m") else fit_mask.T
                np.testing.assert_array_equal(x[view][:,-expected.shape[1]:].numpy(), expected)
            np.testing.assert_array_equal(x["m1"][:,:len(known)].numpy(), supplied if gip_variant else fit_gip)
            if gip_variant:
                # Substituting the old m1 view must reproduce both original aggregate digests.
                old_x = np.hstack([fit_gip, fit_mask.astype(np.float32)])
                for name, actual, old_m1 in (("features", x, old_x), ("graphs", g, trainer.knn_G(old_x,cfg.K).numpy())):
                    digest = hashlib.sha256()
                    for key, value in actual.items():
                        digest.update((old_m1 if key == "m1" else value.numpy()).tobytes())
                    assert digest.hexdigest() == previous["initial"][name]
            i,j = edges[trainer.META[1][0]].numpy()
            adjacency = np.zeros_like(known)
            adjacency[i,j] = True
            np.testing.assert_array_equal(adjacency,fit_mask)
            guard.append(True)
        outputs = forward(model,x,g,edges)
        if not model.training:
            scores = outputs[1].detach().numpy()
            val_scores.append(scores[tuple(val.T)].copy())
            test_scores.append(scores[tuple(test.T)].copy())
        return outputs

    def record(y,p):
        metrics = scorer(y,p)
        if len(y) == len(val):
            np.testing.assert_array_equal(y,data["Y"][tuple(val.T)])
            np.testing.assert_array_equal(p,val_scores[-1])
            curve.append(metrics["top1_f1"])
        else:
            np.testing.assert_array_equal(y,data["Y"][tuple(test.T)])
            np.testing.assert_array_equal(p,test_scores[-1])
        return metrics

    audit = None
    def log(msg):
        print(msg,flush=True)
    with patch.object(trainer.DHGCMDA,"forward",capture), patch.object(trainer,"top1",record):
        if scalar_fit:
            result, audit = run_scalar_target(data,fold,cfg,scalar,log)
        else:
            result = trainer.run_fold(data,fold,cfg,torch.device("cpu"),log)
    assert len(curve) == 65 and len(test_scores) == len(val_scores) == 66 and guard
    global_best = int(np.argmax(curve))
    assert result["best_epoch"] == (global_best+1)*cfg.eval_every
    np.testing.assert_array_equal(test_scores[-1], test_scores[global_best])
    selected = 0
    for last, value in enumerate(curve):
        if value > curve[selected]:
            selected = last
        if last-selected == patience:
            break
    fixed = len(curve)-1
    epochs = {"fixed":650, "selected":(selected+1)*10, "stopped":(last+1)*10}
    raw = dict(fit=fit,val=val,test=test,val_scores=val_scores[:-1],val_f1=curve,
               fixed=test_scores[fixed],selected=test_scores[selected])
    np.savez_compressed(OUT/f"{filename}.npz", **raw)
    report = {"seed":cfg.seed, "kernel":"Haswell", "epochs":epochs, "val_best_before_stop":curve[selected],
              "val_at_650":curve[fixed], "reserve_support":data["Y"][tuple(val.T)].sum(0).astype(int).tolist()}
    if audit is not None:
        report["fit_target_check"] = audit
    if gip_variant:
        for key in previous:
            if key != "initial":
                assert audit[key] == previous[key]
        for key, value in previous["initial"].items():
            assert (audit["initial"][key] != value) == (key in ("features","graphs"))
        report["gip_source"] = {"links":int(source.sum()), "typed_fit":int(fit_mask.sum()),
                                "typed_validation":int(source[tuple(val.T)].sum()),
                                "typed_test":int(source[tuple(test.T)].sum()),
                                "untyped":int((source & ~known).sum())}
    with np.load(OUT/"joined-fold1.npz") as ds:
        scalar_truth = np.eye(4,dtype=bool)[ds["scalar_code"]-1]
        multi = ds["all_types"]
        single = multi.sum(1) == 1
        for name,p in (("previous_round2", ds["round2"]), ("fork_masked",ds["fork-fit-only-fold1"] ),
                       ("fork_original",ds["fork-fold1"]),("selected",raw["selected"]),("fixed",raw["fixed"])):
            report[name] = {"scalar":prf(scalar_truth,p),"multi":prf(multi,p),
                            "single":prf(multi[single],p[single])}
    (OUT/f"{filename}.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())
    print(json.dumps(report,indent=2))


def compare_targets(seed, gip_variant=None):
    base = "round2-fork-split" if seed == 1234 else f"round2-fork-split-seed{seed}"
    old_name = f"{base}-scalar-fit" if gip_variant else base
    new_name = f"{base}-scalar-fit-{gip_variant}" if gip_variant else f"{base}-scalar-fit"
    path = OUT/f"{new_name}.json"
    report = json.loads(path.read_bytes())
    paired = {}
    before_key, after_key = ("fit_gip", "fork_gip") if gip_variant else ("multilabel_fit", "scalar_fit")
    with (np.load(OUT/f"{old_name}.npz") as before, np.load(OUT/f"{new_name}.npz") as after,
          np.load(OUT/"joined-fold1.npz") as joined):
        for split in ("fit","val","test"):
            np.testing.assert_array_equal(before[split],after[split])
        np.testing.assert_array_equal(after["test"], joined["ids_zero_based"])
        truth = joined["scalar_code"]
        for phase in ("fixed","selected"):
            old, new = (z[phase].argmax(1)+1 for z in (before,after))
            gains = (new==truth) & (old!=truth)
            losses = (new!=truth) & (old==truth)
            paired[phase] = {
                "changed_top1": int((new!=old).sum()), "gained_hits": int(gains.sum()), "lost_hits": int(losses.sum()),
                f"{before_key}_hits_by_class": np.bincount(truth[old==truth],minlength=5)[1:].tolist(),
                f"{after_key}_hits_by_class": np.bincount(truth[new==truth],minlength=5)[1:].tolist(),
            }
    report["paired_test"] = paired
    path.write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=(1234, 1), default=1234)
    parser.add_argument("--scalar-fit", action="store_true", help="Use the last CSV type at fit, keeping multilabel weights.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fork-gip", dest="gip_variant", action="store_const", const="fork-gip",
                       help="Use the miRNA GIP captured at the masked fork's first forward.")
    group.add_argument("--fit-gip-f64", dest="gip_variant", action="store_const", const="fit-gip-f64",
                       help="Use the fork's GIP arithmetic on the original typed fit links.")
    args = parser.parse_args()
    if args.gip_variant and not (args.scalar_fit and args.seed == 1):
        parser.error("GIP comparisons require --seed 1 --scalar-fit for the paired comparison")
    run(args.seed, args.scalar_fit, args.gip_variant)
    if args.scalar_fit:
        compare_targets(args.seed, args.gip_variant)
