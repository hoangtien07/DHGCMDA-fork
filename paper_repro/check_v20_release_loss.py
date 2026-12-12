"""Compare R4 and the pinned release association loss on v2.0 triplet fold zero."""
import argparse
import hashlib
import inspect
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from sklearn.metrics import f1_score, roc_auc_score

from audit_release import REVISION, git
from check_r4_negative_population import check_scores
from check_table4_test_draw_mask import sample_pairs
from check_v32_matched_within_pair import win_rate
from check_v32_release_r4_contract import definition, read_scalar
from check_v32_scalar_target_pilot import fit, r4
from figure4b_v20_population import DATA, HISTORY, OUT
from research_score import binary, digest, mean, read_json, write_json


ARMS = ("multi", "scalar", "scalar_fixed_weights", "release_type", "release_association")
DIRECTORY = OUT / "release-loss-fold0"


def supervision(labels, train):
    raw = git("show",f"{REVISION}:v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv")
    rows = np.loadtxt(BytesIO(raw),delimiter=",",dtype=int) - 1
    assert len(rows) == len(np.unique(rows,axis=0)) == labels.sum() and labels[tuple(rows.T)].all()
    loader = definition(git("show",f"{REVISION}:prepareData.py"),"read_association_csv")
    full = read_scalar(loader,rows,labels.shape[:2])
    mask = np.zeros_like(labels,dtype=bool)
    mask[tuple(train.T)] = True
    target = read_scalar(loader,rows[mask[tuple(rows.T)]],labels.shape[:2])
    pair = np.where(mask.any(2))
    selected = target[pair]-1
    assert mask[pair[0],pair[1],selected].all() and np.count_nonzero(target) == len(selected)
    with redirect_stdout(StringIO()):
        criterion = definition(git("show",f"{REVISION}:main_experiments_hetero1.py"),
                               "SimplifiedMultiTypeAssociationLoss")(SimpleNamespace(alpha=0.5))
    count = np.bincount(full.ravel())[1:]
    np.testing.assert_array_equal(count,[367,157,293,681])
    w = 1/(1-.99999**count)
    np.testing.assert_allclose(criterion.class_weights.numpy(),4*w/w.sum(),atol=1e-7,rtol=0)
    info = dict(release_csv_sha256=hashlib.sha256(raw).hexdigest(),release_counts=count.tolist(),
                release_weights=criterion.class_weights.tolist(),fit_triples=len(train),fit_pairs=len(selected),
                multi_fit_pairs=int((mask.sum(2)>1).sum()),fit_counts=mask.sum((0,1)).tolist(),
                scalar_fit_counts=np.bincount(selected,minlength=4).tolist(),
                scalar_changed_if_collapse_before_split=int((full[pair]!=target[pair]).sum()))
    return torch.tensor(target,dtype=torch.float32),criterion,info


def training_function(arm, criterion, targets):
    if arm == "multi":
        return r4.run_fold
    code = inspect.getsource(r4.run_fold)
    original = "l_type = -(w * yp * torch.log(tpp + 1e-9)).sum(1).mean()"
    if arm in ("scalar","scalar_fixed_weights"):
        weights = "w" if arm == "scalar" else "criterion.class_weights"
        term = f"l_type = -({weights}[chosen] * torch.log(tpp[torch.arange(len(pos)),chosen]+1e-9)).mean()"
        term = "chosen = targets[pos[:,0],pos[:,1]].long()-1\n        " + term
    elif arm == "release_type":
        term = "l_type = criterion._compute_type_loss(pos,tp,targets)"
    else:
        # Keep all regularizers. Replace exactly the two association terms with the release forward call.
        term = "l_type = criterion(pos,neg,torch.cat((ex[:,:,None],tp),dim=2),targets)"
        original_loss = " + a.exist_w * l_ex"
        assert code.count(original_loss) == 1
        code = code.replace(original_loss,"")
    assert code.count(original) == 1
    scope = dict(vars(r4),criterion=criterion,targets=targets)
    exec(compile(code.replace(original,term),"r4-v20-release-loss","exec"),scope)
    return scope["run_fold"]


def inputs(fold_index=0):
    split = OUT/f"r4-fold{fold_index}-seed1234.npz"
    meta = read_json(split.with_suffix(".json"))
    assert digest(DATA) == meta["input_sha256"] and digest(HISTORY) == meta["historical_sha256"]
    assert digest(split) == meta["scores_sha256"] and digest(Path(r4.__file__)) == meta["code_sha256"]
    with np.load(DATA) as z:
        assert z["type_names"].tolist() == ["circulation","epigenetics","target","genetics"]
        data = {k:z[k] for k in ("Y","sim_m1","sim_m2","sim_d1","sim_d2")}
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    args.epochs = meta["selected_epoch"]
    args.patience = args.epochs  # all arms must reach the same preselected epoch
    torch.set_num_threads(args.threads)
    fold = r4.make_splits(data["Y"],args,np.random.default_rng(args.seed))[fold_index]
    with np.load(split) as z:
        for key,ids in fold.items():
            np.testing.assert_array_equal(ids,z[key])
    return data, args, fold, meta


def draw_metrics(pos,negs,threshold):
    truth = np.repeat([True,False],len(pos))
    metrics = []
    for neg in negs:
        x = np.r_[pos,neg]
        b = binary(truth,x)
        metrics.append(dict(auc=b["auc"],aupr=b["aupr"],f1_validation=float(f1_score(truth,x>=threshold))))
    return mean(metrics)


def native_draws(fold_index, test, shape):
    native_file = OUT/"tdrc-triplet-v20-scores.npz"
    assert digest(native_file) == read_json(OUT/"tdrc-triplet-v20.json")["scores_sha256"]
    with np.load(native_file) as z:
        np.testing.assert_array_equal(z[f"b7_{fold_index}_pos"],np.ravel_multi_index(test.T,shape))
        return np.stack(np.unravel_index(z[f"b7_{fold_index}_native_neg"],shape),axis=-1)


def score(fold,labels,args,lookup,exist,types,fold_index=0,*,native=None,fit_only_negatives=False):
    joint = exist[:,None]*types
    def gather(ids):
        i,j,k = ids.T
        rows = lookup[i,j]
        assert (rows >= 0).all()
        return joint[rows,k]
    v = np.vstack((fold["val"],fold["val_neg"]))
    val = binary(np.repeat([True,False],len(fold["val"])),gather(v),drop_intermediate=False)
    test = fold["test"]
    p = gather(test)
    r4_draws = draw_metrics(p,[gather(n) for n in fold["test_negs"]],val["threshold"])
    if native is None:
        native = native_draws(fold_index,test,labels.shape)
    _, fit_neg = sample_pairs(fold,labels.shape[:2],args,fit_only=fit_only_negatives)
    safe = np.ones(labels.shape[:2],bool)
    safe[tuple(fit_neg.T)] = False
    assert labels[tuple(test.T)].all()
    for draws in (native,fold["test_negs"]):
        assert draws.shape == (10,len(test),3) and not labels[tuple(draws.reshape(-1,3).T)].any()
    if not fit_only_negatives:
        assert safe[tuple(fold["test_negs"].reshape(-1,3)[:,:2].T)].all()
    protected_auc = []
    for ids in native:
        neg = gather(ids[safe[tuple(ids[:,:2].T)]])
        protected_auc.append(roc_auc_score(np.r_[np.ones(len(p)),np.zeros(len(neg))],np.r_[p,neg]))
    m,d,k = test.T
    unknown = ~labels[m,d].astype(bool)
    rates = win_rate(types[lookup[m,d]],k,unknown)
    return dict(validation=val,r4_draws=r4_draws,native_draws=draw_metrics(p,[gather(n) for n in native],val["threshold"]),
                native_protected_auc=float(np.mean(protected_auc)),within_pair=float(rates[unknown.any(1)].mean()),
                within_comparisons=int(unknown.sum()),test_pair_argmax=np.bincount(
                    types[np.unique(lookup[m,d])].argmax(1),minlength=types.shape[1]).tolist())


def fit_selected(run,data,fold,args,reference):
    forward = r4.DHGCMDA.forward
    epoch, trajectory = 0, {}
    last = first_hash = None
    val = np.vstack((fold["val"],fold["val_neg"]))
    truth = np.repeat([True,False],len(fold["val"]))
    def capture(model,*xs):
        nonlocal epoch,last,first_hash
        out = forward(model,*xs)
        if model.training:
            epoch += 1
            if epoch == 1:
                first_hash = hashlib.sha256(b"".join(t.detach().numpy().tobytes() for t in out[:2])).hexdigest()
        else:
            ex,tp = [t.detach().numpy() for t in out[:2]]
            if epoch not in trajectory:
                i,j,k = val.T
                trajectory[epoch] = binary(truth,ex[i,j]*tp[i,j,k])["aupr"]
                if epoch == reference["epoch"]:
                    np.testing.assert_allclose(trajectory[epoch],reference["metrics"]["validation"]["aupr"],atol=1e-12,rtol=0)
            last = ex,tp
        return out
    r4.seed_all(args.seed)
    with patch.object(r4.DHGCMDA,"forward",capture), redirect_stdout(StringIO()):
        result = run(data,fold,args,torch.device("cpu"),print)
    best = max(trajectory,key=trajectory.get)
    assert result["best_epoch"] == best
    np.testing.assert_allclose(trajectory[best],result["best_val"],atol=1e-12,rtol=0)
    assert first_hash == reference["first_prediction_sha256"]
    return *last, dict(first_prediction_sha256=first_hash,epochs_trained=epoch,validation_aupr_by_epoch=trajectory,
                       best_epoch=best)


def main(arm,validation_selected=False):
    data,args,fold,meta = inputs()
    targets,criterion,info = supervision(data["Y"],fold["train"])
    run = training_function(arm,criterion,targets)
    if validation_selected:
        history = read_json(HISTORY)["args"]
        args.epochs,args.patience = history["epochs"],history["patience"]
        reference = read_json(DIRECTORY/(arm+".json"))
        ex,tp,obs = fit_selected(run,data,fold,args,reference)
    else:
        ex,tp,obs = fit(data,fold,args,None,run=run)
    epoch = obs.get("best_epoch",args.epochs)
    if arm == "multi" and (not validation_selected or epoch == meta["selected_epoch"]):
        with np.load(OUT/"r4-fold0-seed1234.npz") as z:
            check_scores(ex[:,:,None]*tp,z)
        np.testing.assert_array_equal(ex[:,:,None]*tp,np.load(OUT/"r4-fold0-population.npy"))
    else:
        assert obs["first_prediction_sha256"] == read_json(DIRECTORY/"multi.json")["first_prediction_sha256"]
    with np.load(OUT/"tdrc-triplet-v20-scores.npz") as z:
        native = np.array(np.unravel_index(z["b7_0_native_neg"].ravel(),tp.shape)).T
    ids = np.vstack([fold["val"],fold["val_neg"],fold["test"],fold["test_negs"].reshape(-1,3),native])
    pairs = np.unique(ids[:,:2],axis=0)
    idx = tuple(pairs.T)
    lookup = np.full(ex.shape,-1)
    lookup[idx] = np.arange(len(pairs))
    DIRECTORY.mkdir(exist_ok=True)
    path = DIRECTORY/(arm+("-selected" if validation_selected else "")+".npz")
    np.savez_compressed(path,pairs=pairs,existence=ex[idx],types=tp[idx])
    with np.load(path) as z:
        metrics = score(fold,data["Y"],args,lookup,z["existence"],z["types"])
    if validation_selected:
        np.testing.assert_allclose(metrics["validation"]["aupr"],obs["validation_aupr_by_epoch"][epoch],atol=1e-12,rtol=0)
    if arm == "multi" and epoch == meta["selected_epoch"]:
        for key, old in (("auc","auc"),("aupr","aupr"),("f1_validation","f1_val_threshold")):
            np.testing.assert_allclose(metrics["r4_draws"][key],np.mean([r[old] for r in meta["test_draws"][1:]]),
                                       atol=1e-12,rtol=0)
    write_json(path.with_suffix(".json"),dict(arm=arm,fold=0,epoch=epoch,split_sha256=meta["scores_sha256"],
                                             release=REVISION,**info,**obs,scores_sha256=digest(path),metrics=metrics))


def summarize():
    data,args,fold,meta = inputs()
    labels = data["Y"]
    m,d,k = fold["test"].T
    unknown = ~labels[m,d].astype(bool)
    train_mask = np.zeros(labels.shape[:2],bool)
    train_mask[tuple(fold["train"][:,:2].T)] = True
    triple_rows = np.loadtxt(BytesIO(git("show",f"{REVISION}:v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv")),
                             delimiter=",",dtype=int)-1
    last = read_scalar(definition(git("show",f"{REVISION}:prepareData.py"),"read_association_csv"),
                       triple_rows,labels.shape[:2])
    # End-of-file status uses held-out labels only for retrospective score analysis.
    groups = dict(all=np.ones(len(k),bool), new_pair=~train_mask[m,d], seen_pair=train_mask[m,d],
                  retained_in_full_csv=last[m,d]==k+1, overwritten_in_full_csv=last[m,d]!=k+1)
    summary = {}
    selected = ("multi-selected","release_association-selected")
    for arm in (*ARMS,*selected):
        record = read_json(DIRECTORY/(arm+".json"))
        path = DIRECTORY/(arm+".npz")
        assert digest(path) == record["scores_sha256"] and record["split_sha256"] == meta["scores_sha256"]
        with np.load(path) as z:
            lookup = np.full(labels.shape[:2],-1)
            lookup[tuple(z["pairs"].T)] = np.arange(len(z["pairs"]))
            metrics = score(fold,labels,args,lookup,z["existence"],z["types"])
            assert metrics == record["metrics"]
            assert np.all(lookup[m,d] >= 0)
            t = z["types"][lookup[m,d]]
            pos = t[np.arange(len(t)),k]
            breakdown = {}
            for key,mask in groups.items():
                mask = mask & unknown.any(1)
                wins = ((pos[mask,None]>t[mask]) + 0.5*(pos[mask,None]==t[mask]))*unknown[mask]
                breakdown[key] = dict(positives=int(mask.sum()), comparisons=int(unknown[mask].sum()),
                                      win_rate=float((wins.sum(1)/unknown[mask].sum(1)).mean()))
            np.testing.assert_allclose(breakdown["all"]["win_rate"],metrics["within_pair"],rtol=0,atol=1e-14)
            summary[arm] = dict(epoch=record["epoch"],metrics=metrics,within_pair_groups=breakdown)
    # Cross the two saved heads only to describe changes in the pooled test ranking.
    crossed = {}
    for ex_arm in ("multi","release_association"):
        for type_arm in ("multi","release_association"):
            with np.load(DIRECTORY/(ex_arm+".npz")) as a, np.load(DIRECTORY/(type_arm+".npz")) as b:
                np.testing.assert_array_equal(a["pairs"],b["pairs"])
                assert np.array_equal(lookup[tuple(a["pairs"].T)],np.arange(len(a["pairs"])))
                metrics = score(fold,labels,args,lookup,a["existence"],b["types"])
                crossed[f"{ex_arm}_existence__{type_arm}_types"] = {
                    key:metrics[key]["auc"] for key in ("r4_draws","native_draws")}
                if ex_arm == type_arm:
                    assert metrics == summary[ex_arm]["metrics"]
    write_json(DIRECTORY/"summary.json",dict(fold=0,epoch=args.epochs,arms=summary,
               crossed_head_auc=crossed,
               note="Within-pair: each test positive equally weighted against its unrecorded types; ties count half."))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm",choices=(*ARMS,"summarize"))
    parser.add_argument("--validation-selected",action="store_true")
    options = parser.parse_args()
    arm = options.arm
    if arm == "summarize":
        summarize()
    else:
        main(arm,options.validation_selected)
