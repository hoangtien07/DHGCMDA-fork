"""Round 2 on the first fork split, at epoch 650 and with validation-only selection."""
import argparse
import json
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_info

from compare_v20_fork_round2 import OUT, HISTORY, prf, trainer


def run(seed):
    anchor = OUT.parent / "v20-direct-hgt/haswell-none.json"
    cfg = SimpleNamespace(**json.loads(anchor.read_bytes())["args"])
    libs = [lib for lib in threadpool_info() if lib["internal_api"] == "openblas"]
    assert libs and all((lib["architecture"],lib["num_threads"]) == ("Haswell",1) for lib in libs)
    assert (cfg.seed,cfg.epochs,cfg.eval_every,cfg.patience,cfg.early_stop,cfg.diag_leak,cfg.ablation) == (
        1234,650,10,10,1,0,"none")
    patience = cfg.patience
    cfg.seed = seed
    filename = "round2-fork-split" if seed == 1234 else f"round2-fork-split-seed{seed}"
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
    forward, scorer = trainer.DHGCMDA.forward, trainer.top1
    val_scores, test_scores = [], []
    curve = []
    guard = []

    def capture(model, x, g, edges):
        if not guard:
            for view in ("m1", "m2", "d1", "d2"):
                expected = fit_mask if view.startswith("m") else fit_mask.T
                np.testing.assert_array_equal(x[view][:,-expected.shape[1]:].numpy(), expected)
            np.testing.assert_array_equal(x["m1"][:,:len(known)].numpy(),trainer.gip(fit_mask.astype(np.float32)))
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

    with patch.object(trainer.DHGCMDA,"forward",capture), patch.object(trainer,"top1",record):
        result = trainer.run_fold(data,fold,cfg,torch.device("cpu"),lambda msg: print(msg,flush=True))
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=(1234, 1), default=1234)
    run(parser.parse_args().seed)
