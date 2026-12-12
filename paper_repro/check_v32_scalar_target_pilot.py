"""Keep fold 0 and the R4 training path fixed, changing only the type-loss target."""
import hashlib
import inspect
import sys
import argparse
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.metrics import roc_auc_score

from check_r4_tdrc_v32_axes import DATA, HISTORY, OUT, ROOT
from check_case_universes import SNAPSHOT, source
from check_v32_release_r4_contract import compare_scores
from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES
from research_score import digest, read_json, write_json

sys.path.insert(0,str(ROOT/"code"))
import faithful_r4 as r4


def scalar_training(run, priority, ordered_target, recount, observed):
    def scalar(y):
        idx = torch.tensor(priority)
        kept = idx[y[:,idx].long().argmax(1)] if ordered_target is None else ordered_target
        one = F.one_hot(kept,len(priority))
        assert torch.all((y*one).sum(1) == 1)
        counts = one.sum(0).tolist()
        assert observed.setdefault("retained_by_type",counts) == counts
        return one
    if priority is not None:
        code = inspect.getsource(run)
        term = "w * yp * torch.log(tpp + 1e-9)"
        assert code.count(term) == 1
        scope = dict(vars(r4), select_one=scalar)
        code = code.replace(term,term.replace("yp","select_one(yp)"))
        if recount:
            original = "n_k = Ytr.sum((0, 1))"
            assert code.count(original) == 1
            code = code.replace(original,"n_k = select_one(Yt[pos[:,0],pos[:,1]]).sum(0).numpy().astype(Ytr.dtype)")
        exec(compile(code, "r4-one-target", "exec"),scope)
        run = scope["run_fold"]
    return run


def fit(data,fold,args,priority,ordered_target=None,recount=False,run=None):
    observed = {}
    saved = {}
    calls = 0
    run = scalar_training(r4.run_fold if run is None else run, priority, ordered_target, recount, observed)
    forward = r4.DHGCMDA.forward
    def capture(model,*xs):
        nonlocal calls
        out = forward(model,*xs)
        if model.training:
            calls += 1
            if calls == 1:
                observed["first_prediction_sha256"] = hashlib.sha256(
                    b"".join(t.detach().numpy().tobytes() for t in out[:2])).hexdigest()
        elif calls == args.epochs and not saved:
            saved["ex"],saved["tp"] = [t.detach().numpy().copy() for t in out[:2]]
        return out
    r4.seed_all(args.seed)
    with patch.object(r4.DHGCMDA,"forward",capture), redirect_stdout(StringIO()):
        run(data,fold,args,torch.device("cpu"),print)
    assert calls == args.epochs
    return saved["ex"],saved["tp"],observed


def main():
    contract = read_json(OUT/"release-r4-fold0-contract.json")
    archive = OUT/"r4-fold0-seed1234.npz"
    meta = read_json(archive.with_suffix(".json"))
    assert digest(Path(r4.__file__)) == meta["code_sha256"] and digest(HISTORY) == meta["historical_sha256"]
    assert digest(archive) == contract["split_sha256"] and digest(DATA) == contract["dataset_sha256"]
    with np.load(DATA) as handle:
        data = {k:handle[k] for k in ("Y","sim_m1","sim_m2","sim_d1","sim_d2")}
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    args.epochs = contract["r4_epoch"]
    assert args.epochs == 30 and args.epochs % args.eval_every == 0
    torch.set_num_threads(args.threads)
    fold = r4.make_splits(data["Y"],args,np.random.default_rng(args.seed))[0]
    with np.load(archive) as z:
        for name, ids in fold.items():
            np.testing.assert_array_equal(ids,z[name])
    native_path = OUT/"tdrc-triplet-v32-scores.npz"
    with np.load(native_path) as z:
        negative = np.array(np.unravel_index(z["b7_0_native_neg"].ravel(),data["Y"].shape)).T
    val = np.vstack([fold["val"],fold["val_neg"]])
    pairs = np.unique(np.vstack((val,fold["test"],negative))[:,:2],axis=0)
    idx = tuple(pairs.T)
    take = [SOURCE_TYPES.index(k) for k in RELEASE_TYPES]
    csv = source("v3.2_spld_paper/triplets.csv")
    ordered = np.loadtxt(BytesIO(csv),delimiter=",",skiprows=1,dtype=int)
    y = data["Y"]
    assert len(ordered) == len(np.unique(ordered,axis=0)) == y.sum() and y[tuple(ordered.T)].all()
    fit_labels = np.zeros_like(y,dtype=bool)
    fit_labels[tuple(fold["train"].T)] = True
    kept = np.full(y.shape[:2],-1,dtype=np.int64)
    for m,d,k in ordered[fit_labels[tuple(ordered.T)]]:
        kept[m,d] = k
    fit_m,fit_d = np.where(fit_labels.any(2))
    priority_choice = np.asarray(take[::-1])[fit_labels[fit_m,fit_d][:,take[::-1]].argmax(1)]
    ordered_target = torch.from_numpy(kept[fit_m,fit_d])
    rows, stored = {}, dict(pairs=pairs)
    for name,priority in (("multi",None),("last_release_type",take[::-1]),("first_release_type",take),
                          ("local_csv",take),("last_recount",take[::-1]),("local_recount",take)):
        recount = name in ("last_recount","local_recount")
        target = ordered_target if name in ("local_csv","local_recount") else None
        ex,tp,obs = fit(data,fold,args,priority,target,recount)
        joint = ex[:,:,None]*tp
        if name == "multi":
            np.testing.assert_array_equal(joint,np.load(OUT/"r4-fold0-population.npy"))
        else:
            assert obs["first_prediction_sha256"] == rows["multi"]["first_prediction_sha256"]
            if name == "last_release_type":
                assert np.array(obs["retained_by_type"])[take].tolist() == contract["supervision"]["scalar_counts"]
        v = joint[tuple(val.T)]
        truth = np.repeat([1,0],len(fold["val"]))
        counts = np.asarray(obs["retained_by_type"],dtype=y.dtype) if recount else fit_labels.sum((0,1)).astype(y.dtype)
        w = (1-args.beta)/(1-args.beta**np.maximum(counts,1))
        rows[name] = dict(**obs,fit_weights=(w*len(w)/w.sum()).tolist(), validation_aupr=r4.binary(truth,v)["aupr"],
                          validation_auc=float(roc_auc_score(truth,v)),
                          scoring=compare_scores(ex,tp,fold["test"],archived=name=="multi"))
        stored[name+"_existence"],stored[name+"_type"] = ex[idx],tp[idx]
    score_path = OUT/"scalar-target-fold0-scores.npz"
    np.savez_compressed(score_path,**stored)
    return dict(fold=0,epochs=args.epochs,source_type_order=list(SOURCE_TYPES), release_type_order=list(RELEASE_TYPES),
                native_draws_sha256=digest(native_path), scores_sha256=digest(score_path), rows=rows,
                local_csv=dict(revision=SNAPSHOT,sha256=hashlib.sha256(csv).hexdigest(),
                               fit_pairs_changed_from_last_release=int((priority_choice!=ordered_target.numpy()).sum())),
                design="change type targets only, except recount arms which also recompute weights on retained fit "
                       "labels; shared initial predictions and fixed validation checkpoint epoch of original R4")


def audit_saved(pilot):
    contract = read_json(OUT/"release-r4-fold0-contract.json")["supervision"]
    order = [RELEASE_TYPES.index(k) for k in SOURCE_TYPES]
    score_path = OUT/"scalar-target-fold0-scores.npz"
    assert digest(score_path) == pilot["scores_sha256"]
    with np.load(DATA) as data, np.load(OUT/"r4-fold0-seed1234.npz") as z:
        labels, test = data["Y"].astype(bool), z["test"]
    with np.load(OUT/"tdrc-triplet-v32-scores.npz") as baseline:
        draws = baseline["b7_0_native_neg"]
    m,d,k = test.T
    unknown = ~labels[m,d]
    eligible = unknown.any(1)
    y = np.repeat([1,0],len(test))
    with np.load(score_path) as saved:
        lookup = np.full(labels.shape[:2],-1)
        lookup[tuple(saved["pairs"].T)] = np.arange(len(saved["pairs"]))
        pos = lookup[m,d]
        a,b,neg_k = np.unravel_index(draws,labels.shape)
        neg = lookup[a,b]
        assert min(pos.min(),neg.min()) >= 0
        unique = np.unique(pos)
        results = {}
        for name,row in pilot["rows"].items():
            ex,t = saved[name+"_existence"],saved[name+"_type"]
            counts = row.get("retained_by_type",np.asarray(contract["fit_triples_by_type"])[order])
            mass = np.asarray(row["fit_weights"])*counts
            constant = mass/mass.sum()
            summary = {}
            for key,head in (("learned",t),("constant",np.broadcast_to(constant,t.shape))):
                p = head[pos,k]
                credit = (head[pos] < p[:,None]) + 0.5*(head[pos] == p[:,None])
                within = np.mean((credit*unknown).sum(1)[eligible]/unknown.sum(1)[eligible])
                neg_scores = ex[neg]*head[neg,neg_k]
                auc = np.mean([roc_auc_score(y,np.r_[ex[pos]*p,n]) for n in neg_scores])
                summary[key] = dict(within_pair=float(within), joint_exact_auc=float(auc),
                                    test_pair_argmax=np.bincount(head[unique].argmax(1),minlength=5).tolist())
            np.testing.assert_allclose(summary["learned"]["joint_exact_auc"],row["scoring"]["mean"]["joint_exact_auc"],
                                       atol=1e-12,rtol=0)
            np.testing.assert_allclose(summary["learned"]["within_pair"],row["scoring"]["within_pair"]["all"],
                                       atol=1e-12,rtol=0)
            results[name] = dict(test_pairs=len(unique), constant_type_probabilities=constant.tolist(), **summary)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score-saved",action="store_true")
    path = OUT/"scalar-target-fold0.json"
    pilot = read_json(path) if parser.parse_args().score_saved else main()
    pilot["constant_type_control"] = audit_saved(pilot)
    write_json(path,pilot)
