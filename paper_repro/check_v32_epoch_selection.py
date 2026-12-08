"""Apply the prespecified validation stop to unmodified K-star training prefixes."""
from copy import deepcopy
from fractions import Fraction
import inspect
import json
import random
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from replay_v32_locked_fold import HERE, run
from score_type_graph import metrics
from check_v20_view_routing import digest, write_json
import numpy as np
import torch

OUT = HERE / "evidence/v32-epoch-selection"
CONTROL = HERE / "evidence/type-graph"


class Selected(Exception):
    """The held-out evaluation finished after validation locked the checkpoint."""


def check_fold(number, verify_prefix=False):
    def native_prefix(trainer, model, fold, optimizer, args):
        epoch = json.loads((OUT / f"fold{number}.json").read_bytes())["epoch"]
        args.epoch = epoch
        y, _, scores, _ = trainer(model, fold, optimizer, args)
        steps = max(int(state["step"]) for state in optimizer.state.values())
        assert steps == epoch
        with np.load(OUT / f"fold{number}.npz") as saved:
            np.testing.assert_array_equal(fold[3][0], saved["test_ids"])
            np.testing.assert_array_equal(y, saved["test_y"])
            np.testing.assert_array_equal(scores, saved["test_scores"])
        write_json(OUT / f"native-prefix-{number}.json",
                   dict(fold=number, steps=steps, test_scores_sha256=digest(scores)))
        raise Selected

    def train(trainer, model, fold, optimizer, args):
        import main_experiments_hetero1 as author
        anchor = json.loads((CONTROL / f"fold{number}-A.json").read_bytes())
        assert {k: digest(v.detach()) for k, v in model.state_dict().items()} == anchor["initial_state"]
        assert digest(torch.get_rng_state()) == anchor["torch_rng"]
        assert [[digest(v) for v in x] if isinstance(x, (list, tuple)) else digest(x)
                for x in fold] == anchor["fold_inputs"]
        fit, test = fold[2][0], fold[3][0]
        available = fold[5] > 0
        available[tuple(fit.T)] = False
        available[tuple(test.T)] = False
        val = torch.nonzero(available)
        assert len(val) == 880 and len(fit) == 6284 and len(test) == 1571
        for other in range(1, 6):
            with np.load(CONTROL / f"fold{other}-A.npz") as saved:
                for key in ("fit_ids", "test_ids"):
                    assert not available[tuple(saved[key].T)].any()
        history = []
        best = None
        best_f1 = -1
        best_epoch = 0
        steps = 0

        def count(*_):
            nonlocal steps
            steps += 1

        def evaluate(snapshot, ids, inputs):
            selection = (*fold[:3], (ids, test[:0]), *fold[4:])
            np_state, py_state = np.random.get_state(), random.getstate()
            try:
                with torch.random.fork_rng(devices=[]):
                    y, _, scores, _ = author.test_optimized(snapshot, selection, *inputs)
            finally:
                np.random.set_state(np_state)
                random.setstate(py_state)
            np.testing.assert_array_equal(y, fold[5][tuple(ids.T)])
            return y.numpy(), scores.numpy()

        def validate(epoch, *inputs):
            nonlocal best, best_epoch, best_f1
            assert steps == epoch
            snapshot = deepcopy(model)
            graph = inputs[-1].clone().detach()
            y, scores = evaluate(snapshot, val, (*inputs[:-1], graph))
            stats = metrics(y, scores)
            assert all(stats["support"])
            history.append(dict(epoch=epoch, validation=stats))
            if stats["f1"] > best_f1:
                best_epoch, best_f1 = epoch, stats["f1"]
                best = (deepcopy(model), inputs[-1].clone().detach(), scores.copy())
            print(f"Validation {number=} {epoch=} {best_epoch=} F1={stats['f1']:.6f}", flush=True)
            if epoch - best_epoch < 100 and epoch < args.epoch:
                return
            selected, best_graph, best_val_scores = best
            y, scores = evaluate(selected, test, (*inputs[:-1], best_graph))
            with np.load(CONTROL / f"fold{number}-A.npz") as saved:
                np.testing.assert_array_equal(test, saved["test_ids"])
                np.testing.assert_array_equal(y, saved["test_y"])
                final = saved["test_scores"]
            early_hit = scores[:, 1:].argmax(1) + 1 == y
            final_hit = final[:, 1:].argmax(1) + 1 == y
            result = dict(fold=number, epoch=best_epoch, stopped=epoch,
                          history=history, selected=metrics(y, scores), final=metrics(y, final),
                          gained=int((early_hit & ~final_hit).sum()), lost=int((~early_hit & final_hit).sum()))
            np.savez_compressed(OUT / f"fold{number}.npz", val_ids=val.numpy(),
                                val_y=fold[5][tuple(val.T)].numpy(), val_scores=best_val_scores,
                                test_ids=test.numpy(), test_y=y, test_scores=scores)
            write_json(OUT / f"fold{number}.json", result)
            raise Selected

        def observe(epoch, *inputs):
            # PyG Linear.__deepcopy__ constructs a randomly initialized module.
            # Preserve RNG across the copies as well as the validation forward.
            if epoch % 10 == 0:
                before = torch.get_rng_state()
                try:
                    with torch.random.fork_rng(devices=[]):
                        validate(epoch, *inputs)
                finally:
                    assert torch.equal(torch.get_rng_state(), before)

        source = inspect.getsource(trainer)
        marker = "        optim.step()"
        assert source.count(marker) == 1
        instrumented = source.replace(marker, marker + "\n        observe(epoch, concat_mi_tensor_view1, concat_dis_tensor_view1, G_mi_view1, G_mi_view2, G_dis_view1, G_dis_view2, hetero_data)")
        namespace = dict(trainer.__globals__, observe=observe)
        exec(compile(instrumented, inspect.getfile(trainer), "exec"), namespace)
        handle = optimizer.register_step_post_hook(count)
        try:
            namespace[trainer.__name__](model, fold, optimizer, args)
        finally:
            handle.remove()
        raise AssertionError("No validation stop")

    boundary = None
    if number == 2:
        boundary = HERE / "evidence/v32-misim-fold2/control-before-eval-1.npz"
    if number > 2:
        boundary = CONTROL / f"control-before-eval-{number-1}.npz"
    with TemporaryDirectory(prefix="dhg-epoch-") as scratch:
        try:
            run("K_star", Path(scratch), number=number, boundary=boundary,
                train_fold=native_prefix if verify_prefix else train)
        except Selected:
            return
    raise AssertionError("No selected model evaluated")


def final_scores(number, val_ids):
    """Score extra positive IDs and verify that the original test scores replay exactly."""
    sys.path.insert(0, str(HERE / "v32_release"))
    import main_experiments_hetero1 as author
    model, fold, inputs, graph = torch.load(
        HERE / f"runs/type-graph/fold{number}-A.pt", map_location="cpu", weights_only=False)
    val = torch.from_numpy(val_ids)
    test = fold[3][0]
    both = torch.cat([val, test])
    data = (*fold[:3], (both, test[:0]), *fold[4:])
    y, _, scores, _ = author.test_optimized(model, data, *inputs, graph)
    with np.load(CONTROL / f"fold{number}-A.npz") as original:
        np.testing.assert_array_equal(test, original["test_ids"])
        np.testing.assert_array_equal(y[len(val):], original["test_y"])
        np.testing.assert_array_equal(scores[len(val):], original["test_scores"])
    return y[:len(val)].numpy(), scores[:len(val)].numpy()


def score_final_validation(number):
    """Measure late recovery only after all epoch-selection decisions have closed."""
    with np.load(OUT / f"fold{number}.npz") as early:
        y, scores = final_scores(number, early["val_ids"])
        np.testing.assert_array_equal(y, early["val_y"])
    return metrics(y, scores)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("--fold", "--verify-prefix"):
        check_fold(int(sys.argv[2]), verify_prefix=sys.argv[1] == "--verify-prefix")
        sys.exit(0)
    torch.set_num_threads(2)
    recalls = []
    for number in range(1, 6):
        path = OUT / f"fold{number}.json"
        if not path.exists():
            subprocess.run([sys.executable, "-u", "-B", __file__, "--fold", str(number)], check=True)
        if not (OUT / f"native-prefix-{number}.json").exists():
            subprocess.run([sys.executable, "-u", "-B", __file__, "--verify-prefix", str(number)], check=True)
        selected = json.loads(path.read_bytes())["selected"]
        recalls.append(sum(Fraction(h, n) for h, n in zip(selected["tp"], selected["support"])) / 5)
        cap = (sum(recalls) + 5 - number) / 5
        if cap < Fraction("0.84205") or number == 5:
            final_validation = [score_final_validation(i) for i in range(1, number + 1)]
            write_json(OUT / "decision.json", dict(folds=number, cap=float(cap), fraction=str(cap),
                                                   below_tolerance=cap < Fraction("0.84205"),
                                                   posthoc_final_validation=final_validation))
            break
