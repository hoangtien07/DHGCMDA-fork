"""Replay the pinned four-type release on the filtered SPLD v3.2 axes."""

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

import numpy as np
import torch

from prepare_v32 import ASSOCIATIONS, DATA, DATASET, HERE, RELEASE, gip, sha
from run_v20 import train_full_fold, write_json

SOURCE = DATA / "standard" / DATASET
PROFILE = HERE / "evidence/cpu-plan/c1-cpu/config.json"
OUT = HERE / "evidence/table3-v32/scalar-four"
sys.path.insert(0, str(RELEASE))
import main_experiments_hetero1 as author
import prepareData


def score(ids, truth, scores, labels):
    np.testing.assert_array_equal(truth, labels[tuple(ids.T)])
    assert len(np.unique(ids, axis=0)) == len(ids) == 1141
    assert scores.shape == (len(ids), 5) and np.isfinite(scores).all()
    pred = scores[:, 1:].argmax(axis=1)
    matrix = np.zeros((4, 4), dtype=int)
    np.add.at(matrix, (truth.astype(int) - 1, pred), 1)
    tp = matrix.diagonal()
    precision = float(tp.sum() / len(ids))
    recall = float((tp / matrix.sum(axis=1)).mean())
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.
    return dict(top1_precision=precision, top1_recall=recall, top1_f1=f1), matrix.tolist()


def main(*, fold_limit=5, dataset_action=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--replay-saved", action="store_true",
                      help="Rebuild the release RNG stream and require bitwise agreement with saved folds")
    parser.add_argument("--out", type=Path, default=OUT)
    options = parser.parse_args()
    out = options.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    existing = list(out.glob("fold*.npz"))
    if existing and not (options.verify or options.replay_saved):
        raise FileExistsError("Use --verify, --replay-saved, or a fresh --out")
    manifest = json.loads((HERE / "release_manifest.json").read_text())
    for item in manifest["files"]:
        assert sha(RELEASE / item["path"]) == item["sha256"]
    standard = json.loads((DATA / "manifest.json").read_text())["data"]["variants"]["standard"]
    for name, digest in standard.items():
        assert sha(SOURCE / name) == digest
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    assert author.TORCH_GEOMETRIC_AVAILABLE and author.device.type == "cpu"
    rows = np.loadtxt(SOURCE / ASSOCIATIONS, delimiter=",", dtype=int)
    four = rows[rows[:, 2] <= 4]
    labels = np.zeros((411, 271), dtype=int)
    np.maximum.at(labels, tuple((four[:, :2] - 1).T), four[:, 2])
    assert np.bincount(labels.ravel())[1:].tolist() == [1505, 184, 3498, 1155]
    args = SimpleNamespace(**json.loads(PROFILE.read_text())["args"])
    args.mi_num, args.dis_num = labels.shape
    assert (args.validation, args.epoch, args.seed) == (5, 650, 1234)
    assert 1 <= fold_limit <= args.validation
    results = []
    train = author.train_epoch_optimized
    evaluate = author.evaluate_optimized_with_comprehensive_metrics
    read_csv = prepareData.read_association_csv

    def cropped(path):
        matrix = read_csv(path)[:args.mi_num, :args.dis_num].contiguous()
        np.testing.assert_array_equal(matrix.numpy(), labels)
        return matrix

    def capture(model, data, optimizer, args):
        predictions, steps = train_full_fold(train, model, data, optimizer, args)
        ids = data[3][0].numpy()
        np.testing.assert_array_equal(data[4].numpy(), labels)
        path = out / f"fold{len(results)+1}.npz"
        arrays = dict(ids=ids, truth=predictions[0].numpy(), scores=predictions[2].numpy(),
                      optimizer_steps=steps)
        if path.exists():
            assert options.replay_saved
            with np.load(path) as saved:
                for key, value in arrays.items():
                    assert saved[key].dtype == np.asarray(value).dtype
                    assert saved[key].shape == np.asarray(value).shape
                    assert saved[key].tobytes() == np.asarray(value).tobytes(), f"Replay differs: {path.name}/{key}"
            print(f"Replayed {path.name} exactly; preserving original file", flush=True)
        else:
            temp = path.with_suffix(".tmp")
            with temp.open("wb") as stream:
                np.savez_compressed(stream, **arrays)
            temp.replace(path)
        return predictions

    def record(fold, ids, native):
        path = out / f"fold{fold}.npz"
        with np.load(path) as saved:
            np.testing.assert_array_equal(saved["ids"], ids)
            assert int(saved["optimizer_steps"]) == args.epoch
            metrics, confusion = score(ids, saved["truth"], saved["scores"], labels)
        for key, value in metrics.items():
            np.testing.assert_allclose(value, native[key], rtol=0, atol=1e-12)
        results.append(dict(fold=fold, metrics=metrics, confusion=confusion, sha256=sha(path)))
        bound = (sum(row["metrics"]["top1_recall"] for row in results) + args.validation-fold) / args.validation
        summary = dict(release=manifest["commit"], profile_sha256=sha(PROFILE), folds=results,
                       recall_upper=bound, recall_minimum=0.8421, stop=bound < 0.8421)
        if fold_limit < args.validation:
            summary["pilot_fold_limit"] = fold_limit
        return summary

    class RecallBoundReached(Exception):
        pass

    def save_summary(summary):
        write_json(out / "results.tmp", summary)
        (out / "results.tmp").replace(out / "results.json")

    def evaluate_and_save(*predictions):
        evaluation = evaluate(*predictions)
        fold = len(results) + 1
        summary = record(fold, test_ids[fold-1], evaluation[2])
        if fold >= len(existing):
            save_summary(summary)
        if summary["stop"] or fold == fold_limit:
            raise RecallBoundReached
        return evaluation

    initial_dir = Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            args.data_path = tmp
            folder = Path(tmp) / args.dataset
            folder.mkdir()
            for name in ("M_FSM.txt", "D_SSM1.txt", "D_SSM2.txt"):
                shutil.copyfile(SOURCE / name, folder / name)
            np.savetxt(folder / ASSOCIATIONS, four, delimiter=",", fmt="%d")
            np.savetxt(folder / "M_GSM.txt", gip((labels > 0).astype(float)), fmt="%.17g")
            with patch.object(prepareData, "read_association_csv", cropped):
                dataset = author.prepare_data(args)
            test_ids = [fold["test"][0].numpy() for fold in dataset["md"]]
            assert len(np.unique(np.concatenate(test_ids), axis=0)) == 5705
            for split, ids in zip(dataset["md"], test_ids):
                fit = split["train"][0].numpy()
                assert len(np.unique(np.concatenate([fit, ids]), axis=0)) == 5705
                assert np.all(labels[tuple(ids.T)] > 0)
            if dataset_action is not None:
                dataset_action(args,dataset)
                return
            if options.verify:
                expected = json.loads((out / "results.json").read_text())
                for fold, row in enumerate(expected["folds"], start=1):
                    summary = record(fold, test_ids[fold-1], row["metrics"])
                    if summary["stop"]:
                        break
                assert summary == expected and (summary["stop"] or len(results) == fold_limit)
                print("Verified split IDs, score files, confusion counts and recall bound", flush=True)
                return
            if existing and options.replay_saved:
                for fold in range(1, len(existing)+1):
                    with np.load(out / f"fold{fold}.npz") as saved:
                        native = author.Metric_fun().compute_top1_metrics(saved["truth"], saved["scores"])
                        assert native["total_predictions"] == len(saved["ids"])
                    summary = record(fold, test_ids[fold-1], native)
                save_summary(summary)
                if summary["stop"] or len(results) == fold_limit:
                    return
                results.clear()
            with (patch.object(author, "prepare_data", return_value=dataset),
                  patch.object(author, "train_epoch_optimized", capture),
                  patch.object(author, "evaluate_optimized_with_comprehensive_metrics", evaluate_and_save)):
                try:
                    author.main_optimized(args)
                except RecallBoundReached:
                    pass
        finally:
            os.chdir(initial_dir)


if __name__ == "__main__":
    main()
