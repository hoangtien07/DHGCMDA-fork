"""Compare the published K-star control with 704 more supervised positives per fold."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from probe_type_graph import CACHE, HERE, checkpoint_trainer
from check_v20_view_routing import digest, write_json
from replay_v32_locked_fold import run
from score_type_graph import metrics
import numpy as np
import torch

CONTROL = HERE / "evidence/type-graph"
OUT = HERE / "evidence/v32-complete-fit"


def train_fold(number):
    def train(trainer, model, fold, optimizer, args):
        import main_experiments_hetero1 as author
        anchor = json.loads((CONTROL / f"fold{number}-A.json").read_bytes())
        assert anchor["torch_rng"] == digest(torch.get_rng_state())
        assert anchor["initial_state"] == {k: digest(v.detach()) for k, v in model.state_dict().items()}
        assert anchor["fold_inputs"] == [[digest(v) for v in x] if isinstance(x, (list, tuple))
                                         else digest(x) for x in fold]
        pos, neg = fold[2]
        test, test_neg = fold[3]
        with np.load(CONTROL / "complete-pair-scores.npz") as extra:
            new = extra["assigned_fold"] == number
            fit = torch.cat([pos, torch.from_numpy(extra["ids"][~new])])
            evaluation = torch.cat([test, torch.from_numpy(extra["ids"][new])])
        assert len(fit) == 6988 and len(evaluation) == 1747
        ids = torch.cat([fit, evaluation])
        assert len(ids.unique(dim=0)) == len(ids) == int((fold[4] > 0).sum()) == 8735
        assert torch.all(fold[4][tuple(ids.T)] > 0)
        assert torch.equal(fold[4][tuple(ids.T)], fold[5][tuple(ids.T)])
        gen = torch.Generator().set_state(torch.get_rng_state())
        expected_neg = neg[torch.randperm(len(neg), generator=gen)[:10 * len(pos)]] if len(neg) > 10 * len(pos) else neg
        data = (*fold[:3], (evaluation, test_neg), *fold[4:])
        original_loss = author.SimplifiedMultiTypeAssociationLoss.forward
        calls = 0

        def expanded_loss(criterion, positives, negatives, scores, targets):
            nonlocal calls
            if calls == 0:
                assert torch.equal(negatives, expected_neg) and torch.equal(positives, pos)
                assert torch.equal(targets, fold[4]) and scores.shape[2] == 6
            calls += 1
            return original_loss(criterion, fit, negatives, scores, targets)

        path = CACHE / f"complete-fit-{number}-{digest(fit)[:16]}.pt"
        trainer, start = checkpoint_trainer(trainer, path, model, optimizer, fold[4])
        with patch.object(author.SimplifiedMultiTypeAssociationLoss, "forward", expanded_loss):
            y, y_neg, scores, scores_neg = trainer(model, data, optimizer, args)
        assert start + calls == args.epoch == 650
        assert max(int(s["step"]) for s in optimizer.state.values()) == 650
        np.testing.assert_array_equal(y, fold[5][tuple(evaluation.T)])
        assert np.isfinite(scores.numpy()).all()
        file = OUT / f"fold{number}.npz"
        np.savez_compressed(file.with_suffix(".tmp.npz"), fit_ids=fit.numpy(), test_ids=evaluation.numpy(),
                            y=y.numpy(), scores=scores.numpy(), negative_ids_sha256=digest(expected_neg))
        file.with_suffix(".tmp.npz").replace(file)
        return (y[:len(test)], y_neg, scores[:len(test)], scores_neg), 650

    boundary = None
    if number == 2:
        boundary = HERE / "evidence/v32-misim-fold2/control-before-eval-1.npz"
    elif number > 2:
        boundary = CONTROL / f"control-before-eval-{number-1}.npz"
    with TemporaryDirectory(prefix="dhg-complete-fit-") as tmp:
        report = run("K_star", Path(tmp), number=number, boundary=boundary, train_fold=train)
    assert report["optimizer_steps"] == 650 and report["arrays"]["truth_pos"]["byte_equal"]


def summarize():
    rows, recalls = [], []
    for number in range(1, 6):
        path = OUT / f"fold{number}.npz"
        if not path.is_file():
            break
        with (np.load(path) as refit, np.load(CONTROL / f"fold{number}-A.npz") as old,
              np.load(CONTROL / "complete-pair-scores.npz") as extra):
            new = extra["assigned_fold"] == number
            np.testing.assert_array_equal(refit["test_ids"], np.vstack([old["test_ids"], extra["ids"][new]]))
            np.testing.assert_array_equal(refit["fit_ids"], np.vstack([old["fit_ids"], extra["ids"][~new]]))
            y = refit["y"]
            np.testing.assert_array_equal(y, np.r_[old["test_y"], extra["scalar"][new]])
            before = np.vstack([old["test_scores"], extra["scores"][number-1, new]])
            after = refit["scores"]
            row = {"fold": number, "negative_ids_sha256": str(refit["negative_ids_sha256"])}
            for name, subset in (("all", slice(None)), ("original", slice(1571)), ("extra", slice(1571, None))):
                a, b = before[subset], after[subset]
                labels = y[subset]
                hit_a, hit_b = (s[:, 1:].argmax(1) + 1 == labels for s in (a, b))
                row[name] = dict(control=metrics(labels, a), refit=metrics(labels, b),
                                 gained=int((hit_b & ~hit_a).sum()), lost=int((~hit_b & hit_a).sum()))
            rows.append(row)
            stats = row["all"]["refit"]
            recalls.append(sum(Fraction(h, n) for h, n in zip(stats["tp"], stats["support"])) / 5)
    if not rows:
        raise ValueError("No completed fold")
    cap = (sum(recalls) + 5 - len(rows)) / 5
    write_json(OUT / "result.json", dict(folds=rows, recall_cap=float(cap), fraction=str(cap),
                                         below_tolerance=cap < Fraction("0.84205")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=range(1, 6))
    args = parser.parse_args()
    if args.fold:
        train_fold(args.fold)
    else:
        summarize()
