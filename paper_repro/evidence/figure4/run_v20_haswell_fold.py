"""Run one missing pair-CV arm with the configuration already used on fold zero."""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_info

from check_v20_direct_hgt import DEST, HISTORY, trainer


PAIRED = DEST.parent / "haswell-paired"


def run(fold_id, mode):
    reference = json.loads((DEST / f"haswell-{mode}.json").read_bytes())
    cfg = SimpleNamespace(**reference["args"])
    assert cfg.ablation == mode and cfg.only_fold == 0 and cfg.threads == 1
    libs = [lib for lib in threadpool_info() if lib["internal_api"] == "openblas"]
    assert libs and all((lib["architecture"], lib["num_threads"]) == ("Haswell", 1) for lib in libs)
    cfg.only_fold = fold_id
    torch.set_num_threads(cfg.threads)
    trainer.seed_all(cfg.seed)
    with np.load(HISTORY / "data/v2.0.npz", allow_pickle=True) as z:
        data = dict(z)
    fold = trainer.make_splits(data["Y"], cfg, np.random.default_rng(cfg.seed))[fold_id]
    trainer.seed_all(cfg.seed + fold_id)
    scorer = trainer.top1
    curve, predictions = [], []

    def record(y, p):
        metrics = scorer(y, p)
        phase = "val" if len(y) == len(fold["val"]) else "test"
        np.testing.assert_array_equal(y, data["Y"][tuple(fold[phase].T)])
        if phase == "val":
            curve.append(metrics["top1_f1"])
        else:
            predictions.append(p.copy())
        return metrics

    with patch.object(trainer, "top1", record):
        result = trainer.run_fold(data, fold, cfg, torch.device("cpu"), lambda line: print(line, flush=True))
    assert len(predictions) == 1 and result["best_epoch"] == (np.argmax(curve)+1)*cfg.eval_every
    assert result["best_val"] == max(curve)
    if fold_id == 0:
        prior = reference["folds"][0]
        for key in ("top1_precision", "top1_recall", "top1_f1", "per_type_recall", "pred_hist", "best_epoch", "best_val"):
            assert result[key] == prior[key], key
    result.update(fold=fold_id, ablation=mode)
    PAIRED.mkdir(exist_ok=True)
    base = PAIRED / f"fold{fold_id}-{mode}"
    np.savez_compressed(base.with_suffix(".npz"), **fold, scores=predictions[0], validation_f1=curve)
    base.with_suffix(".json").write_bytes((json.dumps(result, indent=2)+"\n").encode())
    print(f"fold {fold_id} {mode}: F1={result['top1_f1']:.6f}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fold", type=int, choices=range(5))
    parser.add_argument("mode", choices=("none", "no_hgt"))
    args = parser.parse_args()
    run(args.fold, args.mode)
