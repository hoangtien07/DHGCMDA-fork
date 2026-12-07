"""Measure the released C1 model with test pairs removed before inference or training."""
import argparse
from contextlib import chdir
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from check_v20_view_routing import HERE, KEYS, archive_fold, digest, folder, write_json
import numpy as np
import torch

OUT = HERE / "evidence/v20-pair-mask"
RUN = HERE / "runs/cpu/c1-cpu"


def mask_fold(fold):
    m, d = fold[3][0].T
    masked = fold[4].clone()
    assert len(m) == 268 and (masked[m, d] > 0).all()
    masked[m, d] = 0
    assert torch.count_nonzero(masked != fold[4]) == len(m)
    for ids in fold[2]:
        key = tuple(ids.T)
        assert torch.equal(masked[key], fold[4][key])
    return (*fold[:4], masked, *fold[5:])


def verify_graph(graph, matrix):
    for src, dst in (("miRNA", "disease"), ("disease", "miRNA")):
        edge = graph[src, "associates", dst]
        i, j = edge.edge_index if src == "miRNA" else edge.edge_index.flip(0)
        assert len(i) == int(torch.count_nonzero(matrix))
        assert torch.equal(matrix[i, j], edge.edge_attr[:, 0]) and (matrix[i, j] > 0).all()


def masked_inputs(fold, native_inputs, graph):
    import main_experiments_hetero1 as author

    masked = mask_fold(fold)
    def rebuild(matrix):
        views = [torch.cat((matrix, fold[9]), 1), torch.cat((matrix, fold[1]), 1),
                 torch.cat((matrix.T, fold[8]), 1), torch.cat((matrix.T, fold[0]), 1)]
        graphs = [author.constructHW_knn(v.numpy(), [13], False) for v in views]
        return (views[0], views[2], *graphs)
    assert all(torch.equal(x, y) for x, y in zip(rebuild(fold[4]), native_inputs, strict=True))
    verify_graph(graph, fold[4])
    trimmed = graph.clone()
    for src, dst in (("miRNA", "disease"), ("disease", "miRNA")):
        edge = trimmed[src, "associates", dst]
        i, j = edge.edge_index if src == "miRNA" else edge.edge_index.flip(0)
        keep = masked[4][i, j] > 0
        edge.edge_index = edge.edge_index[:, keep]
        edge.edge_attr = edge.edge_attr[keep]
    verify_graph(trimmed, masked[4])
    return masked, rebuild(masked[4]), trimmed


def infer_b(test, model, fold, native_inputs, graph):
    masked, inputs, trimmed = masked_inputs(fold, native_inputs, graph)
    return test(model, masked, *inputs, trimmed)


def save(arm, index, fold, predictions, ref):
    arrays = dict(zip(KEYS, map(np.asarray, (*fold[3], *predictions)), strict=True))
    for key, value in arrays.items():
        assert np.isfinite(value).all() and value.shape == ref[key].shape
        if arm == "A" or not key.startswith("score_"):
            np.testing.assert_array_equal(value, ref[key])
    if arm != "A":
        path = OUT / f"fold-{index}-{arm}.npz"
        np.savez_compressed(path.with_suffix(".tmp.npz"), **arrays)
        path.with_suffix(".tmp.npz").replace(path)


def first_step(train, model, opt, fold, args):
    with torch.random.fork_rng(devices=[]):
        source = model
        model, opt = deepcopy((model, opt))
        model.load_state_dict(source.state_dict())
    seen = {}
    def inspect(_model, inputs):
        verify_graph(inputs[-1], fold[4])
        seen["forward"] = [digest(x) for x in inputs[:-1]]
        seen["edges"] = {str(k): digest(v) for k, v in inputs[-1].edge_index_dict.items()}
    model.register_forward_pre_hook(inspect)
    backward = torch.Tensor.backward
    def loss(value, *a, **kw):
        seen["loss"] = value.item()
        return backward(value, *a, **kw)
    class Done(Exception):
        pass
    def updated(*unused):
        h = hashlib.sha256()
        for param in model.state_dict().values():
            h.update(param.detach().numpy().tobytes())
        seen["updated_model"] = h.hexdigest()
        raise Done
    opt.register_step_post_hook(updated)
    py, npstate = random.getstate(), np.random.get_state()
    try:
        with torch.random.fork_rng(devices=[]), patch.object(torch.Tensor, "backward", loss):
            train(model, fold, opt, deepcopy(args))
    except Done:
        assert set(seen) == {"forward", "edges", "loss", "updated_model"}
        return seen
    finally:
        random.setstate(py)
        np.random.set_state(npstate)
    raise AssertionError("No optimizer update")


def run(target, arm, scratch):
    os.environ["DHGCMDA_RUN_ROOT"] = str(scratch)
    import run_v20
    original = run_v20.train_full_fold
    index = 0
    class Done(Exception):
        pass
    def observe(train, model, fold, opt, args):
        nonlocal index
        import main_experiments_hetero1 as author
        index += 1
        with archive_fold(index) as ref:
            if index < target:
                if index + 1 == target:
                    with np.load(folder(index) / "before-eval.npz") as s:
                        torch.set_rng_state(torch.from_numpy(s["torch"]))
                        np.random.set_state(("MT19937", s["words"], int(s["offset"]), int(s["cached"]), float(s["value"])))
                        random.setstate((int(s["version"]), tuple(map(int, s["py"])), None))
                return tuple(torch.from_numpy(ref[k]) for k in KEYS[2:]), 0
            meta = json.loads((folder(index) / "release.json").read_bytes())
            assert {k: digest(v.detach()) for k, v in model.state_dict().items()} == meta["initial_state"]
            assert digest(torch.get_rng_state()) == meta["torch_rng"] and args.epoch == 650
            assert meta["fold_inputs"] == [[digest(v) for v in x] if isinstance(x, (tuple, list)) else digest(x) for x in fold]
            test = author.test_optimized
            if arm == "C":
                masked = mask_fold(fold)
                # Replace the held-out truth upstream, before separating inputs from scoring targets.
                alternate = fold[5].clone()
                key = tuple(fold[3][0].T)
                alternate[key] = alternate[key] % 4 + 1
                probe = mask_fold((*fold[:4], alternate, alternate, *fold[6:]))
                assert torch.equal(probe[4], masked[4]) and torch.all(probe[5][key] != masked[5][key])
                verification = first_step(train, model, opt, masked, args)
                altered = first_step(train, model, opt, probe, args)
                assert verification == altered, {k: (v, altered[k]) for k, v in verification.items() if v != altered[k]}
                assert digest(torch.get_rng_state()) == meta["torch_rng"]
                write_json(OUT / f"fold-{index}-guard.json", verification)
                print("Held-out truth substitution passed before full training.", flush=True)
                def masked_test(model, data, *inputs):
                    verify_graph(inputs[-1], masked[4])
                    return test(model, data, *inputs)
                with patch.object(author, "test_optimized", masked_test):
                    preds, steps = original(train, model, masked, opt, args)
                assert steps == 650
                save("C", index, fold, preds, ref)
            else:
                def masked_test(model, data, *inputs):
                    save("A", index, fold, test(model, data, *inputs), ref)
                    # The archived folds contain scores; keep replayed release weights for later checks.
                    path = RUN / f"fold{index}-final-eval.pt"
                    torch.save((model, data, inputs[:-1], inputs[-1]), path.with_suffix(".tmp.pt"))
                    path.with_suffix(".tmp.pt").replace(path)
                    return infer_b(test, model, fold, inputs[:-1], inputs[-1])
                with patch.object(author, "test_optimized", masked_test):
                    preds, steps = original(train, model, fold, opt, args)
                assert steps == 650
                save("B", index, fold, preds, ref)
        raise Done
    sys.argv = ["run_v20.py", "c1", "--device", "cpu"]
    with chdir(scratch), patch.object(run_v20, "train_full_fold", observe):
        try:
            run_v20.main()
        except Done:
            return
    raise AssertionError("Expected C1 fold not visited")


def summarize(nfolds):
    from calibration import TABLE3
    target = np.array([TABLE3[f"top1_{k}"] for k in ("precision", "recall", "f1")])
    rows, ids = [], set()
    for index in range(1, nfolds + 1):
        row = {}
        with archive_fold(index) as ref:
            y = ref["truth_pos"].astype(int)
            support = np.bincount(y, minlength=5)[1:]
            keys = set(map(tuple, ref["test_pos"]))
            assert len(keys) == 268 and keys.isdisjoint(ids)
            ids.update(keys)
            row["support"] = support.tolist()
            predictions = {"A": ref["score_pos"][:, 1:].argmax(1) + 1}
            for arm in ("B", "C"):
                with np.load(OUT / f"fold-{index}-{arm}.npz") as saved:
                    for key in KEYS[:4]:
                        np.testing.assert_array_equal(saved[key], ref[key])
                    predictions[arm] = saved["score_pos"][:, 1:].argmax(1) + 1
        for arm, pred in predictions.items():
            cm = np.zeros((4, 4), dtype=int)
            np.add.at(cm, (y - 1, pred - 1), 1)
            recall = cm.diagonal() / support
            p, r = np.mean(y == pred), recall.mean()
            f1 = 2*p*r/(p+r) if p+r else 0.
            row[arm] = dict(confusion=cm.tolist(), recall_by_class=recall.tolist(),
                            precision=p, recall=r, f1=f1, in_tolerance=(abs([p,r,f1]-target) <= 0.1).tolist())
        for left, right in (("A","B"), ("A","C"), ("B","C")):
            a, b = predictions[left], predictions[right]
            row[left+right] = dict(changed=int((a != b).sum()), gained=int(((a != y) & (b == y)).sum()),
                                   lost=int(((a == y) & (b != y)).sum()))
        rows.append(row)
    first = rows[0]
    expand = (first["A"]["in_tolerance"] != first["C"]["in_tolerance"]
              or abs(first["C"]["recall"] - first["A"]["recall"]) >= 0.05)
    means = {arm: {metric: np.mean([row[arm][metric] for row in rows])
                   for metric in ("precision","recall","f1")} for arm in ("A","B","C")}
    return dict(fold1_expand=expand, unique_ids=len(ids), folds=rows, means=means)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=["B", "C", "summary"])
    parser.add_argument("--fold", type=int, choices=range(1, 6), default=1)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    if args.arm == "summary":
        write_json(OUT / f"summary-{args.fold}.json", summarize(args.fold))
    elif args.arm == "B" and (RUN / f"fold{args.fold}-final-eval.pt").exists():
        torch.set_num_threads(2)
        torch.set_num_interop_threads(1)
        sys.path.insert(0, str(HERE / "release"))
        from main_experiments_hetero1 import test_optimized
        path = RUN / f"fold{args.fold}-final-eval.pt"
        model, data, inputs, graph = torch.load(path, map_location="cpu", weights_only=False)
        with archive_fold(args.fold) as ref:
            save("A", args.fold, data, test_optimized(model, data, *inputs, graph), ref)
            save("B", args.fold, data, infer_b(test_optimized, model, data, inputs, graph), ref)
    else:
        with TemporaryDirectory(prefix="dhg-c1-mask-") as tmp:
            run(args.fold, args.arm, Path(tmp))
