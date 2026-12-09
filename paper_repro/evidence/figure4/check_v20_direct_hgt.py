"""Fold 0 round-2 control: train the HGT bypass as two affine maps or their composition."""
import argparse
import hashlib
import json
import os
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_limits

from trace_v20_avf import HISTORY, trainer

DEST = HISTORY.parent/"paper_repro/evidence/figure4/v20-direct-hgt"


def run(arm, fixed50=False):
    archive_arm = "none" if arm=="full" else "no_hgt"
    config = json.loads((HISTORY/"results"/f"v2.0_type_{archive_arm}_s1234.json").read_bytes())
    a = SimpleNamespace(**({"recon_reduction":"sum","diag_leak":0} | config["args"]))
    assert (a.seed,a.K,a.folds,a.protocol,a.ablation,a.early_stop)==(1234,13,5,"type",archive_arm,1)
    with np.load(HISTORY/"data/v2.0.npz",allow_pickle=True) as data:
        dataset = dict(data)
    fold = trainer.make_splits(dataset["Y"],a,np.random.default_rng(a.seed))[0]
    if fixed50:
        # Retain the original split. Evaluate the last step without restoring an earlier state.
        a.epochs, a.early_stop = 50, 0
    ids = np.argwhere(dataset["Y"].any(2))
    test = fold["test"]
    DEST.mkdir(exist_ok=True)
    torch.set_num_threads(a.threads)
    trainer.seed_all(a.seed)
    model_type, scorer = trainer.DHGCMDA, trainer.top1
    probes, rng_at_probe, validation, final = [], [], [], {}

    def model_factory(*args):
        model = model_type(*args)
        if arm == "direct":
            # Fold W2(W1 z+b1)+b2 into the first affine layer of each predictor branch.
            with torch.no_grad():
                for node, head in (("miRNA",model.pred.pm), ("disease",model.pred.pd)):
                    first, second = model.inp[node], head[0]
                    assert first.in_features == first.out_features == second.in_features
                    bias = second.weight @ first.bias + second.bias
                    weight = second.weight @ first.weight
                    second.bias.copy_(bias)
                    second.weight.copy_(weight)
                    model.inp[node] = torch.nn.Identity()
        def probe(m, inputs):
            if m.training and len(probes)<2:
                state = torch.get_rng_state()
                m.eval()
                with torch.no_grad():
                    ex, p, *_ = m.forward(*inputs)
                m.train()
                assert torch.equal(state,torch.get_rng_state())
                probes.append(np.column_stack((ex[tuple(ids.T)].numpy(),p[tuple(ids.T)].numpy())))
                rng_at_probe.append(hashlib.sha256(state.numpy().tobytes()).hexdigest())
        model.register_forward_pre_hook(probe)
        return model

    def record(y,p):
        value = scorer(y,p)
        if len(y) == len(test):
            np.testing.assert_array_equal(y,dataset["Y"][tuple(test.T)])
            final["probabilities"] = p
        else:
            np.testing.assert_array_equal(y,dataset["Y"][tuple(fold["val"].T)])
            validation.append(value["top1_f1"])
        return value
    with patch.object(trainer,"DHGCMDA",model_factory), patch.object(trainer,"top1",record):
        result = trainer.run_fold(dataset,fold,a,torch.device("cpu"),lambda m:print(m,flush=True))
    assert len(probes)==2
    if fixed50:
        assert not validation and result["best_epoch"] == 0
        result["fixed_epoch"] = a.epochs
    else:
        assert result["best_epoch"]==(np.argmax(validation)+1)*a.eval_every
    suffix = "-fixed50" if fixed50 else ""
    archive = DEST/f"fold0-{arm}{suffix}.npz"
    tmp = archive.with_suffix(f".{os.getpid()}.tmp.npz")
    np.savez_compressed(tmp,ids=ids,train=fold["train"],val=fold["val"],test=test,probes=np.stack(probes),
                        rng_at_probe=rng_at_probe,validation_f1=validation,**final)
    tmp.replace(archive)
    result.pop("train_time_s")
    archive.with_suffix(".json").write_bytes((json.dumps(result,indent=2)+"\n").encode())


def summarize():
    with np.load(HISTORY/"data/v2.0.npz") as z:
        y = z["Y"]>0
    outputs, traces, states, curves = {}, {}, {}, {}
    metrics = ["top1_precision","top1_recall","top1_f1"]
    for arm in ("full","archived_path","direct"):
        result = json.loads((DEST/f"fold0-{arm}.json").read_bytes())
        with np.load(DEST/f"fold0-{arm}.npz") as z:
            if arm=="full":
                ids = {k:z[k] for k in ("train","test","val","ids")}
            for k, ref in ids.items():
                np.testing.assert_array_equal(z[k],ref)
            truth = y[tuple(ids["test"].T)]
            p = z["probabilities"]
            np.testing.assert_allclose(p.sum(1),1,rtol=0,atol=1e-6)
            measured = trainer.top1(truth,p)
            for k in metrics:
                assert measured[k] == result[k]
            outputs[arm] = {"prf":[result[k] for k in metrics], "epoch":result["best_epoch"],
                            "selected_validation_f1":result["best_val"],
                            "test_calls":p.argmax(1).tolist()}
            traces[arm],states[arm] = z["probes"],z["rng_at_probe"]
            curves[arm] = z["validation_f1"]
            assert result["best_epoch"] == 10*(curves[arm].argmax()+1)
        if arm != "direct":
            mode = "none" if arm == "full" else "no_hgt"
            original = json.loads((HISTORY/"results"/f"v2.0_type_{mode}_s1234.json").read_bytes())["folds"][0]
            outputs[arm]["historical_prf"] = [original[k] for k in metrics]
            outputs[arm]["historical_epoch"] = original["best_epoch"]
    np.testing.assert_array_equal(states["direct"],states["archived_path"])
    a,b = traces["archived_path"],traces["direct"]
    diffs = np.abs(a-b)
    max_delta = diffs[:,:,1:].max(axis=(1,2))
    changed = (a[:,:,1:].argmax(2) != b[:,:,1:].argmax(2)).sum(1)
    assert max_delta[0] < 1e-5 and max_delta[1] > max_delta[0]
    final_calls = {k:np.array(v.pop("test_calls")) for k,v in outputs.items()}
    fixed = {}
    for arm in ("direct","archived_path"):
        with np.load(DEST/f"fold0-{arm}-fixed50.npz") as z:
            for k,ref in ids.items():
                np.testing.assert_array_equal(z[k],ref)
            np.testing.assert_array_equal(z["probes"],traces[arm])
            p = z["probabilities"]
            if outputs[arm]["epoch"]==50:
                with np.load(DEST/f"fold0-{arm}.npz") as selected:
                    np.testing.assert_array_equal(p,selected["probabilities"])
            fixed[arm] = {k:trainer.top1(truth,p)[k] for k in metrics}
    report = {"split_sizes":{k:len(v) for k,v in ids.items()}, "arms":outputs,
              "input_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                              (HISTORY/"data/v2.0.npz",HISTORY/"code/faithful_round2.py")},
              "validation_at_direct_selection":{arm:float(curves[arm][outputs["direct"]["epoch"]//10-1])
                                                for arm in ("archived_path","direct")
                                                if len(curves[arm])*10 >= outputs["direct"]["epoch"]},
              "pre_and_post_first_step":{"max_probability_diff":max_delta.tolist(),
                  "max_existence_diff":diffs[:,:,0].max(axis=1).tolist(),"changed_top1":changed.tolist()},
              "changed_final_test_top1":int((final_calls["archived_path"]!=final_calls["direct"]).sum())}
    report["retrospective_common_epoch_50"] = fixed
    (DEST/"summary.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm",choices=("full","archived_path","direct","summary"))
    parser.add_argument("--fixed50", action="store_true", help="Score a bypass at step 50 on the same split.")
    with threadpool_limits(limits=1):
        args = parser.parse_args()
        arm = args.arm
        if args.fixed50 and arm not in ("direct","archived_path"):
            parser.error("--fixed50 applies to either HGT bypass")
        if arm == "summary":
            summarize()
        else:
            run(arm,args.fixed50)
