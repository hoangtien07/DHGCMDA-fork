"""Verify paired predictions and summarize the Figure 4a single-view contrast across seeds."""
import hashlib
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import precision_recall_fscore_support

from check_harmonic import LABELS, PANEL


OUT = Path(__file__).resolve().parent / "v32-single-view-cv"
R4 = OUT.parents[3] / "faithful_repro"


def verify_seed(seed, labels, fit_seed=None):
    folder = OUT if seed == 1234 else OUT / f"seed{seed}"
    fit_seed = seed if fit_seed is None else fit_seed
    if fit_seed != seed:
        folder = OUT / f"split{seed}-fit{fit_seed}"
    results = json.loads((folder / "summary.json").read_bytes())
    pairs = np.argwhere(labels.any(2))
    np.random.default_rng(seed).shuffle(pairs)
    splits = np.split(pairs, 5)
    change = np.zeros(labels.shape[:2], dtype=int)
    metrics = []
    for fold, ids in enumerate(splits):
        truth = labels[tuple(ids.T)]
        scores = {}
        hits = {}
        stored = results["folds"][fold]
        for arm, field in (("none","full"),("no_dv","single")):
            with np.load(folder / f"fold{fold}-{arm}.npz") as data:
                assert str(data["arm"]) == arm and int(data["seed"]) == fit_seed
                assert int(data["split_seed"] if "split_seed" in data else data["seed"]) == seed
                assert json.loads(str(data["hashes"])) == results["sha256"]
                np.testing.assert_array_equal(ids, data["test"])
                np.testing.assert_array_equal(truth, data["truth"])
                prediction = data["probabilities"].argmax(1)
            selected = np.eye(5, dtype=bool)[prediction]
            sample = precision_recall_fscore_support(truth,selected,average="samples",zero_division=0)[:3]
            recall = precision_recall_fscore_support(truth,selected,average="macro",zero_division=0)[1]
            precision = sample[0]
            native = [precision, recall, 2*precision*recall/(precision+recall)]
            np.testing.assert_allclose(native, stored[field], atol=1e-14, rtol=0)
            np.testing.assert_allclose(sample, stored["sample_"+field], atol=1e-14, rtol=0)
            scores[arm] = np.array([native,sample])
            hits[arm] = truth[np.arange(len(ids)),prediction].astype(int)
        change[tuple(ids.T)] = hits["no_dv"]-hits["none"]
        metrics.append(scores["no_dv"]-scores["none"])
    metrics = np.array(metrics)
    mean = metrics.mean(axis=0)
    for row, key in zip(mean, ("delta_single_minus_full","sample_delta")):
        np.testing.assert_allclose(row, results["means"][key], atol=1e-14, rtol=0)
    all_pos = labels.any(2)
    changes = change[all_pos]
    multiplicity = labels[all_pos].sum(1)
    pair_f1_delta = 2*changes/(1+multiplicity)
    np.testing.assert_allclose(pair_f1_delta.mean(), mean[1,2], atol=1e-14, rtol=0)
    loo = (metrics[:,1,2].sum()-metrics[:,1,2])/4
    groups = {}
    for size in range(1, 6):
        mask = multiplicity == size
        groups[size] = {"pairs":int(mask.sum()), "net_hits":int(changes[mask].sum()),
                        "sample_f1_contribution":float(pair_f1_delta[mask].sum()/len(changes))}
    assert groups[5]["net_hits"] == 0
    return {"r4_delta":mean[0].tolist(), "sample_delta":mean[1].tolist(),
            "sample_f1_negative_folds":int((metrics[:,1,2]<0).sum()),
            "sample_f1_delta_omitting_each_fold":loo.tolist(),
            "by_true_label_count":groups,
            "gains":int((changes>0).sum()),"losses":int((changes<0).sum())}, changes


def main():
    data_path = R4 / "data/v3.2_ref_MDAv3.2-3.npz"
    with np.load(data_path) as archive:
        labels = archive["Y"] > 0
    assert int(labels.any(2).sum()) == 8735 and int(labels.sum()) == 11748
    paper = np.array(PANEL["v3.2"])
    delta = (paper[LABELS.index("w/o DV")]-paper[LABELS.index("DHGCMDA")])/10000
    report = {"paper_delta":delta.tolist(),"by_seed":{}}
    aligned = []
    config = None
    for seed in (1234,1,2):
        folder = OUT if seed==1234 else OUT/f"seed{seed}"
        source_hashes = json.loads((folder/"summary.json").read_bytes())["sha256"]
        log = R4/"results_r4"/f"v3.2_ref_MDAv3.2-3_type_none_s{seed}.json"
        for path in [log,data_path,R4/"code/faithful_r4.py"]:
            assert hashlib.sha256(path.read_bytes()).hexdigest()==source_hashes[path.name]
        args = json.loads(log.read_bytes())["args"]
        assert args.pop("seed") == seed
        del args["out"]
        if config is None:
            config = args
        assert config == args
        summary, change = verify_seed(seed,labels)
        report["by_seed"][seed] = summary
        aligned.append(change)
    for name, group in (("additional_seeds",(1,2)),("all_three",(1234,1,2))):
        report[name] = {key:np.mean([report["by_seed"][s][key] for s in group],axis=0).tolist()
                        for key in ("r4_delta","sample_delta")}
    aligned = np.array(aligned)
    report["same_id_across_seeds"] = {
        "always_lost":int((aligned==-1).all(0).sum()),"always_gained":int((aligned==1).all(0).sum()),
        "both_gain_and_loss":int(((aligned.min(0)<0)&(aligned.max(0)>0)).sum())}
    (OUT/"across-seeds.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
