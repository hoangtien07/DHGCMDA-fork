"""Join out-of-fold type predictions by miRNA/disease IDs in the original CSV axes."""
import io
import json
import re
import subprocess

import numpy as np

from replay_v20_fork_anchor import OUT, ROOT, SOURCE
from run_v20_haswell_fold import PAIRED, HISTORY, trainer


def prf(truth, p):
    pred = p.argmax(1)
    hit = truth[np.arange(len(truth)), pred]
    support = truth.sum(0)
    correct = (truth & (pred[:, None] == np.arange(4))).sum(0)
    precision, recall = hit.mean(), (correct/support).mean()
    values = [precision, recall, 2*precision*recall/(precision+recall)]
    official = trainer.top1(truth, p)
    np.testing.assert_allclose(values, [official[f"top1_{k}"] for k in ("precision","recall","f1")],
                               atol=1e-14, rtol=0)
    return values


def prepare():
    csv = "v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv"
    old = subprocess.check_output(["git", "show", f"{SOURCE}:{csv}"], cwd=ROOT)
    rows = np.loadtxt(io.BytesIO(old), delimiter=",", dtype=int)-1
    np.testing.assert_array_equal(rows, np.loadtxt(ROOT/csv, delimiter=",", dtype=int)-1)
    with np.load(HISTORY/"data/v2.0.npz") as ds:
        truth = ds["Y"] > 0
        np.testing.assert_array_equal(ds["mir_names"], np.arange(1,496))
        np.testing.assert_array_equal(ds["dis_names"], np.arange(1,384))
    rebuilt = np.zeros_like(truth)
    scalar = np.zeros(truth.shape[:2], dtype=np.int8)
    for i,j,k in rows:
        rebuilt[i,j,k] = True
        scalar[i,j] = k+1
    np.testing.assert_array_equal(rebuilt, truth)
    onehot = np.eye(5, dtype=bool)[scalar][:,:,1:]
    fold_map = np.full(scalar.shape, -1)
    scores = np.full(truth.shape, np.nan)
    reference = json.loads((PAIRED/"summary.json").read_bytes())
    for f in range(5):
        with np.load(PAIRED/f"fold{f}-none.npz") as ds:
            test = tuple(ds["test"].T)
            all_ids = np.concatenate([ds[k] for k in ("train","val","test")])
            assert len(np.unique(all_ids, axis=0)) == len(all_ids) == 1498
            assert truth[tuple(all_ids.T)].any(1).all()
            assert (fold_map[test] == -1).all()
            fold_map[test] = f
            scores[test] = ds["scores"]
            np.testing.assert_allclose(prf(truth[test],scores[test]), reference["folds"][f]["none"]["prf"])
    assert np.array_equal(fold_map >= 0, truth.any(2))
    return scalar, onehot, truth, fold_map, scores


def compare():
    scalar, onehot, truth, fold_map, scores = prepare()
    report = {"fork_source": SOURCE, "round2_on_fork_folds": [], "pilot": {}}
    fork_ids = []
    with np.load(OUT/"fork-splits.npz") as ds:
        np.testing.assert_array_equal(ds["scalar"], scalar)
        for f in range(1,6):
            ids = ds[f"test{f}"]
            key = tuple(ids.T)
            fit = ds[f"train{f}"]
            assert len(ids) == 268 and len(fit) == 1072
            assert set(map(tuple,ids)).isdisjoint(map(tuple,fit))
            fork_ids.append(ids)
            report["round2_on_fork_folds"].append({
                "round2_fold_counts": np.bincount(fold_map[key], minlength=5).tolist(),
                "scalar": prf(onehot[key],scores[key]), "multi": prf(truth[key],scores[key])})
        assert len(np.unique(np.concatenate(fork_ids), axis=0)) == 1340
        fit_first = ds["train1"]
    for label in ("scalar","multi"):
        report[f"round2_mean_{label}_on_1340"] = np.mean(
            [r[label] for r in report["round2_on_fork_folds"]], axis=0).tolist()
    all_keys = tuple(np.concatenate(fork_ids).T)
    report["round2_scalar_hits_on_1340"] = int((scores[all_keys].argmax(1)+1 == scalar[all_keys]).sum())
    ids = fork_ids[0]
    key = tuple(ids.T)
    predictions = {"round2": scores[key]}
    for name in ("fork-fold1", "fork-fit-only-fold1"):
        with np.load(OUT/f"{name}.npz") as ds:
            np.testing.assert_array_equal(ds["test"], ids)
            np.testing.assert_array_equal(ds["fit"], fit_first)
            np.testing.assert_array_equal(ds["labels"], scalar[key])
            visible = ds["visible_in_first_forward"]
            np.testing.assert_array_equal(visible, scalar[key] if name=="fork-fold1" else np.zeros(len(ids)))
            if "gip_source_pairs_after_mask" in ds:
                report["pilot"]["remaining_gip_pairs"] = int(ds["gip_source_pairs_after_mask"])
            predictions[name] = ds["scores"][:,1:]
            meta = json.loads((OUT/f"{name}.json").read_bytes())
            np.testing.assert_allclose(prf(onehot[key], predictions[name]),
                [meta[f"top1_{k}"] for k in ("precision","recall","f1")], atol=1e-12, rtol=0)
    report["pilot"]["n_multilabel"] = int((truth[key].sum(1)>1).sum())
    single = truth[key].sum(1) == 1
    np.testing.assert_array_equal(onehot[key][single], truth[key][single])
    for name, p in predictions.items():
        np.testing.assert_allclose(p.sum(1), 1, rtol=0, atol=3e-7)
        report["pilot"][name] = {"scalar": prf(onehot[key],p), "multi": prf(truth[key],p),
                                 "single_label_subset": prf(truth[key][single],p[single])}
    for name in ("fork-fold1","fork-fit-only-fold1"):
        model = predictions[name].argmax(1)
        base = predictions["round2"].argmax(1)
        fork_hit = model+1 == scalar[key]
        base_hit = base+1 == scalar[key]
        report["pilot"][name]["scalar_hits_vs_round2"] = {
            "fork_only": int((fork_hit & ~base_hit).sum()), "round2_only": int((~fork_hit & base_hit).sum()),
            "both": int((fork_hit & base_hit).sum()), "neither": int((~fork_hit & ~base_hit).sum())}
    before = predictions["fork-fold1"].argmax(1)+1
    after = predictions["fork-fit-only-fold1"].argmax(1)+1
    report["pilot"]["fork_mask_changes"] = {
        "changed_type": int((before != after).sum()),
        "gained_scalar_hit": int(((before != scalar[key]) & (after == scalar[key])).sum()),
        "lost_scalar_hit": int(((before == scalar[key]) & (after != scalar[key])).sum())}
    raw = {"ids_zero_based": ids, "round2_fold_zero_based": fold_map[key], "scalar_code": scalar[key],
           "all_types": truth[key], **predictions}
    np.savez_compressed(OUT/"joined-fold1.npz", **raw)
    log = (ROOT/"logs/k_sweep_K7_seed1.log").read_text(encoding="utf-8", errors="replace")
    # Some archived PowerShell logs were written as UTF-16.
    if "\x00" in log:
        log = (ROOT/"logs/k_sweep_K7_seed1.log").read_text(encoding="utf-16")
    report["historical_fork_fold1_rounded_f1"] = float(re.search(r"Fold 1 completed.*?Top-1 F1: ([.\d]+)", log)[1])
    avg = re.search(r"Average Top-1 metrics across folds: .*?'top1_f1': np.float64\(([\d.]+)\)", log)
    report["historical_fork_mean_scalar_f1"] = float(avg[1])
    (OUT/"comparison.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    compare()
