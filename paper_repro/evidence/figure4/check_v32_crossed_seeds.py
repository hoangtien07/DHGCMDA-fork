"""Cross the two historical split and training seeds for the paired R4 single-view effect."""
import hashlib
import json

import numpy as np

from check_v32_prediction_mix import credits
from check_v32_single_view_seeds import OUT, R4, verify_seed


def contrasts(a):
    # Rows are split seeds, columns are training seeds. All contrasts use level 2 minus level 1.
    split = a[1]-a[0]
    fit = a[:,1]-a[:,0]
    diagonal = a[1,1]-a[0,0]
    np.testing.assert_allclose(split.mean()+fit.mean(),diagonal,atol=1e-14,rtol=0)
    return {"split_at_fit_1_and_2":split.tolist(), "fit_at_split_1_and_2":fit.tolist(),
            "average_split":float(split.mean()), "average_fit":float(fit.mean()),
            "interaction":float(fit[1]-fit[0]), "diagonal_change":float(diagonal)}


def main():
    data = R4/"data/v3.2_ref_MDAv3.2-3.npz"
    with np.load(data) as z:
        labels = z["Y"]>0
    report = {"cells":{}}
    negative_pool = np.flatnonzero(~labels.any(2))
    banks = {}
    tables = {key:np.zeros((2,2)) for key in ("sample_f1","r4_f1","frequency_only",
                                               "sample_f1_two_view","sample_f1_one_view")}
    cfg = None
    for split in (1,2):
        log = R4/"results_r4"/f"v3.2_ref_MDAv3.2-3_type_none_s{split}.json"
        args = json.loads(log.read_bytes())["args"]
        assert args.pop("seed") == split
        del args["out"]
        if cfg is None:
            cfg = args
        assert cfg == args
        ordered = np.argwhere(labels.any(2))
        np.random.default_rng(split).shuffle(ordered)
        parts = np.split(ordered,5)
        for f,test in enumerate(parts):
            rest = np.concatenate(parts[:f]+parts[f+1:])
            val, train = rest[:699], rest[699:]
            eligible = np.ones(labels.shape[:2],dtype=bool)
            for ids in (train,val,test):
                eligible[tuple(ids.T)] = False
            np.testing.assert_array_equal(np.flatnonzero(eligible),negative_pool)
            for fit in (1,2):
                idx = np.random.default_rng(fit).choice(len(negative_pool),len(train)*args["neg_ratio"],False)
                bank = negative_pool[idx]
                np.testing.assert_array_equal(bank,banks.setdefault(fit,bank))
        for fit in (1,2):
            folder = OUT/(f"seed{split}" if fit==split else f"split{split}-fit{fit}")
            stored = json.loads((folder/"summary.json").read_bytes())
            for path in (data,log,R4/"code/faithful_r4.py"):
                assert hashlib.sha256(path.read_bytes()).hexdigest() == stored["sha256"][path.name]
            verified, change = verify_seed(split,labels,fit_seed=fit)
            n = len(change)
            assert n == 8735
            weighted_change = change*2/(1+labels[labels.any(2)].sum(axis=1))
            np.testing.assert_allclose(weighted_change.mean(),verified["sample_delta"][2],atol=1e-14,rtol=0)
            mix = []
            for f in range(5):
                path = folder/f"fold{f}-none.npz"
                with np.load(path) as a, np.load(folder/f"fold{f}-no_dv.npz") as b:
                    np.testing.assert_array_equal(a["test"],b["test"])
                    mean_credit = credits(a["truth"]).mean(0)
                    full = a["probabilities"].argmax(1)
                    single = b["probabilities"].argmax(1)
                    mix.append(float(np.mean(mean_credit[single]-mean_credit[full])))
            cell = {"sample_f1":verified["sample_delta"][2], "r4_f1":verified["r4_delta"][2],
                    "frequency_only":float(np.mean(mix))}
            cell.update(sample_f1_two_view=stored["means"]["sample_full"][2],
                        sample_f1_one_view=stored["means"]["sample_single"][2],
                        fold_sample_deltas=[r["sample_delta"][2] for r in stored["folds"]],
                        gains=verified["gains"], losses=verified["losses"])
            for key,table in tables.items():
                table[split-1,fit-1] = cell[key]
            report["cells"][f"split{split}-fit{fit}"] = cell
    np.testing.assert_allclose(tables["sample_f1_one_view"]-tables["sample_f1_two_view"],
                               tables["sample_f1"],atol=1e-14,rtol=0)
    report["contrasts"] = {key:contrasts(table) for key,table in tables.items()}
    report["existence_negatives"] = {"eligible_pairs":len(negative_pool),"per_fit":len(banks[1]),
                                     "shared_between_fit_seeds":len(np.intersect1d(banks[1],banks[2]))}
    (OUT/"crossed-seeds.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
