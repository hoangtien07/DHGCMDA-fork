"""Verify the five paired splits, rescore their predictions, and compare Figure 4a."""
import hashlib
import json
from types import SimpleNamespace

import numpy as np

from check_harmonic import PANEL
from run_v20_haswell_fold import DEST, HISTORY, PAIRED, trainer


def scores_from_counts(row, truth):
    support = truth.sum(0).astype(int)
    hits = np.array(row["per_type_recall"]) * support
    np.testing.assert_allclose(hits, hits.round(), atol=1e-10, rtol=0)
    hits = hits.round().astype(int)
    assert sum(row["pred_hist"]) == row["n"] == len(truth)
    assert np.all((hits >= 0) & (hits <= support) & (hits <= row["pred_hist"]))
    p, r = hits.sum()/len(truth), (hits/support).mean()
    prf = [p, r, 2*p*r/(p+r)]
    np.testing.assert_allclose(prf, [row[f"top1_{k}"] for k in ("precision", "recall", "f1")],
                               atol=1e-12, rtol=0)
    return prf


def summarize():
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
              (HISTORY/"code/faithful_round2.py", HISTORY/"data/v2.0.npz")}
    assert hashes == json.loads((DEST/"summary.json").read_bytes())["input_sha256"]
    with np.load(HISTORY/"data/v2.0.npz") as data:
        y = data["Y"]
    modes = ("none", "no_hgt")
    reference = {m: json.loads((DEST/f"haswell-{m}.json").read_bytes()) for m in modes}
    cfg = SimpleNamespace(**reference["none"]["args"])
    assert vars(cfg) | {"ablation": "no_hgt", "out": reference["no_hgt"]["args"]["out"]} == reference["no_hgt"]["args"]
    folds = trainer.make_splits(y, cfg, np.random.default_rng(cfg.seed))
    known_ids = set(map(tuple, np.argwhere(y.any(2))))
    tests = np.concatenate([fold["test"] for fold in folds])
    assert set(map(tuple, tests)) == known_ids and len(tests) == len(known_ids) == 1498
    history = {m: json.loads((HISTORY/f"results/v2.0_type_{m}_s1234.json").read_bytes())["folds"] for m in modes}
    runs = []
    for f, fold in enumerate(folds):
        parts = np.concatenate(list(fold.values()))
        assert len(parts) == len(known_ids) and set(map(tuple, parts)) == known_ids
        truth = y[tuple(fold["test"].T)] > 0
        paired = {"fold": f, "n_test": len(truth)}
        calls = {}
        for mode in modes:
            if f == 0:
                row = reference[mode]["folds"][0]
            else:
                base = PAIRED/f"fold{f}-{mode}"
                row = json.loads(base.with_suffix(".json").read_bytes())
                assert row["ablation"] == mode
                with np.load(base.with_suffix(".npz")) as data:
                    for split in ("train", "val", "test"):
                        np.testing.assert_array_equal(data[split], fold[split])
                    p, curve = data["scores"], data["validation_f1"]
                    assert p.shape == truth.shape and np.isfinite(p).all()
                    np.testing.assert_allclose(p.sum(1), 1, rtol=0, atol=3e-7)
                    pred = p.argmax(1)
                    calls[mode] = pred
                    np.testing.assert_array_equal(row["pred_hist"], np.bincount(pred, minlength=y.shape[2]))
                    np.testing.assert_allclose(row["per_type_recall"],
                        (truth * (pred[:, None] == np.arange(y.shape[2]))).sum(0)/truth.sum(0), rtol=0, atol=1e-12)
                    assert row["best_val"] == max(curve) and row["best_epoch"] == (np.argmax(curve)+1)*cfg.eval_every
                    assert len(curve)*cfg.eval_every == min(cfg.epochs, row["best_epoch"]+cfg.eval_every*cfg.patience)
            old = history[mode][f]
            assert row["fold"] == old["fold"] == f
            paired[mode] = {"prf": scores_from_counts(row, truth), "epoch": row["best_epoch"],
                            "historical_prf": scores_from_counts(old, truth), "historical_epoch": old["best_epoch"]}
        if calls:
            full, bypass = (truth[np.arange(len(truth)), calls[m]] > 0 for m in modes)
            paired["test_id_changes"] = {"changed_type": int((calls["none"] != calls["no_hgt"]).sum()),
                                         "gained_hit": int((~full & bypass).sum()),
                                         "lost_hit": int((full & ~bypass).sum())}
        runs.append(paired)
    paper = np.array([PANEL["v2.0"][i] for i in (0, 4)])/10000
    summary = {"input_sha256": hashes, "paper_prf_full_and_without_hgt": paper.tolist(), "folds": runs}
    for name, key in (("haswell", "prf"), ("historical", "historical_prf")):
        values = np.array([[row[m][key] for m in modes] for row in runs])
        delta = values[:, 1, 2] - values[:, 0, 2]
        mean = values.mean(0)
        summary[name] = {"mean_prf": mean.tolist(), "signed_prf_gaps_vs_paper": (mean-paper).tolist(),
                         "paired_f1_delta": delta.tolist(), "mean_f1_delta": delta.mean(),
                         "folds_with_lower_f1": int((delta < 0).sum()),
                         "leave_one_fold_out_mean_delta": ((delta.sum()-delta)/4).tolist()}
    (PAIRED/"summary.json").write_bytes((json.dumps(summary, indent=2)+"\n").encode())
    print(json.dumps({k: summary[k] for k in ("haswell", "historical")}, indent=2))


if __name__ == "__main__":
    summarize()
