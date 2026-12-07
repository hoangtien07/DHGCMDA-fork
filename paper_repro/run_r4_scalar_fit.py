"""Paired R4 CV-type experiment changing only the training target representation."""
import argparse
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch

from check_r4_negative_population import ROOT
from check_r4_top1_units import measure
from research_score import HERE, digest, mean, read_json, write_json

sys.path.insert(0, str(ROOT / "code"))
import faithful_r4 as r4

OUT = HERE / "evidence/r4-scalar-fit"
DATA = ROOT / "data/v3.2_ref_MDAv3.2-3.npz"
CONFIG = ROOT / "results_r4/v3.2_ref_MDAv3.2-3_type_none_s1234.json"


def train(path, data, split, args, index, signature):
    r4.seed_all(args.seed + index)
    val = data["Y"][tuple(split["val"].T)]
    test = data["Y"][tuple(split["test"].T)]
    assert len(val) != len(test)
    original = r4.top1
    validation, scores = [], []

    def capture(y, points):
        result = original(y, points)
        if len(y) == len(val):
            np.testing.assert_array_equal(y, val)
            validation.append(result["top1_f1"])
        else:
            np.testing.assert_array_equal(y, test)
            scores.append(points.copy())
        return result

    with patch.object(r4, "top1", capture):
        run = r4.run_fold(data, split, args, torch.device("cpu"), print)
    assert len(scores) == 1 and run["best_epoch"] == (np.argmax(validation) + 1) * args.eval_every
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **split, truth=test, scores=scores[0], validation=validation,
                        epoch=run["best_epoch"], signature=signature)
    os.replace(tmp, path)


def main(score_only):
    args = SimpleNamespace(**read_json(CONFIG)["args"])
    assert args.seed == 1234 and args.protocol == "type" and not args.diag_leak and args.threads == 1
    torch.set_num_threads(args.threads)
    with np.load(DATA) as source:
        assert source["type_names"].tolist() == ["genetics", "epigenetics", "circulation", "target", "tissue"]
        data = {k: source[k] for k in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
    full = data["Y"]
    priority = np.array([4, 0, 3, 1, 2])
    present = full.any(axis=2)
    scalar = np.zeros_like(full)
    m, d = np.where(present)
    scalar[m, d, priority[full[m, d][:, priority].argmax(axis=1)]] = 1
    assert np.all(scalar <= full) and np.array_equal(scalar.sum(axis=2), present)
    splits = r4.make_splits(full, args, np.random.default_rng(args.seed))
    hashes = {p.name: digest(p) for p in [DATA, CONFIG, Path(r4.__file__), OUT / "protocol.md", Path(__file__)]}
    rows = []
    for i, split in enumerate(splits):
        fit = tuple(split["train"].T)
        control = scalar.copy()
        control[fit] = full[fit]
        row = dict(fold=i, fit_type_counts={}, arms={})
        calls = {}
        for name, y in (("multi_fit", control), ("scalar_fit", scalar)):
            signature = json.dumps([name, i, hashes], sort_keys=True)
            path = OUT / f"fold{i}-{name}.npz"
            if not path.exists() and not score_only:
                print(f"Fold {i} {name}", flush=True)
                train(path, dict(data, Y=y), split, args, i, signature)
            row["fit_type_counts"][name] = y[fit].astype(int).sum(axis=0).tolist()
            with np.load(path) as a:
                saved_arm, saved_fold, producer = json.loads(str(a["signature"]))
                # The first four archives predate a JSON boolean conversion in reporting.
                runner = producer.pop(Path(__file__).name)
                assert runner in (hashes[Path(__file__).name], "209bc07d85747de3c6d5c3a4210bcbfeaed7376b6ca3e7b41d4a90726581d6c3")
                assert (saved_arm, saved_fold) == (name, i)
                assert producer == {k: v for k, v in hashes.items() if k != Path(__file__).name}
                for key, ids in split.items():
                    np.testing.assert_array_equal(a[key], ids)
                truth = scalar[tuple(split["test"].T)].astype(bool)
                np.testing.assert_array_equal(truth, a["truth"])
                p = a["scores"]
                assert p.shape == truth.shape and np.isfinite(p).all()
                np.testing.assert_allclose(p.sum(axis=1), 1., atol=1e-6, rtol=0)
                calls[name] = p.argmax(axis=1)
                epoch = int(a["epoch"])
                assert epoch == (a["validation"].argmax() + 1) * args.eval_every
                row["arms"][name] = dict(epoch=epoch, **measure(truth, calls[name]))
        row["changed_top1"] = int((calls["multi_fit"] != calls["scalar_fit"]).sum())
        rows.append(row)
        upper = (sum(r["arms"]["scalar_fit"]["metrics"]["macro_r"] for r in rows) + 5 - len(rows)) / 5
        if upper < .84205:
            break
    report = dict(folds=rows, five_fold_recall_upper=float(upper), ruled_out=bool(upper < .84205),
                  completed_means={n: mean([r["arms"][n]["metrics"] for r in rows]) for n in calls})
    write_json(OUT / "results.json", report)
    print(json.dumps(report["completed_means"]), upper)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score-only", action="store_true")
    main(parser.parse_args().score_only)
