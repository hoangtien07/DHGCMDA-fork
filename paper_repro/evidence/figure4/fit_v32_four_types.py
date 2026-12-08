"""Fit four-type R4 on the original seed-1234 partitions, paired with the five-type fit."""
import argparse
import hashlib
import json
import os
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_limits

from check_v32_four_types import scores
from check_harmonic import LABELS, PANEL
from compare_v32_single_view import OUT, R4, r4


def run(fold_index, arm):
    dest = OUT / "four-type-fit"
    dest.mkdir(exist_ok=True)
    data_path = R4 / "data/v3.2_ref_MDAv3.2-3.npz"
    args_path = R4 / "results_r4/v3.2_ref_MDAv3.2-3_type_none_s1234.json"
    expected = json.loads((OUT/"summary.json").read_bytes())["sha256"]
    for path in (data_path, args_path, R4/"code/faithful_r4.py"):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected[path.name]
    a = SimpleNamespace(**json.loads(args_path.read_bytes())["args"])
    a.ablation = arm
    assert a.protocol == "type" and a.seed == 1234 and a.diag_leak == 0
    torch.set_num_threads(a.threads)
    with np.load(data_path) as src:
        data = dict(src)
    full = data["Y"]
    channels = data["type_names"] != "tissue"
    data["Y"] = np.ascontiguousarray(full[:, :, channels])
    data["type_names"] = data["type_names"][channels]
    assert data["type_names"].tolist() == ["genetics", "epigenetics", "circulation", "target"]
    eligible = data["Y"].any(2)
    removed = full.any(2) & ~eligible
    original = r4.make_splits(full, a, np.random.default_rng(a.seed))[fold_index]
    fold = {key: ids[eligible[tuple(ids.T)]] for key, ids in original.items()}
    kept = np.concatenate(list(fold.values()))
    assert len(kept) == 6342 and removed.sum() == 2393
    np.testing.assert_array_equal(np.unique(kept, axis=0), np.argwhere(eligible))
    # In CV-type, run_fold uses this field only to exclude IDs from existence negatives.
    # All five-type positives are in train, val, test or this exclusion set.
    fold["test_neg"] = np.argwhere(removed)
    test = fold["test"]
    truth = data["Y"][tuple(test.T)] > 0
    with np.load(OUT/f"fold{fold_index}-{arm}.npz") as old:
        np.testing.assert_array_equal(original["test"], old["test"])
        mask = old["truth"][:, channels].any(1)
        np.testing.assert_array_equal(test, old["test"][mask])
        np.testing.assert_array_equal(truth, old["truth"][mask][:, channels])
        baseline = old["probabilities"][mask][:, channels].argmax(1)
        baseline_epoch = int(old["epoch"])
    path = dest/f"fold{fold_index}-{arm}.npz"
    if not path.exists():
        measurements = []
        top1 = r4.top1
        def capture(y, p):
            result = top1(y, p)
            measurements.append((y, p, result["top1_f1"]))
            return result
        r4.seed_all(a.seed + fold_index)
        with patch.object(r4, "top1", capture):
            fit = r4.run_fold(data, fold, a, torch.device("cpu"), lambda msg: print(msg, flush=True))
        final_truth, probabilities, final_f1 = measurements.pop()
        np.testing.assert_array_equal(final_truth, truth)
        validation = data["Y"][tuple(fold["val"].T)] > 0
        for y, _, _ in measurements:
            np.testing.assert_array_equal(y, validation)
        val_f1 = [value for _, _, value in measurements]
        assert final_f1 == fit["top1_f1"] and fit["best_epoch"] == (np.argmax(val_f1)+1)*a.eval_every
        temp = path.with_suffix(f".{os.getpid()}.tmp.npz")
        np.savez_compressed(temp, test=test, truth=truth, probabilities=probabilities, train=fold["train"],
                            val=fold["val"], validation_f1=val_f1, epoch=fit["best_epoch"])
        temp.replace(path)
    with np.load(path) as archive:
        for key in ("train","val","test"):
            np.testing.assert_array_equal(archive[key], fold[key])
        np.testing.assert_array_equal(archive["truth"], truth)
        probabilities = archive["probabilities"]
        assert probabilities.shape == truth.shape and np.isfinite(probabilities).all()
        np.testing.assert_allclose(probabilities.sum(1), 1, rtol=0, atol=1e-6)
        epoch = int(archive["epoch"])
        assert epoch == (archive["validation_f1"].argmax()+1)*a.eval_every
        calls = probabilities.argmax(1)
    report = {"fold": fold_index, "arm": arm, "sizes": {k:len(fold[k]) for k in ("train","val","test")},
              "four_type_fit_epoch": epoch, "five_type_fit_epoch": baseline_epoch,
              "test_support": truth.sum(0).tolist(), "four_type_fit": scores(truth, calls),
              "five_type_fit": scores(truth, baseline), "top1_changed": int((baseline != calls).sum()),
              "removed_tissue_only": int(removed.sum())}
    print(json.dumps(report), flush=True)
    path.with_suffix(".json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


def summarize():
    dest = OUT / "four-type-fit"
    reference = json.loads((OUT/"four-type-scoring.json").read_bytes())["runs"]["1234/1234"]["tissue:positive_in_scope"]
    report = {"paper": {}, "arms": {}}
    with np.load(R4/"data/v3.2_ref_MDAv3.2-3.npz") as data:
        assert data["type_names"].tolist()[-1] == "tissue"
        four_types = data["Y"][:, :, :4]
    for index, (arm, label) in enumerate((("none", "DHGCMDA"), ("no_dv", "w/o DV"))):
        report["paper"][arm] = (np.asarray(PANEL["v3.2"][LABELS.index(label)])/10000).tolist()
        ids, labels, new_calls, old_calls = [], [], [], []
        per_fold, prior_calls = [], []
        for f in range(5):
            name = f"fold{f}-{arm}"
            record = json.loads((dest/f"{name}.json").read_bytes())
            with np.load(dest/f"{name}.npz") as z, np.load(OUT/f"{name}.npz") as old:
                mask = old["truth"][:, :4].any(1)
                np.testing.assert_array_equal(z["test"], old["test"][mask])
                np.testing.assert_array_equal(z["truth"], old["truth"][mask, :4])
                ids.append(z["test"])
                labels.append(z["truth"])
                new_calls.append(z["probabilities"].argmax(1))
                old_calls.append(old["probabilities"][mask, :4].argmax(1))
                prior_type = four_types[tuple(z["train"].T)].sum(axis=0).argmax()
                prior_calls.append(np.full(len(z["test"]), prior_type))
            for key, calls in (("four_type_fit", new_calls[-1]), ("five_type_fit", old_calls[-1])):
                for method, values in scores(labels[-1], calls).items():
                    np.testing.assert_allclose(record[key][method], values, rtol=0, atol=1e-14)
            per_fold.append(record)
        pairs, truth = np.concatenate(ids), np.concatenate(labels)
        assert len(pairs) == len(np.unique(pairs, axis=0)) == 6342
        if index == 0:
            prior_folds = [scores(y, c) for y, c in zip(labels, prior_calls, strict=True)]
            report["fit_frequency_control"] = {
                "channels_by_fold": [int(c[0]) for c in prior_calls],
                "fold_mean": {m: np.mean([r[m] for r in prior_folds], axis=0).tolist() for m in prior_folds[0]},
                "pooled": scores(truth, np.concatenate(prior_calls))}
        arm_report = {}
        for key, calls in (("four_type_fit", new_calls), ("five_type_fit", old_calls)):
            pooled = scores(truth, np.concatenate(calls))
            mean = {m: np.mean([r[key][m] for r in per_fold], axis=0).tolist() for m in pooled}
            if key == "five_type_fit":
                for m in mean:
                    np.testing.assert_allclose(mean[m], reference["fold_mean"][m][index], atol=1e-14, rtol=0)
            all_calls = np.concatenate(calls)
            hits = truth[np.arange(len(pairs)), all_calls]
            per_type = np.bincount(all_calls[hits], minlength=truth.shape[1]) / truth.sum(0)
            arm_report[key] = {"fold_mean": mean, "pooled": pooled, "recall_by_type_pooled": per_type.tolist()}
        old_hit = truth[np.arange(len(pairs)), np.concatenate(old_calls)]
        new_hit = truth[np.arange(len(pairs)), np.concatenate(new_calls)]
        arm_report["lost_hits"] = int((old_hit & ~new_hit).sum())
        arm_report["gained_hits"] = int((~old_hit & new_hit).sum())
        report["arms"][arm] = arm_report
    (dest/"summary.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(5))
    parser.add_argument("--arm", choices=("none", "no_dv"))
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        if args.summary and args.fold is None and args.arm is None:
            summarize()
        elif not args.summary and args.fold is not None and args.arm is not None:
            run(args.fold, args.arm)
        else:
            parser.error("Choose --summary or supply both --fold and --arm")
