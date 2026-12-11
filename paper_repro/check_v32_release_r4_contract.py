"""Compare release label loading, type supervision and score readings on R4 fold 0."""
import ast
import contextlib
import hashlib
import io
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from sklearn.metrics import roc_auc_score

from audit_release import REVISION, git
from check_r4_negative_population import replay
from check_r4_tdrc_v32_axes import DATA, HISTORY, OUT
from check_table4_test_draw_mask import sample_pairs
from check_tdrc_table4_v20 import Experiments
from prepare_v32 import PORT, RELEASE_TYPES, SOURCE_TYPES
from research_score import HERE, digest, mean, read_json, write_json
from trace_table3_metrics import released_functions


def definition(source, name):
    nodes = [n for n in ast.parse(source).body if getattr(n, "name", None) == name]
    assert len(nodes) == 1
    scope = dict(np=np, pd=pd, t=torch, torch=torch, nn=torch.nn, F=F, device="cpu")
    exec(compile(ast.Module(nodes, []), name, "exec"), scope)
    return scope[name]


def read_scalar(loader, rows, shape):
    csv = io.StringIO()
    np.savetxt(csv, rows+1, fmt="%d", delimiter=",")
    csv.seek(0)
    with contextlib.redirect_stdout(io.StringIO()):
        value = loader(csv).numpy()
    assert value.shape == (495,383)
    assert not value[shape[0]:].any() and not value[:,shape[1]:].any()
    return value[:shape[0],:shape[1]].astype(int)


def loss_probe(first, train, shape):
    trainer = "main_experiments_hetero1.py"
    native = git("show", f"{REVISION}:{trainer}")
    port = (PORT / trainer).read_bytes()
    manifest = read_json(HERE / "data/manifest.json")
    assert hashlib.sha256(port).hexdigest() == manifest["code_sha256"][trainer]
    loader = definition(git("show", f"{REVISION}:prepareData.py"), "read_association_csv")
    name = "SimplifiedMultiTypeAssociationLoss"
    with contextlib.redirect_stdout(io.StringIO()):
        four, five = (definition(src,name)(SimpleNamespace(alpha=.5)) for src in (native,port))
    v20 = np.loadtxt(io.BytesIO(git("show", f"{REVISION}:v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv")),
                     delimiter=",",dtype=int)
    v20_scalar = read_scalar(loader,v20-1,(495,383))
    scalar_counts = np.bincount(v20_scalar.ravel())[1:]
    np.testing.assert_array_equal(scalar_counts,[367,157,293,681])
    raw = 1/(1-.99999**scalar_counts)
    np.testing.assert_allclose(four.class_weights.numpy(),4*raw/raw.sum(),atol=1e-7,rtol=0)
    take = [SOURCE_TYPES.index(k) for k in RELEASE_TYPES]
    rows = train.copy()
    rows[:,2] = np.argsort(take)[rows[:,2]]
    sorted_rows = rows[np.argsort(rows[:,2],kind="stable")]
    scalar = read_scalar(loader,sorted_rows,shape)
    reverse = read_scalar(loader,sorted_rows[::-1],shape)
    stored_order = read_scalar(loader,rows,shape)
    m,d = first["pos"].numpy().T
    y = first["yp"][:,take]
    expected = np.zeros(shape,dtype=bool)
    expected[tuple(rows.T)] = True
    np.testing.assert_array_equal(expected[m,d],y.numpy())
    np.testing.assert_array_equal(np.argwhere(scalar>0),first["pos"])
    multi = y.sum(1).numpy() > 1
    np.testing.assert_array_equal(scalar[m,d] != reverse[m,d],multi)
    chosen = torch.from_numpy(scalar[m,d]-1).long()
    one = F.one_hot(chosen,5)
    assert (y*one).sum() == len(chosen)
    # Identical probabilities and pairs across loss paths. z is after temperature scaling.
    z = first["tpp"][:,take].double().log().requires_grad_()
    p = z.softmax(1)
    w = first["w"][take].double()
    ids = torch.stack([torch.arange(len(y)),torch.zeros(len(y),dtype=torch.long)],dim=1)
    target = chosen[:,None]+1
    def port_loss(prediction):
        return five._compute_type_loss(ids,prediction[:,None,:],target)
    five = five.double()
    losses = dict(r4=-(w*y*(p+1e-9).log()).sum(1).mean(),
                  scalar_same_weights=-(w*one*(p+1e-9).log()).sum(1).mean(),
                  scalar_port_weights=-(five.class_weights*one*(p+1e-9).log()).sum(1).mean(),
                  port_ce_on_logits=port_loss(z), port_as_written=port_loss(p))
    np.testing.assert_allclose(losses["r4"].item(),first["l_type"].item(),rtol=1e-6)
    grads = {k:torch.autograd.grad(v,z,retain_graph=True)[0] for k,v in losses.items()}
    g = grads["r4"]
    gradients = {k:dict(loss=v.item(),norm_ratio=grads[k].norm().item()/g.norm().item(),
                        cosine_with_r4=F.cosine_similarity(grads[k].flatten(),g.flatten(),dim=0).item(),
                        pair_cosine_negative=int((F.cosine_similarity(grads[k],g,dim=1)<0).sum()))
                 for k,v in losses.items()}
    # Exercise the untouched 4-channel criterion, capturing where it sends scalar label 5.
    ce = F.cross_entropy
    captured = []
    def trace(inputs, targets, **options):
        captured.append(targets.clone())
        return ce(inputs,targets,**options)
    with patch.object(F,"cross_entropy",trace):
        p4 = first["tpp"][:,take[:4]]
        four._compute_type_loss(ids,(p4/p4.sum(1,keepdim=True)).unsqueeze(1),target)
    torch.testing.assert_close(captured[0],torch.where(chosen==4,0,chosen))
    try:
        four._compute_type_loss(ids,first["tpp"][:,take].unsqueeze(1),target)
    except RuntimeError as exc:
        assert "weight" in str(exc) and "5" in str(exc)
        native_five_error = str(exc)
    else:
        raise AssertionError("Unmodified criterion accepted five type columns")
    return dict(type_order=list(RELEASE_TYPES), fit_triples=len(train),fit_pairs=len(y),
                multi_fit_pairs=int(multi.sum()), erased_by_type=(y-one).sum(0).int().tolist(),
                fit_triples_by_type=y.sum(0).int().tolist(), scalar_counts=one.sum(0).tolist(),
                archive_order_changes=int((stored_order != scalar).sum()),
                reversed_order_changes=int((reverse != scalar).sum()),
                native_five_labels_sent_to_first=int((chosen==4).sum()), native_five_column_error=native_five_error,
                r4_weights=w.tolist(), native_four_weights=four.class_weights.tolist(),
                v20_release_csv=dict(raw_counts=np.bincount(v20[:,2])[1:].tolist(),scalar_counts=scalar_counts.tolist()),
                port_counts=manifest["data"]["collapsed_counts"], port_weights=five.class_weights.tolist(),
                port_sha256=manifest["code_sha256"][trainer], gradient_in_temperature_scaled_logit_space=gradients)


def compare_scores(ex,tp,test, *, archived):
    path = OUT / "tdrc-triplet-v32-scores.npz"
    assert digest(path) == read_json(OUT / "tdrc-triplet-v32.json")["scores_sha256"]
    with np.load(path) as archive:
        pos = archive["b7_0_pos"]
        np.testing.assert_array_equal(pos,np.ravel_multi_index(test.T,tp.shape))
        draws = archive["b7_0_native_neg"]
    assert ex.min() > 0
    with np.load(OUT / "r4-fold0-seed1234.npz") as split:
        _, fit_neg = sample_pairs(split,ex.shape,SimpleNamespace(**read_json(HISTORY)["args"]))
    allowed = np.ones(ex.shape,dtype=bool)
    allowed[tuple(fit_neg.T)] = False
    measures = []
    evaluator = Experiments.__new__(Experiments)
    truth = np.repeat([0,1],len(pos))
    for draw in draws:
        ix = np.unravel_index(np.r_[draw,pos],tp.shape)
        e, t = ex[ix[:2]], tp[ix]
        row = {}
        for name,x in (("existence",e),("type",t),("joint",e*t)):
            values = evaluator.get_metrics(np.asmatrix(truth),np.asmatrix(x))
            row.update({name+"_"+k:float(v) for k,v in zip(("aupr","auc","f1"),values[:3],strict=True)})
            row[name+"_exact_auc"] = float(roc_auc_score(truth,x))
        keep = np.r_[allowed.ravel()[draw//tp.shape[2]],np.ones(len(pos),dtype=bool)]
        row["joint_protected_exact_auc"] = float(roc_auc_score(truth[keep],(e*t)[keep]))
        measures.append(row)
    metrics = mean(measures)
    prior = read_json(OUT / "matched-native-draws.json")["folds"][0]["means"]
    if archived:
        for k in ("auc","aupr","f1","exact_auc","protected_exact_auc"):
            np.testing.assert_allclose(metrics["joint_"+k],prior["r4_"+k],atol=1e-12,rtol=0)
    with np.load(DATA) as data:
        unknown = ~data["Y"][tuple(test[:,:2].T)].astype(bool)
    rows, alt = np.nonzero(unknown)
    m,d,k = test[rows].T
    joint = ex[:,:,None]*tp
    order = lambda a,b: (a>b).astype(int) - (a<b).astype(int)
    changes = int(np.count_nonzero(order(tp[m,d,k],tp[m,d,alt]) != order(joint[m,d,k],joint[m,d,alt])))
    wins = np.bincount(rows, weights=(1+order(joint[m,d,k],joint[m,d,alt]))/2, minlength=len(test))
    n_comp = unknown.sum(1)
    within = {}
    for kind in ("all","target","tissue"):
        mask = n_comp>0
        if kind != "all":
            mask &= test[:,2] == SOURCE_TYPES.index(kind)
        within[kind] = float(np.mean(wins[mask]/n_comp[mask]))
    return dict(native_draws=len(draws),mean=metrics,within_pair_comparisons=len(rows),
                type_vs_joint_rank_changes=changes, existence_ties=len(rows),within_pair=within)


def release_binary_probe(ex,tp,test):
    runtime,_ = released_functions()
    with np.load(OUT / "tdrc-triplet-v32-scores.npz") as z:
        neg = np.array(np.unravel_index(z["b7_0_native_neg"][0],tp.shape)).T
    take = [SOURCE_TYPES.index(k) for k in RELEASE_TYPES]
    m,d = np.vstack([test,neg])[:,:2].T
    y = torch.from_numpy(np.argsort(take)[test[:,2]]+1).float()
    e, t = ex[m,d,None],tp[m,d][:,take]
    original = runtime["Metric_fun"].get_metrics
    def evaluate(existence,types):
        outputs = torch.from_numpy(np.column_stack((existence,types)))
        seen = []
        def capture(self,truth,scores):
            seen.append(scores.detach().numpy().copy())
            return original(self,truth,scores)
        with patch.object(runtime["Metric_fun"],"get_metrics",capture), contextlib.redirect_stdout(io.StringIO()):
            result = runtime["evaluate_optimized_with_comprehensive_metrics"](
                y,torch.zeros_like(y),outputs[:len(y)],outputs[len(y):])[0].ravel()
        assert len(seen) == 5
        for scores in seen:
            np.testing.assert_array_equal(scores[:len(y)],existence[:len(y),0])
            np.testing.assert_array_equal(np.sort(scores[len(y):]),np.sort(existence[len(y):,0]))
        return result
    base = evaluate(e,t)
    np.testing.assert_array_equal(base,evaluate(e,t[:,::-1]))
    inverted = evaluate(1-e,t)
    assert inverted[0] < base[0]
    return dict(draw=0,comparisons_per_seed=len(y),binary_auc=float(base[0]),
                reversed_type_columns_binary_auc=float(base[0]),inverted_existence_binary_auc=float(inverted[0]),
                label_convention="positive triplet type ID, zero for sampled unrecorded triplet; diagnostic inputs")


def run():
    stem = OUT / "r4-fold0-seed1234"
    first = {}
    backward = torch.Tensor.backward
    def capture(tensor,*args,**kwargs):
        if not first:
            caller = sys._getframe(1)
            assert caller.f_code.co_name == "run_fold" and caller.f_locals["ep"] == 1
            for key in ("pos","yp","w","tpp","l_type"):
                first[key] = caller.f_locals[key].detach().clone()
        return backward(tensor,*args,**kwargs)
    path = OUT / "r4-fold0-population.npy"
    with patch.object(torch.Tensor,"backward",capture):
        ex,tp = replay(0,stem,path,DATA,HISTORY,verify_saved=True)
    with np.load(stem.with_suffix(".npz")) as z:
        train,test = z["train"],z["test"]
    return dict(fold=0,release=REVISION,dataset_sha256=digest(DATA),split_sha256=digest(stem.with_suffix(".npz")),
                r4_tensor_sha256=digest(path),r4_epoch=read_json(stem.with_suffix(".json"))["selected_epoch"],
                supervision=loss_probe(first,train,tp.shape),scoring=compare_scores(ex,tp,test,archived=True),
                release_binary=release_binary_probe(ex,tp,test))


if __name__ == "__main__":
    write_json(OUT / "release-r4-fold0-contract.json",run())
