"""Replay split 1 and compare both view configurations at identical training times."""
import argparse
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_limits

from compare_v32_single_view import OUT, R4, r4


DEST = OUT / "split1-checkpoint-times"
GRID = np.arange(10,101,10)
ARMS = ("none","no_dv")


def archive(seed, fold, arm):
    if seed == 1234:
        return OUT/f"fold{fold}-{arm}.npz"
    directory = OUT / ("seed1" if seed == 1 else "split1-fit2")
    return directory / f"fold{fold}-{arm}.npz"


def replay(seed, only_arm=None):
    split_seed = 1234 if seed == 1234 else 1
    log = R4 / "results_r4"/f"v3.2_ref_MDAv3.2-3_type_none_s{split_seed}.json"
    bundle = R4 / "data/v3.2_ref_MDAv3.2-3.npz"
    hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (log,bundle,R4/"code/faithful_r4.py")}
    args = SimpleNamespace(**json.loads(log.read_bytes())["args"])
    assert args.seed == split_seed and args.eval_every == 10 and args.patience == 10 and args.early_stop
    with np.load(bundle,allow_pickle=True) as z:
        data = dict(z)
    folds = r4.make_splits(data["Y"],args,np.random.default_rng(args.seed))
    args.seed = seed
    torch.set_num_threads(args.threads)
    directory = OUT/"seed1234-checkpoint-times" if seed == 1234 else DEST/f"fit{seed}"
    directory.mkdir(parents=True,exist_ok=True)
    for f,fold in enumerate(folds):
        test,val = fold["test"],fold["val"]
        val_truth = data["Y"][tuple(val.T)]
        assert (len(fold["train"]),len(val),len(test)) == (6289,699,1747)
        for arm in ARMS:
            if only_arm is not None and only_arm != arm:
                continue
            args.ablation = arm
            base = archive(seed,f,arm)
            with np.load(base) as z:
                assert hashes == json.loads(str(z["hashes"])) and int(z["seed"]) == seed
                np.testing.assert_array_equal(test,z["test"])
                original = z["probabilities"]
                best = int(z["epoch"])
            fingerprint = hashlib.sha256(base.read_bytes()).hexdigest()
            epochs = np.arange(10,min(650,best+100)+1,10) if seed==1234 else GRID
            path = directory / f"fold{f}-{arm}.npz"
            if path.exists():
                with np.load(path) as z:
                    assert str(z["source_sha256"]) == fingerprint
                    np.testing.assert_array_equal(z["epochs"],epochs)
                continue
            args.epochs = 650 if seed == 1234 else max(best,int(GRID[-1]))
            calls, validation, snapshots = {}, {}, set()
            val_calls = {}
            step = 0
            forward = r4.DHGCMDA.forward
            def capture(model, *inputs):
                nonlocal step
                result = forward(model,*inputs)
                if model.training:
                    step += 1
                elif (step in epochs or step == best) and step not in snapshots:
                    # Native validation forward, after optimizer and any graph refresh.
                    snapshots.add(step)
                    p = result[1].detach().numpy()
                    test_p = p[tuple(test.T)]
                    if step == best:
                        np.testing.assert_array_equal(test_p,original)
                    if step in epochs:
                        calls[step] = test_p.argmax(1).astype(np.uint8)
                        val_p = p[tuple(val.T)]
                        validation[step] = r4.top1(val_truth,val_p)["top1_f1"]
                        if seed == 1234:
                            val_calls[step] = val_p.argmax(1).astype(np.uint8)
                return result
            r4.seed_all(seed+f)
            with patch.object(r4.DHGCMDA,"forward",capture):
                result = r4.run_fold(data,fold,args,torch.device("cpu"),lambda _:None)
            assert best in snapshots and set(calls)==set(epochs) and result["best_epoch"] == best
            extra = {}
            if seed == 1234:
                assert step == epochs[-1]
                extra.update(validation_calls=np.stack([val_calls[e] for e in epochs]),val_ids=val)
            temp = path.with_suffix(".tmp.npz")
            np.savez_compressed(temp,epochs=epochs,test_calls=np.stack([calls[e] for e in epochs]),
                                validation_f1=np.array([validation[e] for e in epochs]),source_sha256=fingerprint,**extra)
            temp.replace(path)
            print(f"fit {seed} fold {f} {arm}: archived probabilities matched at epoch {best}",flush=True)


def summarize():
    rows = []
    for f in range(5):
        val_scores, calls, original_scores = [], [], []
        for seed in (1,2):
            for arm in ARMS:
                base = archive(seed,f,arm)
                with np.load(base) as z:
                    truth = z["truth"]
                    pairs = z["test"]
                    if not calls:
                        reference, ids = truth,pairs
                    np.testing.assert_array_equal(truth,reference)
                    np.testing.assert_array_equal(pairs,ids)
                    original_scores.append(z["probabilities"].argmax(1))
                    historical_epoch = int(z["epoch"])
                with np.load(DEST/f"fit{seed}"/f"fold{f}-{arm}.npz") as z:
                    assert str(z["source_sha256"]) == hashlib.sha256(base.read_bytes()).hexdigest()
                    np.testing.assert_array_equal(z["epochs"],GRID)
                    val_scores.append(z["validation_f1"])
                    calls.append(z["test_calls"])
                    assert val_scores[-1].shape == GRID.shape and np.isfinite(val_scores[-1]).all()
                    assert calls[-1].shape == (len(GRID),len(ids)) and calls[-1].max() < reference.shape[1]
                    if historical_epoch in GRID:
                        pick = val_scores[-1].argmax()
                        assert GRID[pick] == historical_epoch
                        np.testing.assert_array_equal(calls[-1][pick],original_scores[-1])
        # One shared epoch per fold across both architectures and both fit seeds.
        validation = np.asarray(val_scores)
        k = int(validation.mean(axis=0).argmax())
        individual = validation.argmax(axis=1)
        by_seed = validation.reshape(2,2,-1).mean(axis=1).argmax(axis=1)
        calls = np.asarray(calls)
        credit = 2*reference/(1+reference.sum(1,keepdims=True))
        def scores(pred):
            pred = np.asarray(pred)
            values = credit[np.arange(len(ids)),pred].mean(axis=-1).reshape(2,2)
            dominant = [np.bincount(row,minlength=5).max()/len(ids) for row in pred]
            return {"two_and_one_view_by_seed":values.tolist(), "delta_by_seed":np.diff(values,axis=1)[:,0].tolist(),
                    "top1_agreement_by_seed":(pred[::2]==pred[1::2]).mean(axis=1).tolist(),
                    "most_frequent_call_share":np.reshape(dominant,(2,2)).tolist()}
        cells = {"original":scores(original_scores),
                 "individual_validation_grid":scores(calls[np.arange(4),individual]),
                 "shared_within_seed":scores(calls[np.arange(4),by_seed.repeat(2)]),
                 "shared_validation":scores(calls[:,k])}
        for i,e in enumerate(GRID):
            cells[f"epoch{e}"] = scores(calls[:,i])
        rows.append({"fold":f,"shared_validation_epoch":int(GRID[k]),
                     "shared_within_seed_epochs":GRID[by_seed].tolist(),
                     "individual_grid_epochs":GRID[individual].reshape(2,2).tolist(),"conditions":cells})
    means = {}
    for name in rows[0]["conditions"]:
        a = np.mean([v["conditions"][name]["delta_by_seed"] for v in rows],axis=0)
        means[name] = {"delta_by_seed":a.tolist(),"fit2_minus_fit1":float(a[1]-a[0])}
        for key in ("top1_agreement_by_seed","most_frequent_call_share"):
            means[name][key] = np.mean([v["conditions"][name][key] for v in rows],axis=0).tolist()
    for n,name in enumerate(("seed1","split1-fit2")):
        original = json.loads((OUT/name/"summary.json").read_bytes())
        np.testing.assert_allclose(means["original"]["delta_by_seed"][n],original["means"]["sample_delta"][2],
                                   atol=1e-14,rtol=0)
    (DEST/"summary.json").write_bytes((json.dumps({"folds":rows,"means":means},indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fit-seed", type=int, choices=(1,2,1234))
    parser.add_argument("--arm", choices=ARMS)
    options = parser.parse_args()
    with threadpool_limits(limits=1):
        if options.fit_seed is None:
            summarize()
        else:
            replay(options.fit_seed,options.arm)
