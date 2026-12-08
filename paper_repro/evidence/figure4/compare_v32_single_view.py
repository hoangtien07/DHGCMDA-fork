"""Five paired R4 CV-type folds, with validation-selected checkpoints."""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_limits

OUT = Path(__file__).resolve().parent / "v32-single-view-cv"
R4 = OUT.parents[3] / "faithful_repro"
sys.path.insert(0,str(R4/"code"))
import faithful_r4 as r4


def run(only_fold, seed, fit_seed=None):
    if fit_seed is None:
        fit_seed = seed
    output = OUT if seed==1234 else OUT/f"seed{seed}"
    if fit_seed != seed:
        output = OUT/f"split{seed}-fit{fit_seed}"
    output.mkdir(parents=True,exist_ok=True)
    source = R4/"code/faithful_r4.py"
    data_path = R4/"data/v3.2_ref_MDAv3.2-3.npz"
    old_path = R4/"results_r4"/f"v3.2_ref_MDAv3.2-3_type_none_s{seed}.json"
    hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,data_path,old_path)}
    old = json.loads(old_path.read_bytes())
    a = SimpleNamespace(**old["args"])
    assert (a.seed,a.folds,a.epochs,a.early_stop,a.patience,a.eval_every)==(seed,5,650,1,10,10)
    with np.load(data_path, allow_pickle=True) as z:
        data = {k:z[k] for k in z.files}
    torch.set_num_threads(a.threads)
    folds = r4.make_splits(data["Y"],a,np.random.default_rng(a.seed))
    a.seed = fit_seed
    ids = np.vstack([f["test"] for f in folds])
    np.testing.assert_array_equal(np.unique(ids,axis=0),np.argwhere(data["Y"].any(axis=2)))
    assert len(ids)==8735
    keys = ("top1_precision","top1_recall","top1_f1")
    scores = {}
    paired = []
    for i,fold in enumerate(folds):
        if only_fold is not None and i!=only_fold:
            continue
        ids = fold["test"]
        truth = data["Y"][tuple(ids.T)] > 0
        assert (len(fold["train"]),len(fold["val"]),len(ids))==(6289,699,1747)
        assert len(np.unique(np.vstack([fold["train"],fold["val"],ids]),axis=0))==8735
        for arm in ("none","no_dv"):
            a.ablation = arm
            file = output/f"fold{i}-{arm}.npz"
            if not file.exists():
                last = {}
                original = r4.top1
                def record(y,p):
                    last.update(y=y, p=p)
                    return original(y,p)
                r4.seed_all(a.seed+i)
                with patch.object(r4,"top1",record):
                    result = r4.run_fold(data,fold,a,torch.device("cpu"),lambda _: None)
                np.testing.assert_array_equal(last["y"],truth)
                np.testing.assert_allclose([result[k] for k in keys],
                                           [original(truth,last["p"])[k] for k in keys],rtol=0,atol=0)
                tmp = file.with_suffix(f".{os.getpid()}.tmp.npz")
                np.savez_compressed(tmp, test=ids, truth=truth, probabilities=last["p"], arm=arm,
                                    seed=fit_seed, split_seed=seed, hashes=json.dumps(hashes),
                                    epoch=result["best_epoch"])
                tmp.replace(file)
            with np.load(file) as z:
                assert str(z["arm"])==arm and int(z["seed"])==a.seed and json.loads(str(z["hashes"]))==hashes
                assert int(z["split_seed"] if "split_seed" in z else z["seed"]) == seed
                np.testing.assert_array_equal(z["test"],ids)
                np.testing.assert_array_equal(z["truth"],truth)
                p = z["probabilities"]
                assert np.isfinite(p).all() and p.shape==truth.shape
                np.testing.assert_allclose(p.sum(1),1,atol=1e-6,rtol=0)
                epoch = int(z["epoch"])
            pred = p.argmax(1)
            hit = truth[np.arange(len(pred)),pred]
            tp = np.bincount(pred[hit], minlength=5)
            prec,rec = float(hit.mean()),float(np.mean(tp/truth.sum(0)))
            prf = np.array([prec,rec,2*prec*rec/(prec+rec)])
            multiplicity = truth.sum(1)
            sample_prf = np.array([prec,(hit/multiplicity).mean(),(2*hit/(1+multiplicity)).mean()])
            scores[i,arm] = (prf,pred,hit,sample_prf)
            if arm=="none":
                baseline_epoch = epoch
            print(f"fold {i} {arm} epoch {epoch} F1 {prf[-1]:.5f}",flush=True)
        full,pfull,hfull,sample_full = scores[i,"none"]
        single,psingle,hsingle,sample_single = scores[i,"no_dv"]
        tp_change = np.bincount(psingle[hsingle],minlength=5)-np.bincount(pfull[hfull],minlength=5)
        paired.append({"fold":i,"epoch_full_single":[baseline_epoch,epoch],"full":full.tolist(),
                       "single":single.tolist(),"delta_single_minus_full":(single-full).tolist(),
                       "sample_full":sample_full.tolist(),"sample_single":sample_single.tolist(),
                       "sample_delta":(sample_single-sample_full).tolist(),
                       "top1_changed":int((pfull!=psingle).sum()),
                       "tp_change_by_type":tp_change.tolist(),
                       "recall_change_by_type":(tp_change/truth.sum(0)).tolist(),
                       "gained_hits":int((hsingle & ~hfull).sum()),"lost_hits":int((hfull & ~hsingle).sum()),
                       "archived_full":[old["folds"][i][k] for k in keys]})
    if only_fold is not None:
        return
    report = {"sha256":hashes,"types":data["type_names"].tolist(),"folds":paired,
              "means":{k:np.mean([f[k] for f in paired],axis=0).tolist()
                       for k in ("full","single","delta_single_minus_full","sample_full",
                                 "sample_single","sample_delta","archived_full")}}
    if fit_seed != seed:
        report.update(split_seed=seed, fit_seed=fit_seed)
        report["archived_full_note"] = "Historical comparator uses the split seed for both split and fit."
    (output/"summary.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5), help="Run one fold and save both predictions")
    parser.add_argument("--seed", type=int, choices=(1,2,1234), default=1234)
    parser.add_argument("--fit-seed", type=int, choices=(1,2,1234), help="Override the training seed only")
    options = parser.parse_args()
    with threadpool_limits(limits=1):
        run(options.fold, options.seed, options.fit_seed)
