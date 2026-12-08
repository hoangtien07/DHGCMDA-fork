"""Score the seed-1234 single-view contrast at shared checkpoints without extrapolation."""
import hashlib
import json
from pathlib import Path

import numpy as np

from check_harmonic import LABELS, PANEL


BASE = Path(__file__).resolve().parent / "v32-single-view-cv"
OUT = BASE / "seed1234-checkpoint-times"


def measure(y, calls):
    hit = y[np.arange(len(y)),calls]
    size = y.sum(axis=1)
    p = hit.mean()
    r = np.bincount(calls[hit],minlength=5)/y.sum(axis=0)
    native = 2*p*r.mean()/(p+r.mean()) if p else 0.
    return np.array([p,(hit/size).mean(),(2*hit/(1+size)).mean()]), native


def compare(fold, test_y, val_y, val_ids):
    test, validation, original, lengths = [], [], [], []
    for arm in ("none","no_dv"):
        name = f"fold{fold}-{arm}.npz"
        source = BASE/name
        with np.load(source) as previous, np.load(OUT/name) as new:
            assert str(new["source_sha256"]) == hashlib.sha256(source.read_bytes()).hexdigest()
            np.testing.assert_array_equal(test_y,previous["truth"])
            np.testing.assert_array_equal(val_ids,new["val_ids"])
            epochs, best = new["epochs"], int(previous["epoch"])
            np.testing.assert_array_equal(epochs,np.arange(10,min(650,best+100)+1,10))
            test_calls, val_calls = new["test_calls"],new["validation_calls"]
            assert test_calls.shape==(len(epochs),len(test_y)) and val_calls.shape==(len(epochs),len(val_y))
            np.testing.assert_array_equal(test_calls[best//10-1],previous["probabilities"].argmax(1))
            scores = [measure(val_y,row) for row in val_calls]
            native = new["validation_f1"]
            np.testing.assert_allclose(native,[n for _,n in scores],atol=1e-14,rtol=0)
            assert int(epochs[native.argmax()]) == best
            test.append([measure(test_y,row) for row in test_calls])
            validation.append({"native":native,"sample":np.array([s[2] for s,_ in scores])})
            original.append(best//10-1)
            lengths.append(len(epochs))
    common = min(lengths)

    def outcome(indices):
        (full,n0),(single,n1) = [curve[int(i)] for curve,i in zip(test,indices)]
        return {"epochs":[10*(int(i)+1) for i in indices], "two_view_prf":full.tolist(),
                "one_view_prf":single.tolist(), "sample_prf_delta":(single-full).tolist(),
                "native_f1_delta":float(n1-n0)}

    conditions = {"historical":outcome(original)}
    for metric in ("native","sample"):
        all_steps = [v[metric] for v in validation]
        shared_steps = np.array([v[:common] for v in all_steps])
        individual = [v.argmax() for v in all_steps]
        if metric=="native":
            np.testing.assert_array_equal(individual,original)
        else:
            conditions["sample_individual_all"] = outcome(individual)
        conditions[metric+"_individual_common"] = outcome(shared_steps.argmax(axis=1))
        together = shared_steps.mean(axis=0).argmax()
        conditions[metric+"_shared_common"] = outcome([together,together])
    oracle_epochs = [int(np.argmax([score[0][2] for score in arm])) for arm in test]
    return {"fold":fold,"last_epochs":[10*n for n in lengths],"conditions":conditions,
            "independent_test_f1_maxima":outcome(oracle_epochs),
            "fixed":[outcome([i,i]) for i in range(common)]}


def oracle(folds, paper):
    """Enumerate a common epoch per fold, using test labels only to bound attainability."""
    # Each per-ID score is an integer multiple of 1/60 for 1..5 true types.
    paper = np.asarray(paper,dtype=np.int64)
    arrays = []
    for fold in folds:
        scores = np.array([r["two_view_prf"]+r["one_view_prf"] for r in fold["fixed"]])
        scaled = scores*(1747*60)
        rounded = np.rint(scaled).astype(np.int64)
        np.testing.assert_allclose(scaled,rounded,rtol=0,atol=1e-8)
        arrays.append(rounded)
    partial = arrays[0]
    for values in arrays[1:-1]:
        partial = (partial[:,None,:]+values[None,:,:]).reshape(-1,6)
    den = 8735*60
    targets = {"six_absolute":paper.ravel(),"three_deltas":paper[1]-paper[0],
               "f1_delta":(paper[1]-paper[0])[-1:]}
    best = {}
    counts = {key:{"within_print_rounding":0,"within_0.1":0} for key in targets}
    for i,last in enumerate(arrays[-1]):
        combined = partial + last
        diffs = combined[:,3:]-combined[:,:3]
        for key,scores in (("six_absolute",combined),("three_deltas",diffs),("f1_delta",diffs[:,-1:])):
            err = np.max(np.abs(scores*10000-targets[key]*den),axis=1)
            # A difference of two four-decimal cells has twice the rounding allowance.
            allowance = 1 if key=="six_absolute" else 2
            counts[key]["within_print_rounding"] += int(np.count_nonzero(2*err<=allowance*den))
            counts[key]["within_0.1"] += int(np.count_nonzero(err<=1000*den))
            j = int(err.argmin())
            if key not in best or err[j]<best[key][0]:
                coord = [*np.unravel_index(j,tuple(map(len,arrays[:-1]))),i]
                np.testing.assert_array_equal(sum(a[k] for a,k in zip(arrays,coord)),combined[j])
                best[key] = (err[j],{"max_abs_gap":float(err[j]/(10000*den)),
                                     "epochs":[10*(int(k)+1) for k in coord],
                                     "absolute_prf":(combined[j].reshape(2,3)/den).tolist(),
                                     "delta_prf":(diffs[j]/den).tolist()})
    return {"combinations":int(np.prod(list(map(len,arrays)))),"counts":counts,
            "best":{key:info for key,(_,info) in best.items()}}


def main():
    data = BASE.parents[3]/"faithful_repro/data/v3.2_ref_MDAv3.2-3.npz"
    summary = json.loads((BASE/"summary.json").read_bytes())
    assert hashlib.sha256(data.read_bytes()).hexdigest()==summary["sha256"][data.name]
    with np.load(data) as z:
        labels = z["Y"]>0
    ids = np.argwhere(labels.any(2))
    np.random.default_rng(1234).shuffle(ids)
    splits = np.split(ids,5)
    folds = []
    for f,pairs in enumerate(splits):
        rest = np.concatenate(splits[:f]+splits[f+1:])
        val_ids = rest[:699]
        assert len(pairs)==1747 and len(rest[699:])==6289
        for arm in ("none","no_dv"):
            with np.load(BASE/f"fold{f}-{arm}.npz") as z:
                np.testing.assert_array_equal(z["test"],pairs)
        folds.append(compare(f,labels[tuple(pairs.T)],labels[tuple(val_ids.T)],val_ids))

    def average(rows):
        mean = {k:np.mean([r[k] for r in rows],axis=0).tolist() for k in
                ("two_view_prf","one_view_prf","sample_prf_delta","native_f1_delta")}
        mean["sample_f1_delta_omitting_fold4"] = float(np.mean([r["sample_prf_delta"][2] for r in rows[:4]]))
        return mean

    means = {k:average([r["conditions"][k] for r in folds]) for k in folds[0]["conditions"]}
    np.testing.assert_allclose(means["historical"]["sample_prf_delta"],summary["means"]["sample_delta"],
                               rtol=0,atol=1e-14)
    fixed = {10*(i+1):average([r["fixed"][i] for r in folds])
             for i in range(min(len(r["fixed"]) for r in folds))}
    paper = np.asarray(PANEL["v3.2"])
    delta = (paper[LABELS.index("w/o DV")]-paper[LABELS.index("DHGCMDA")])/10000
    report = {"paper_delta":delta.tolist(),"means":means,"fixed_common_to_all":fixed,"folds":folds}
    winners = [r["independent_test_f1_maxima"] for r in folds]
    report["independent_test_f1_upper"] = {key:float(np.mean([r[key][2] for r in winners]))
                                          for key in ("two_view_prf","one_view_prf")}
    report["test_oracle"] = oracle(folds,paper[[LABELS.index("DHGCMDA"),LABELS.index("w/o DV")]])
    (OUT/"summary.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
