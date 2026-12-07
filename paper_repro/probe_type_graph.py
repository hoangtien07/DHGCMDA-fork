"""Intervene on graph inputs while preserving the IDs and labels actually used by type loss."""
import argparse
import inspect
import hashlib
import json
import os
from pathlib import Path
import random
from tempfile import TemporaryDirectory
from unittest.mock import patch
from contextlib import chdir
import sys

from replay_v32_locked_fold import HERE, run
import numpy as np
import torch

OUT = HERE / "evidence/type-graph"
CACHE = HERE / "runs/type-graph"

def checkpoint_trainer(trainer, path, model, optimizer, matrix):
    """Resume the pinned epoch loop after its scheduler and graph refresh have completed."""
    source = inspect.getsource(trainer)
    identity = (hashlib.sha256(source.encode()).hexdigest(), hashlib.sha256(matrix.numpy().tobytes()).hexdigest())
    previous = torch.load(path, weights_only=False, map_location="cpu") if path.exists() else None
    start = 0 if previous is None else previous["epoch"]
    def restore(graph, mi, dis):
        if previous is None:
            return graph, mi, dis
        assert previous["identity"] == identity
        model.load_state_dict(previous["model"])
        optimizer.load_state_dict(previous["optimizer"])
        if previous["scheduler"] is not None:
            optimizer.scheduler.load_state_dict(previous["scheduler"])
        torch.set_rng_state(previous["torch"])
        np.random.set_state(previous["numpy"])
        random.setstate(previous["python"])
        print(f"Restored completed epoch {start}", flush=True)
        return previous["graph"], previous["mi"], previous["dis"]

    def save(epoch, graph, mi, dis):
        if epoch % 50:
            return
        state = dict(epoch=epoch, identity=identity, model=model.state_dict(), optimizer=optimizer.state_dict(),
                     scheduler=optimizer.scheduler.state_dict() if getattr(optimizer,"scheduler",None) else None,
                     torch=torch.get_rng_state(), numpy=np.random.get_state(), python=random.getstate(),
                     graph=graph.clone().detach(), mi=mi.detach() if mi is not None else None,
                     dis=dis.detach() if dis is not None else None)
        temporary = path.with_suffix(".tmp.pt")
        torch.save(state, temporary)
        temporary.replace(path)
    loop = "    for epoch in range(1, args.epoch + 1):"
    end = "            optim.scheduler.step()"
    assert source.count(loop) == source.count(end) == 1
    source = source.replace(loop, "    hetero_data, last_mi_sim_recon, last_dis_sim_recon = restore(hetero_data, last_mi_sim_recon, last_dis_sim_recon)\n    for epoch in range(start + 1, args.epoch + 1):")
    source = source.replace(end, end + "\n        save(epoch, hetero_data, last_mi_sim_recon, last_dis_sim_recon)")
    namespace = dict(trainer.__globals__, restore=restore, start=start, save=save)
    exec(compile(source, inspect.getfile(trainer), "exec"), namespace)
    return namespace[trainer.__name__], start

def recode(matrix):
    # Recode the graph only after selecting the original scalar training target.
    from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES
    mapping = ([0, 1, 2, 4, 3] if matrix.max() == 4 else
               [0] + [SOURCE_TYPES.index(kind) + 1 for kind in RELEASE_TYPES])
    assert sorted(mapping) == list(range(len(mapping)))
    return torch.tensor(mapping, dtype=matrix.dtype)[matrix.long()]


def edit_matrix(matrix, ids, arm, seed=1234):
    if arm == "A":
        return matrix
    edited = matrix.clone()
    key = tuple(ids.T)
    values = matrix[key]
    assert torch.all(values > 0)
    if arm == "B":
        edited[key] = values[np.random.default_rng(seed).permutation(len(ids))]
        assert torch.equal(edited > 0, matrix > 0)
        assert torch.equal(edited[key].sort().values, values.sort().values)
    elif arm == "C":
        edited[key] = 0
    else:
        raise ValueError(arm)
    changed = edited != matrix
    assert changed.any() and changed.sum() == changed[key].sum()
    return edited


def capture(arm, number, v20=False):
    with TemporaryDirectory(prefix="dhg-type-graph-") as tmp:
        os.environ["DHGCMDA_RUN_ROOT"] = tmp
        import run_v20
        full_fold = run_v20.train_full_fold

        def train(trainer, model, fold, opt, args):
            import main_experiments_hetero1 as author
            fit, test = fold[2][0], fold[3][0]
            assert len(set(map(tuple, fit.tolist()))) == len(fit)
            assert len(set(map(tuple, test.tolist()))) == len(test)
            assert set(map(tuple, fit.tolist())).isdisjoint(map(tuple, test.tolist()))
            matrix = recode(fold[4]) if arm == "recode" else edit_matrix(fold[4], test, arm)
            data = (*fold[:4], matrix, *fold[5:])
            key = tuple(fit.T)
            y = fold[5][key]
            assert torch.equal(fold[4][key], y) and torch.all((y >= 1) & (y <= (4 if v20 else 5)))
            if arm == "recode":
                assert torch.equal(matrix > 0, fold[4] > 0)
            else:
                for indices in fold[2]:
                    assert torch.equal(matrix[tuple(indices.T)], fold[4][tuple(indices.T)])
            calls = 0
            loss = author.SimplifiedMultiTypeAssociationLoss._compute_type_loss
            def check_loss(self, ids, pred, targets):
                nonlocal calls
                valid = self._process_indices(ids, *targets.shape)
                if arm == "recode":
                    targets = fold[5]
                assert torch.equal(valid, fit) and torch.equal(targets[key], y)
                calls += 1
                return loss(self, ids, pred, targets)

            native = author.test_optimized
            def score(model, data, *inputs):
                from check_c1_pair_mask import verify_graph
                assert torch.equal(inputs[0][:, :matrix.shape[1]], matrix)
                assert torch.equal(inputs[1][:, :matrix.shape[0]], matrix.T)
                verify_graph(inputs[-1], matrix)
                outputs = native(model, data, *inputs)
                # Change only the rows retrieved from the same final model.
                fit_data = (*data[:3], (fit, data[3][1][:0]), *data[4:])
                numpy_state, py_state = np.random.get_state(), random.getstate()
                try:
                    with torch.random.fork_rng(devices=[]):
                        fit_y, _, fit_score, _ = native(model, fit_data, *inputs)
                finally:
                    np.random.set_state(numpy_state)
                    random.setstate(py_state)
                assert torch.equal(fit_y, y)
                file = OUT / (("v20-" if v20 else "") + f"fold{number}-{arm}.npz")
                np.savez_compressed(file.with_suffix(".tmp.npz"), fit_ids=fit.numpy(), fit_y=fit_y.numpy(),
                                    fit_scores=fit_score.numpy(), test_ids=test.numpy(),
                                    test_y=outputs[0].numpy(), test_scores=outputs[2].numpy())
                file.with_suffix(".tmp.npz").replace(file)
                if arm == "A":
                    dest = CACHE / f"fold{number}-A.pt"
                    torch.save((model, data, inputs[:-1], inputs[-1]), dest.with_suffix(".tmp.pt"))
                    dest.with_suffix(".tmp.pt").replace(dest)
                return outputs

            with patch.object(author.SimplifiedMultiTypeAssociationLoss, "_compute_type_loss", check_loss), patch.object(author, "test_optimized", score):
                if v20:
                    outputs, steps = full_fold(trainer, model, data, opt, args)
                else:
                    trainer, start = checkpoint_trainer(trainer, CACHE / f"resume-{number}-{arm}.pt", model, opt, matrix)
                    updates = []
                    handle = opt.register_step_post_hook(lambda *_: updates.append(None))
                    try:
                        outputs = trainer(model, data, opt, args)
                    finally:
                        handle.remove()
                    assert len(updates) == calls
                    steps = start + len(updates)
                    calls += start
            assert calls == steps == 650
            return outputs, steps

        if v20:
            from check_v20_view_routing import archive_fold, digest, folder
            assert arm == "recode" and number == 1
            class Finished(Exception):
                pass
            def first_fold(trainer, model, fold, opt, args):
                meta = json.loads((folder(1) / "release.json").read_bytes())
                assert meta["initial_state"] == {k:digest(t.detach()) for k,t in model.state_dict().items()}
                assert meta["torch_rng"] == digest(torch.get_rng_state())
                assert meta["fold_inputs"] == [[digest(t) for t in x] if isinstance(x,(list,tuple)) else digest(x) for x in fold]
                outputs, steps = train(trainer, model, fold, opt, args)
                with archive_fold(1) as ref:
                    for value, name in zip((*fold[3], *outputs[:2]), ("test_pos","test_neg","truth_pos","truth_neg"), strict=True):
                        np.testing.assert_array_equal(value, ref[name])
                assert steps == 650
                raise Finished
            sys.argv = ["run_v20.py", "c1", "--device", "cpu"]
            with chdir(tmp), patch.object(run_v20,"train_full_fold",first_fold):
                try:
                    run_v20.main()
                except Finished:
                    return
            raise AssertionError("Missing first fold")
        boundary = None
        if number == 2:
            boundary = HERE / "evidence/v32-misim-fold2/control-before-eval-1.npz"
        elif number > 2:
            boundary = OUT / f"control-before-eval-{number-1}.npz"
        result = run("K_star", Path(tmp), number=number, boundary=boundary, train_fold=train,
                     next_boundary=OUT / f"control-before-eval-{number}.npz" if arm == "A" and 1 < number < 5 else None,
                     fold_output=Path(tmp) / "scores.npz")
        assert all(v["byte_equal"] for k,v in result["arrays"].items() if arm == "A" or not k.startswith("score"))
        (OUT / f"fold{number}-{arm}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arm", choices=("A", "B", "C", "recode"))
    p.add_argument("--v20", action="store_true")
    p.add_argument("--fold", type=int, default=1, choices=range(1, 6))
    args = p.parse_args()
    OUT.mkdir(exist_ok=True)
    CACHE.mkdir(exist_ok=True, parents=True)
    capture(args.arm, args.fold, args.v20)
