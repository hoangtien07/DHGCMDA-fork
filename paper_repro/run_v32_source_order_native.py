"""Run the locked profiles with regenerated CSV folds, class counts and five-type port."""
import argparse
from contextlib import chdir
import hashlib
import json
from pathlib import Path
from shutil import copyfile
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from check_v32_source_order_loader import write_source_data
from check_v32_source_order_fit import GRAPH_OUT, labels
from check_v20_view_routing import digest, write_json
import prepare_v32 as prep
from score_type_graph import metrics
import run_v20
import v32_runs
import numpy as np
import torch

OUT = prep.HERE / "evidence/v32-source-order-native"
ARCHIVE = prep.HERE / "evidence/cpu-plan"
TARGET = dict(precision=.7915, recall=.9421, f1=.8600)


def read(path):
    return json.loads(path.read_bytes())


def run(scratch, profile, folder, checkpoint=False):
    _, source = labels()
    counts = np.bincount(source.ravel())[1:].tolist()
    audit = read(GRAPH_OUT / "native-loader.json")
    weights = audit["port_class_weights_if_regenerated"]["source"]
    assert weights["counts"] == counts
    data = scratch / "data"
    standard = data / "standard"
    standard.mkdir(parents=True)
    write_source_data(standard)
    port = scratch / "port"
    copyfile(prep.HERE / "release_manifest.json", scratch / "release_manifest.json")
    with patch.object(prep, "HERE", scratch), patch.object(prep, "PORT", port):
        hashes = prep.materialize_port(counts)
    manifest = read(prep.DATA / "manifest.json")
    changed = [name for name, h in hashes.items() if manifest["code_sha256"][name] != h]
    assert set(changed) == {"main_experiments_hetero1.py","param.py","hetero_model.py"}
    manifest["code_sha256"] = hashes
    manifest["data"]["collapsed_counts"] = counts
    files = manifest["data"]["variants"]["standard"]
    for name in files:
        h = prep.sha(standard / prep.DATASET / name)
        if name == prep.ASSOCIATIONS:
            assert h != files[name]
            files[name] = h
        else:
            assert h == files[name]
    write_json(data / "manifest.json", manifest)
    original_config = read(ARCHIVE / f"v32-{profile}-1234-cpu/config.json")
    expected_weights = np.array(weights["normalized"], dtype=np.float32)
    rows = []
    train = run_v20.train_full_fold

    class Decided(Exception):
        pass

    def checked_train(trainer, model, fold, opt, args):
        import main_experiments_hetero1 as author
        number = len(rows) + 1
        config = read(Path.cwd() / "config.json")
        assert all(config[k] == original_config[k] for k in ("release","exist_weight","type_weight","python","torch","pyg","numpy"))
        assert config["args"] == {**original_config["args"], "data_path": str(standard), "class_weights": args.class_weights}
        assert config["input_manifest"]["lock_sha256"] == original_config["input_manifest"]["lock_sha256"]
        inverse = 1 / np.asarray(counts, dtype=float)
        np.testing.assert_allclose(args.class_weights, inverse / inverse.mean(), atol=1e-14, rtol=0)
        assert isinstance(opt, torch.optim.AdamW) and not opt.state
        assert Path(author.__file__).resolve().parent == port
        np.testing.assert_array_equal(fold[4], source)
        np.testing.assert_array_equal(fold[5], source)
        expect = audit["folds"][number-1]["positive_ids"]
        for split, idx in (("fit", 2), ("test", 3)):
            assert digest(fold[idx][0]) == expect[split]["source_sha256"]
        state = {k:digest(v.detach()) for k,v in model.state_dict().items()}
        baseline = read(prep.HERE / f"evidence/type-graph/fold{number}-A.json")
        diff = [k for k,v in state.items() if v != baseline["initial_state"][k]]
        if number == 1:
            assert diff == ["type_distribution"]
        np.testing.assert_array_equal(model.type_distribution.numpy(), np.array(counts, dtype=np.float32)/sum(counts))
        native_loss = author.SimplifiedMultiTypeAssociationLoss._compute_type_loss
        calls = 0
        def loss(self, indices, scores, matrix):
            nonlocal calls
            if calls == 0:
                np.testing.assert_allclose(self.class_weights.numpy(), expected_weights, atol=2e-7, rtol=0)
                assert (self.exist_weight, self.type_weight) == (config["exist_weight"], config["type_weight"])
            assert torch.equal(indices, fold[2][0]) and torch.equal(matrix, fold[4])
            calls += 1
            return native_loss(self, indices, scores, matrix)
        with patch.object(author.SimplifiedMultiTypeAssociationLoss, "_compute_type_loss", loss):
            if checkpoint:
                from probe_type_graph import checkpoint_trainer
                signature = json.dumps([profile, hashes, config["input_manifest"], state, expect, digest(torch.get_rng_state())], sort_keys=True)
                key = hashlib.sha256(signature.encode()).hexdigest()[:24]
                path = prep.HERE / "runs" / f"source-order-{profile}-fold{number}-{key}.pt"
                resume, start = checkpoint_trainer(trainer, path, model, opt, fold[4])
                updates = []
                handle = opt.register_step_post_hook(lambda *_: updates.append(None))
                try:
                    predictions = resume(model, fold, opt, args)
                finally:
                    handle.remove()
                assert len(updates) == calls
                steps = start + len(updates)
                calls += start
            else:
                predictions, steps = train(trainer, model, fold, opt, args)
        assert calls == steps == 650
        y, yn, scores, neg = [t.detach().numpy() for t in predictions]
        test = fold[3][0].numpy()
        np.testing.assert_array_equal(y, source[tuple(test.T)])
        assert not yn.any() and np.isfinite(neg).all() and scores.shape == (1571, 6)
        measured = metrics(y, scores)
        check = v32_runs.top1_five_types(y, scores)
        np.testing.assert_allclose([measured[k] for k in TARGET], [check["top1_"+k] for k in TARGET], atol=1e-15, rtol=0)
        temporary = folder / f"fold{number}.tmp.npz"
        np.savez_compressed(temporary, fit_pos=fold[2][0], test_pos=test, test_neg=fold[3][1],
                            truth_pos=y, truth_neg=yn, score_pos=scores, score_neg=neg)
        archive = folder / f"fold{number}.npz"
        temporary.replace(archive)
        rows.append(dict(fold=number, steps=steps, metrics=measured, prediction_sha256=prep.sha(archive),
                         initial_state_differences_vs_K_star=diff, test_ids_sha256=digest(test)))
        bounds = {k:[sum(r["metrics"][k] for r in rows)/5,
                     (sum(r["metrics"][k] for r in rows)+5-number)/5] for k in TARGET}
        excluded = [k for k,(lo,hi) in bounds.items() if hi < TARGET[k]-.10005 or lo > TARGET[k]+.10005]
        result = dict(seed=args.seed, source_triplets_sha256=manifest["data"]["source_sha256"]["triplets.csv"],
                      association_csv_sha256=files[prep.ASSOCIATIONS], generated_code_sha256={k:hashes[k] for k in changed},
                      input_manifest=config["input_manifest"], effective_weights=expected_weights.tolist(),
                      class_counts=counts, remaining=5-number, folds=rows, five_fold_bounds=bounds, excluded=excluded)
        write_json(folder / "summary.tmp", result)
        (folder / "summary.tmp").replace(folder / "summary.json")
        if excluded or number == 5:
            raise Decided
        return predictions, steps

    folder.mkdir(parents=True, exist_ok=True)
    sys.argv = ["run_v20.py","v32","--profile",profile,"--seed","1234","--device","cpu"]
    with chdir(scratch), patch.object(run_v20, "RUNS", scratch), patch.object(run_v20, "train_full_fold", checked_train), patch.multiple(
            v32_runs, PORT=port, DATA=data, RUNS=ARCHIVE):
        try:
            run_v20.main()
        except Decided:
            return
    raise RuntimeError("Training returned without a five-fold decision")


def compare(folder, profile):
    from itertools import permutations
    from check_r4_scalar_choices import enumerate_choices

    summary = read(folder / "summary.json")
    assert summary["input_manifest"]["profile"] == profile
    graph_run = read(GRAPH_OUT / "summary.json")
    audit = read(GRAPH_OUT / "native-loader.json")
    tensor_path = prep.ROOT / prep.DATASET / "Y_multilabel.npy"
    assert prep.sha(tensor_path) == read(prep.DATA / "manifest.json")["data"]["source_sha256"][tensor_path.name]
    channels = [prep.SOURCE_TYPES.index(name) for name in prep.RELEASE_TYPES]
    tensor = np.load(tensor_path)[:, :, channels].astype(bool)
    _, source = labels()
    orders = np.array(list(permutations(range(5))))
    report, seen = [], set()
    for row in summary["folds"]:
        number = row["fold"]
        path = folder / f"fold{number}.npz"
        assert prep.sha(path) == row["prediction_sha256"]
        with np.load(path) as data:
            ids, scores = data["test_pos"], data["score_pos"]
            flat = np.ravel_multi_index(ids.T, source.shape)
            assert len(np.unique(flat)) == len(flat) and seen.isdisjoint(flat)
            seen.update(flat)
            assert not np.intersect1d(flat, np.ravel_multi_index(data["fit_pos"].T, source.shape)).size
            y = source[tuple(ids.T)]
            np.testing.assert_array_equal(data["truth_pos"], y)
            assert row["metrics"] == metrics(y, scores)
        truth = tensor[tuple(ids.T)]
        pred = scores[:, 1:].argmax(1)
        hit = truth[np.arange(len(y)), pred]
        _, oracle = enumerate_choices(truth, pred, orders)
        order = orders[oracle.argmax()]
        best_y = 1 + np.where(hit, pred, order[truth[:, order].argmax(1)])
        best = metrics(best_y, scores)
        assert best["recall"] == oracle.max() and best["precision"] == hit.mean()
        entry = dict(fold=number, favorable_scalar=best, priority_for_misses=(order+1).tolist())
        if profile == "K_star" and number <= len(graph_run["paired_source_truth"]):
            control = GRAPH_OUT / path.name
            assert prep.sha(control) == read(control.with_suffix(".json"))["prediction_file_sha256"]
            with np.load(control) as old:
                old_ids = np.ravel_multi_index(old["test_pos"].T, source.shape)
                common, a, b = np.intersect1d(old_ids, flat, return_indices=True)
                assert len(common) == audit["folds"][number-1]["positive_ids"]["test"]["common"]
                assert not np.intersect1d(common, np.ravel_multi_index(old["fit_pos"].T, source.shape)).size
                old_scores = old["score_pos"][a]
            np.testing.assert_array_equal(y[b], source.ravel()[common])
            before, after = old_scores[:, 1:].argmax(1)+1, pred[b]+1
            entry["shared_test"] = dict(fixed=metrics(y[b],old_scores), regenerated=metrics(y[b],scores[b]),
                                        gained=int(((before!=y[b]) & (after==y[b])).sum()),
                                        lost=int(((before==y[b]) & (after!=y[b])).sum()))
        if profile == "T_star" and (OUT / path.name).is_file():
            with np.load(OUT / path.name) as k, np.load(path) as t:
                for key in ("fit_pos", "test_pos", "test_neg", "truth_pos", "truth_neg"):
                    np.testing.assert_array_equal(k[key], t[key])
                before = k["score_pos"][:,1:].argmax(1)+1
                after = pred+1
                # Give each ID the better of its two observed Top-1 predictions.
                choose_k = (before == y) & (after != y)
                best_endpoint = np.where(choose_k[:, None], k["score_pos"], t["score_pos"])
                entry["paired_K_to_T"] = dict(changed=int((before!=after).sum()),
                        gained=int(((before!=y) & (after==y)).sum()), lost=int(choose_k.sum()),
                        both_wrong=int(((before!=y) & (after!=y)).sum()), best_endpoint=metrics(y,best_endpoint))
        report.append(entry)
    cap = {k: (summary["remaining"] + sum(e["favorable_scalar"][k] for e in report))/5 for k in TARGET}
    result = dict(folds=report, perfect_remaining_upper_with_favorable_scalar=cap)
    paired = [e["paired_K_to_T"] for e in report if "paired_K_to_T" in e]
    if paired:
        result["perfect_remaining_upper_select_K_or_T_per_ID"] = {
            k: (5-len(paired) + sum(e["best_endpoint"][k] for e in paired))/5 for k in TARGET}
    write_json(folder / "comparison.json", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("K_star", "T_star"), default="K_star")
    parser.add_argument("--score-only", action="store_true")
    parser.add_argument("--checkpoint", action="store_true", help="Save or resume at 50-step boundaries")
    args = parser.parse_args()
    folder = OUT if args.profile == "K_star" else OUT / args.profile
    if not args.score_only:
        with TemporaryDirectory(dir=prep.HERE / "runs") as tmp:
            run(Path(tmp), args.profile, folder, args.checkpoint)
    compare(folder, args.profile)
