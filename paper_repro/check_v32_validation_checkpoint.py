"""Verify R4's validation-only early stopping and the restored fold-0 predictions."""
from hashlib import sha256
from unittest.mock import patch

import numpy as np
import torch
from sklearn.metrics import auc, precision_recall_curve

from check_v32_scalar_target_pilot import r4
from research_score import digest


def select_checkpoint(train, data, fold, args, pairs, reference, first_hash, arm):
    val = np.vstack((fold["val"], fold["val_neg"]))
    y = np.arange(len(val)) < len(fold["val"])
    epoch, best_epoch = 0, None
    trajectory = {}
    best = None
    restored_calls = 0

    def capture(model, outputs):
        nonlocal epoch, best_epoch, best, restored_calls
        ex, tp = (t.detach().numpy() for t in outputs[:2])
        if model.training:
            epoch += 1
            if epoch == 1:
                assert sha256(ex.tobytes() + tp.tobytes()).hexdigest() == first_hash
            return
        if epoch in trajectory:
            # R4 restores weights and both graph objects before final test evaluation.
            np.testing.assert_array_equal(ex, best[0])
            np.testing.assert_array_equal(tp, best[1])
            restored_calls += 1
            return
        assert epoch % args.eval_every == 0
        if epoch == 30:
            for current, archived in zip((ex, tp), reference, strict=True):
                np.testing.assert_array_equal(current[tuple(pairs.T)], archived)
        m, d, k = val.T
        precision, recall, _ = precision_recall_curve(y, ex[m, d] * tp[m, d, k])
        trajectory[epoch] = float(auc(recall, precision))
        if best_epoch is None or trajectory[epoch] > trajectory[best_epoch]:
            best_epoch, best = epoch, (ex.copy(), tp.copy())
        if epoch % 50 == 0:
            print(f"{arm} epoch {epoch}, best validation epoch {best_epoch}", flush=True)

    # Limit the hook to this run's model. Its first call precedes all optimization steps.
    original = r4.DHGCMDA.forward
    def forward(model, *inputs):
        out = original(model, *inputs)
        capture(model, out)
        return out

    r4.seed_all(args.seed)
    with patch.object(r4.DHGCMDA, "forward", forward):
        result = train(data, fold, args, torch.device("cpu"), lambda _: None)
    assert list(trajectory) == list(range(args.eval_every, epoch + 1, args.eval_every))
    assert 30 in trajectory and result["best_epoch"] == best_epoch and restored_calls == 1 + len(fold["test_negs"])
    np.testing.assert_allclose(result["best_val"], trajectory[best_epoch], atol=1e-12, rtol=0)
    peak, misses = -1., 0
    for e, v in trajectory.items():
        misses = 0 if v > peak else misses + 1
        peak = max(peak, v)
        assert misses < args.patience or e == epoch
    assert epoch == args.epochs or misses == args.patience
    print(f"{arm} stopped at {epoch}, restored {best_epoch}", flush=True)
    return *best, dict(epochs_run=epoch, best_epoch=best_epoch, validation_aupr=trajectory,
                       epoch30_pairs_verified=len(pairs))


def check_validation_overlap(out, report, shape):
    """Score the restored checkpoints again after excluding validation triplets from test."""
    split = out / "r4-fold0-seed1234.npz"
    native = out / "tdrc-triplet-v32-scores.npz"
    scores = out / "historical-release-loss-fold0-selected-scores.npz"
    assert [digest(p) for p in (split, native, scores)] == [
        report[k] for k in ("split_sha256", "native_sha256", "scores_sha256")]
    with np.load(split) as z, np.load(native) as n:
        val_pos = np.ravel_multi_index(z["val"].T, shape)
        val_neg = np.ravel_multi_index(z["val_neg"].T, shape)
        pos, draws = n["b7_0_pos"], n["b7_0_native_neg"]
        np.testing.assert_array_equal(pos, np.ravel_multi_index(z["test"].T, shape))
    assert not np.intersect1d(pos, np.r_[val_pos, val_neg]).size
    assert not np.intersect1d(draws, val_pos).size
    overlap = np.isin(draws, val_neg)
    summary = {}
    with np.load(scores) as z:
        lookup = np.full(shape[:2], -1)
        lookup[tuple(z["pairs"].T)] = np.arange(len(z["pairs"]))
        pos_m, pos_d, pos_k = np.unravel_index(pos, shape)
        m, d, k = np.unravel_index(draws, shape)
        pos_i, neg_i = lookup[pos_m, pos_d], lookup[m, d]
        assert min(pos_i.min(), neg_i.min()) >= 0
        for arm, row in report["arms"].items():
            ex, tp = z[arm + "_existence"], z[arm + "_type"]
            ordered = np.sort(ex[pos_i] * tp[pos_i, pos_k])
            neg = ex[neg_i] * tp[neg_i, k]
            wins = 2 * len(pos) - np.searchsorted(ordered, neg, "left") - np.searchsorted(ordered, neg, "right")
            credit = wins / (2 * len(pos))
            np.testing.assert_allclose(credit.mean(1), row["draw_auc"], atol=1e-12, rtol=0)
            summary[arm] = [float(c[~seen].mean()) for c, seen in zip(credit, overlap, strict=True)]
    return dict(shared_test_negatives_by_draw=overlap.sum(1).tolist(), unique_shared_negatives=int(np.unique(draws[overlap]).size),
                shared_positive_triplets=0, shared_positive_pairs=int(np.intersect1d(pos // shape[2], val_pos // shape[2]).size),
                auc_by_draw_after_exclusion=summary)
