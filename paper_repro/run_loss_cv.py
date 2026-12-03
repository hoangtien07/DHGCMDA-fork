"""Sequential CPU replay with fold-boundary checkpoints and a matched control."""
import argparse
import inspect
import random
import sys
import tempfile
import textwrap
from unittest.mock import patch

import compare_loss_input as pilot
from compare_loss_input import runner, hetero_model, torch, np, digest_tensors, read_json, write_json

OUT = pilot.OUT.parent / "loss-cv"
TARGET = dict(top1_precision=.7915,top1_recall=.9421,top1_f1=.8600)


def checkpoint(path):
    alg, words, offset, cached, value = np.random.get_state()
    version, nums, gauss = random.getstate()
    assert gauss is None and alg == "MT19937"
    np.savez(path, torch=torch.get_rng_state().numpy(),words=words,offset=offset,cached=cached,
             value=value,version=version,nums=nums)


def restore(path):
    with np.load(path) as z:
        torch.set_rng_state(torch.from_numpy(z["torch"]))
        np.random.set_state(("MT19937",z["words"],int(z["offset"]),int(z["cached"]),float(z["value"])))
        random.setstate((int(z["version"]),tuple(map(int,z["nums"])),None))


def bounds(rows):
    return {k:[sum(r["metrics"][k] for r in rows)/5,
               (sum(r["metrics"][k] for r in rows)+5-len(rows))/5] for k in TARGET}


def run(arm,args,dataset,verify):
    folder = OUT/arm
    folder.mkdir(exist_ok=True)
    data = runner.author.Dataset(args,dataset)
    predictor = hetero_model.SimplifiedTypePredictor
    source = textwrap.dedent(inspect.getsource(predictor.forward))
    key = "F.softmax(type_logits / temperature, dim=2)"
    assert source.count(key)==1
    first = {}
    def transform(model,z):
        if model.training and "first_logits" not in first:
            first["first_logits"]=digest_tensors([z])
        return z if model.training and arm!="release" else z.softmax(2)
    scope = dict(vars(hetero_model), transform=transform)
    exec(compile(source.replace(key,"transform(self,type_logits / temperature)"),"<loss-cv>","exec"),scope)
    rows=[]
    for fold in (range(2,3) if arm=="matched" else range(1,6)):
        batch=data[fold-1]
        ids=batch[3][0].numpy()
        path=folder/f"fold{fold}.npz"
        rng=folder/f"rng{fold}.npz"
        marker=folder/f"fold{fold}.json"
        if marker.exists():
            item=read_json(marker)
            assert runner.sha(path)==item["sha256"] and runner.sha(rng)==item["rng_sha256"]
            restore(rng)
        else:
            assert not verify, f"Missing fold {fold}"
            if arm=="matched":
                restore(OUT/"release/rng1.npz")
            first.clear()
            print(f"Starting {arm} fold {fold}",flush=True)
            model=runner.author.HeterogenousGraphCLAMIR(args.mi_num,args.dis_num,[256,256],64,args).float()
            first.update(initial_parameters=digest_tensors(model.parameters()),
                         initial_torch_rng=digest_tensors([torch.get_rng_state()]),
                         fit_inputs=digest_tensors([*batch[2],batch[4]]))
            opt=torch.optim.AdamW(model.parameters(),lr=.0001,weight_decay=1e-5)
            torch.optim.lr_scheduler.ReduceLROnPlateau(opt,mode="min",factor=.8,patience=50)
            with patch.object(predictor,"forward",scope["forward"]):
                pred,steps=runner.train_full_fold(runner.author.train_epoch_optimized,model,batch,opt,args)
            evaluated=runner.author.evaluate_optimized_with_comprehensive_metrics(*pred)[2]
            arrays=dict(ids=ids,truth=pred[0].numpy(),scores=pred[2].numpy(),optimizer_steps=steps)
            if arm=="release" or (arm=="logits" and fold==1):
                original=(runner.OUT if arm=="release" else pilot.OUT)/path.name
                record=read_json(original.parent/"results.json")["folds"][fold-1]
                assert runner.sha(original)==record["sha256"]
                with np.load(original) as old:
                    for k,v in arrays.items():
                        a=np.asarray(v)
                        assert old[k].shape==a.shape and old[k].dtype==a.dtype and old[k].tobytes()==a.tobytes()
            np.savez_compressed(path,**arrays)
            checkpoint(rng)
            item=dict(fold=fold,first=first.copy(),sha256=runner.sha(path),rng_sha256=runner.sha(rng),
                      native={k:float(evaluated[k]) for k in TARGET})
        with np.load(path) as saved:
            np.testing.assert_array_equal(ids,saved["ids"])
            assert int(saved["optimizer_steps"])==650
            m,cm=runner.score(ids,saved["truth"],saved["scores"],batch[4].numpy())
            native=runner.author.Metric_fun().compute_top1_metrics(saved["truth"],saved["scores"])
            for k in TARGET:
                np.testing.assert_allclose([item["native"][k],native[k]],m[k],atol=1e-12,rtol=0)
        row={**item,"metrics":m,"confusion":cm}
        if marker.exists():
            assert row==item
        else:
            tmp=marker.with_suffix(".tmp")
            write_json(tmp,row)
            tmp.replace(marker)
        rows.append(row)
        intervals=bounds(rows)
        excluded=any(lo>TARGET[k]+.1 or hi<TARGET[k]-.1 for k,(lo,hi) in intervals.items())
        if (arm=="release" and fold==2) or arm=="matched" or (arm=="logits" and excluded):
            break
    result=dict(folds=len(rows),bounds=intervals,excluded=excluded) if arm=="logits" else dict(folds=len(rows))
    dest=folder/"completion.json"
    if verify:
        assert read_json(dest)==result
    else:
        write_json(dest,result)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("arm",choices=["release","logits","matched"])
    parser.add_argument("--verify",action="store_true")
    options=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        sys.argv=[sys.argv[0],"--out",tmp]
        runner.main(dataset_action=lambda a,d:run(options.arm,a,d,options.verify))
