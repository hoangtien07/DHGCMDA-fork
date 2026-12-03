"""Measure R4 training-sample dependence on extra test draws and replay v3.2 fold 0."""
import json
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from sklearn.metrics import f1_score

from research_score import HERE, binary, digest, mean, read_json

HISTORY = HERE.parent / "faithful_repro"
sys.path.insert(0, str(HISTORY / "code"))
import faithful_r4 as r4


def sample_pairs(fold, shape, args, fit_only=False):
    available = np.ones(shape, dtype=bool)
    available[tuple(fold["train"][:, :2].T)] = False
    n_fit = int((~available).sum())
    if not fit_only:
        for name in ("test", "val", "test_neg", "val_neg", "test_negs"):
            ids = fold[name].reshape(-1, 3)
            available[tuple(ids[:, :2].T)] = False
    pool = np.argwhere(available)
    indices = np.random.default_rng(args.seed).choice(len(pool), min(args.neg_ratio * n_fit, len(pool)), replace=False)
    return available, pool[indices]


def replay(data, fold, args, expected_sample, eval_draws, replacement=None):
    original_forward, original_tensor = r4.DHGCMDA.forward, torch.tensor
    original_metric = r4.binary
    last_eval = {}
    validations = []
    samples_captured = 0

    def capture_forward(model, *inputs):
        outputs = original_forward(model, *inputs)
        if not model.training:
            last_eval["existence"], last_eval["type"] = outputs[:2]
        return outputs

    def capture_metric(y, scores):
        result = original_metric(y, scores)
        if len(y) == 2 * len(fold["val"]):
            validations.append((result["aupr"], scores.copy()))
        return result

    def capture_tensor(values, *positional, **kw):
        nonlocal samples_captured
        if isinstance(values, np.ndarray) and values.shape == expected_sample.shape and np.array_equal(values, expected_sample):
            samples_captured += 1
            if replacement is not None:
                values = replacement
        return original_tensor(values, *positional, **kw)

    # This pilot always uses fold 0, whose original initialization is seed + 0.
    r4.seed_all(args.seed)
    with patch.object(r4.DHGCMDA, "forward", capture_forward), patch.object(r4, "binary", capture_metric), \
            patch.object(torch, "tensor", capture_tensor):
        run = r4.run_fold(data, fold, args, torch.device("cpu"), lambda _: None)
    assert samples_captured == 1
    index = int(np.argmax([v[0] for v in validations]))
    assert run["best_epoch"] == (index + 1) * args.eval_every
    y_val = np.repeat([True, False], len(fold["val"]))
    threshold = binary(y_val, validations[index][1], drop_intermediate=False)["threshold"]
    ex, tp = last_eval["existence"].numpy(), last_eval["type"].numpy()

    def score(ids):
        return ex[tuple(ids[:, :2].T)] * tp[tuple(ids.T)]

    y = np.repeat([True, False], len(fold["test"]))
    positives = score(fold["test"])
    scores = np.stack([np.r_[positives, score(neg)] for neg in eval_draws])
    rows = []
    for points in scores:
        result = binary(y, points)
        rows.append(dict(aupr=result["aupr"], auc=result["auc"],
                         f1=float(f1_score(y, points >= threshold))))
    # The native evaluator scores the first draw in the short run, all ten in the control.
    native = mean(rows[:len(fold["test_negs"])])
    np.testing.assert_allclose([native["aupr"], native["auc"]], [run["aupr"], run["auc"]], rtol=0, atol=1e-12)
    return dict(epoch=run["best_epoch"], threshold=threshold, metrics=mean(rows)), scores


def audit(version, dataset):
    path = HISTORY / "data" / f"{dataset}.npz"
    config = HISTORY / "results_r4" / f"{dataset}_triplet_none_s1234.json"
    args = SimpleNamespace(**read_json(config)["args"])
    torch.set_num_threads(args.threads)
    with np.load(path) as z:
        data = {k: z[k] for k in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
    hashes = [digest(p) for p in (path, config, HISTORY / "code/faithful_r4.py")]
    rows = []
    pilot = {}
    for i in range(args.folds):
        archive = HERE / f"evidence/table4-{version}/r4-fold{i}-seed1234.npz"
        meta = read_json(archive.with_suffix(".json"))
        assert hashes == [meta[k] for k in ("input_sha256", "historical_sha256", "code_sha256")]
        assert digest(archive) == meta["scores_sha256"]
        with np.load(archive) as z:
            fold = {k: z[k] for k in ("train", "val", "val_neg", "test", "test_neg", "test_negs")}
            archived = z["test_scores"][1:]
        draws = fold["test_negs"]
        assert len(draws) == 10
        one = dict(fold, test_negs=draws[:1])
        shape = data["Y"].shape[:2]
        small_pool, sample10 = sample_pairs(fold, shape, args)
        large_pool, sample1 = sample_pairs(one, shape, args)
        fit_pool, sample_fit = sample_pairs({"train": fold["train"]}, shape, args, fit_only=True)
        assert not (small_pool & ~large_pool).any() and len(sample1) == len(sample10)
        assert not (large_pool & ~fit_pool).any() and len(sample_fit) == len(sample10)
        shared = np.intersect1d(np.ravel_multi_index(sample1.T, shape), np.ravel_multi_index(sample10.T, shape)).size
        rows.append(dict(fold=i, pool_1=int(large_pool.sum()), pool_10=int(small_pool.sum()),
                         sample_size=len(sample1), sample_shared=int(shared),
                         sampled_from_restored_pairs=int((~small_pool[tuple(sample1.T)]).sum()),
                         pool_fit_only=int(fit_pool.sum()),
                         fit_only_sample_outside_ten_pool=int((~small_pool[tuple(sample_fit.T)]).sum())))
        if version == "v32" and i == 0:
            control, score10 = replay(data, fold, args, sample10, draws)
            alternate, _ = replay(data, one, args, sample1, draws)
            fit, _ = replay(data, fold, args, sample10, draws, replacement=sample_fit)
            pilot = dict(ten=control, one=alternate, fit_only=fit,
                         control_max_archive_score_diff=float(np.max(np.abs(score10 - archived))),
                         control_archive_epoch_match=control["epoch"] == meta["selected_epoch"],
                         control_archive_threshold_diff=control["threshold"] - meta["val_threshold"],
                         one_minus_ten={k: v - control["metrics"][k] for k, v in alternate["metrics"].items()},
                         fit_only_minus_ten={k: v - control["metrics"][k] for k, v in fit["metrics"].items()})
    return dict(folds=rows, **({"pilot_fold0": pilot} if pilot else {}))


if __name__ == "__main__":
    results = {v: audit(v, d) for v, d in (("v20", "v2.0"), ("v32", "v3.2_ref_MDAv3.2-3"))}
    print(json.dumps(results, indent=2, allow_nan=False))
