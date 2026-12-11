"""Replay HMDD R4 and measure negative sampling at fixed predictions."""
import argparse
from contextlib import nullcontext
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from research_score import HERE, digest, read_json, write_json

ROOT = HERE.parent / "faithful_repro"
DATASETS = {"v3.2": ("v3.2_ref_MDAv3.2-3", .9181), "v2.0": ("v2.0", .9669)}


def check_scores(scores, a):
    for i, ids in enumerate([a["test_neg"], *a["test_negs"]]):
        selected = np.r_[scores[tuple(a["test"].T)], scores[tuple(ids.T)]]
        np.testing.assert_array_equal(selected, a["test_scores"][i])


def replay(index, stem, tensor, data_path, result_path, *, verify_saved=False, common_arm=None, train_seed=None,
           fit_samples=None):
    import torch
    sys.path.insert(0, str(ROOT / "code"))
    import faithful_r4 as r4

    meta = read_json(stem.with_suffix(".json"))
    assert digest(Path(r4.__file__)) == meta["code_sha256"]
    assert digest(data_path) == meta["input_sha256"]
    assert digest(stem.with_suffix(".npz")) == meta["scores_sha256"]
    assert digest(result_path) == meta["historical_sha256"]
    args = SimpleNamespace(**read_json(result_path)["args"])
    # The archived validation winner is known. Later discarded epochs cannot change its weights.
    args.epochs = meta["selected_epoch"]
    if common_arm is not None:
        assert train_seed is not None
        args.ablation = {"full": "none", "matched": "no_cl", "direct": "no_hgt"}[common_arm]
        assert meta.get("ablation", "none") == args.ablation
        assert meta.get("training_seed", 1234 + index) == train_seed + index
        args.eval_every = args.epochs
    with np.load(data_path) as source:
        data = {k: source[k] for k in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
    torch.set_num_threads(args.threads)
    fold = r4.make_splits(data["Y"], args, np.random.default_rng(args.seed))[index]
    r4.seed_all((args.seed if train_seed is None else train_seed) + index)
    forward = r4.DHGCMDA.forward
    heads = None

    def capture(model, *inputs):
        nonlocal heads
        output = forward(model, *inputs)
        if not model.training:
            heads = tuple(x.detach().cpu().numpy() for x in output[:2])
        return output

    with np.load(stem.with_suffix(".npz")) as archived:
        for key, ids in fold.items():
            np.testing.assert_array_equal(ids, archived[key])
        trace = nullcontext()
        if common_arm == "direct":
            from r4_hgt_bypass import bypass
            assert meta["predictor_input"] == "direct"
            assert meta["bypass_code_sha256"] == digest(HERE / "r4_hgt_bypass.py")
            audit = {}
            trace = bypass(r4, "direct", audit)
        if common_arm == "matched":
            from r4_dropout_control import trace_training
            length = int(np.prod(data["Y"].shape[:2])) - len(np.unique(fold["train"][:, :2], axis=0))
            assert length == meta["permutation_length"]
            trace = trace_training(r4, consume_permutation=length)
        sample = nullcontext()
        if fit_samples is not None:
            from check_table4_test_draw_mask import replace_fit_sample
            assert not verify_saved
            sample = replace_fit_sample(*fit_samples)
        with patch.object(r4.DHGCMDA, "forward", capture), trace, sample:
            run = r4.run_fold(data, fold, args, torch.device("cpu"), print)
        if common_arm == "direct":
            assert audit == meta["route_audit"]
        assert run["best_epoch"] == meta["selected_epoch"]
        ex, tp = heads
        scores = ex[:, :, None] * tp
        assert scores.shape == data["Y"].shape and np.isfinite(scores).all()
        if fit_samples is None:
            check_scores(scores, archived)
            val = np.vstack((fold["val"], fold["val_neg"]))
            np.testing.assert_array_equal(scores[tuple(val.T)], archived["best_val_scores"])
        else:
            pos = scores[tuple(fold["test"].T)]
            y = np.repeat([1, 0], len(pos))
            draws = [r4.binary(y, np.r_[pos, scores[tuple(ids.T)]]) for ids in fold["test_negs"]]
            for k in ("auc", "aupr", "f1"):
                np.testing.assert_allclose(np.mean([v[k] for v in draws]), run[k], atol=1e-12, rtol=0)
    if verify_saved:
        np.testing.assert_array_equal(scores, np.load(tensor, allow_pickle=False))
    else:
        np.save(tensor, scores, allow_pickle=False)
    return ex, tp


def auc_credit(pos, negatives):
    n = len(pos)
    ordered = np.sort(pos)
    # AUC is the average fraction of positives beating each sampled negative.
    return (2 * n - np.searchsorted(ordered, negatives, "left")
            - np.searchsorted(ordered, negatives, "right")) / (2 * n)


def summarize_pool(pos, negatives, seed, paper_auc):
    from sklearn.metrics import roc_auc_score

    n, population = len(pos), len(negatives)
    wins = auc_credit(pos, negatives)
    avg = float(wins.mean())
    truth = np.repeat([True, False], [n, population])
    np.testing.assert_allclose(roc_auc_score(truth, np.r_[pos, negatives]), avg, atol=1e-12, rtol=0)
    sd = np.sqrt((1 - n / population) * wins.var(ddof=1) / n)
    rng = np.random.default_rng(seed)
    draws = np.array([wins[rng.choice(population, n, replace=False)].mean() for _ in range(10000)])
    max_draw = float(np.partition(wins, population - n)[-n:].mean())
    return dict(n_candidates=population, expected_auc=avg, exact_draw_sd=float(sd), max_draw_auc=max_draw,
                draw_quantiles_025_50_975=np.quantile(draws, [.025, .5, .975]).tolist(),
                simulated_draws=len(draws), draws_at_or_above_paper_mean=int((draws >= paper_auc).sum()))


def score(index, stem, tensor, data_path, result_path, version, paper_auc):
    from check_table4_test_draw_mask import sample_pairs

    meta = read_json(stem.with_suffix(".json"))
    assert digest(stem.with_suffix(".npz")) == meta["scores_sha256"]
    assert digest(data_path) == meta["input_sha256"]
    assert digest(result_path) == meta["historical_sha256"]
    scores = np.load(tensor, allow_pickle=False)
    with np.load(data_path) as source:
        labels = source["Y"].astype(bool)
    assert scores.shape == labels.shape and np.isfinite(scores).all()
    with np.load(stem.with_suffix(".npz")) as a:
        check_scores(scores, a)
        val = np.vstack((a["val"], a["val_neg"]))
        np.testing.assert_array_equal(scores[tuple(val.T)], a["best_val_scores"])
        pos = scores[tuple(a["test"].T)]
        mask = np.zeros(labels.shape[:2], dtype=bool)
        _, selected = sample_pairs(a, mask.shape, SimpleNamespace(**read_json(result_path)["args"]))
        mask[tuple(selected.T)] = True
        np.testing.assert_array_equal(mask[tuple(a["test_negs"].reshape(-1, 3)[:, :2].T)], False)
    unknown = ~labels
    no_known_type = ~labels.any(axis=2, keepdims=True)
    protected = ~mask[:, :, None]
    sim_seed = 20261207 + index
    pools = {key: summarize_pool(pos, scores[eligible], sim_seed, paper_auc) for key, eligible in (
        ("all", unknown), ("all_excluding_fit_negative_pairs", unknown & protected),
        ("no_known_type", unknown & no_known_type),
        ("no_known_type_excluding_fit_negative_pairs", unknown & no_known_type & protected))}
    if version == "v2.0":
        from check_case_rank_bounds import binary_pairs
        from check_release_anchors import triplets
        known = binary_pairs()
        assert set(map(tuple, np.argwhere(labels) + 1)) == triplets("")
        assert known.shape == labels.shape[:2] and not labels[~known].any()
        pools["no_release_binary_association"] = summarize_pool(pos, scores[~known].ravel(), sim_seed, paper_auc)
    draws = [row["auc"] for row in meta["test_draws"]]
    write_json(tensor.with_suffix(".json"), dict(
        dataset=version, fold=index, seed=1234, epoch=meta["selected_epoch"],
        model_code_sha256=meta["code_sha256"], dataset_sha256=digest(data_path),
        archived_sha256=meta["scores_sha256"], tensor_sha256=digest(tensor), shape=list(scores.shape),
        n_positive=len(pos), n_fit_negative_pairs=int(mask.sum()), archived_auc=draws,
        archived_extra_draw_mean=float(np.mean(draws[1:])), simulation_seed=sim_seed, pools=pools))


def summarize(directory, version, paper_auc):
    folds = [read_json(directory / f"r4-fold{i}-population.json") for i in range(5)]
    assert all(row["fold"] == i and row["dataset"] == version for i, row in enumerate(folds))
    assert all(row["pools"].keys() == folds[0]["pools"].keys() for row in folds)
    target = round(paper_auc - .00005, 5)
    result = {}
    for name in folds[0]["pools"]:
        rows = [fold["pools"][name] for fold in folds]
        expected = float(np.mean([row["expected_auc"] for row in rows]))
        # Independent random samples across folds, with fixed models and positive IDs.
        variance = sum(row["exact_draw_sd"] ** 2 for row in rows) / len(rows) ** 2
        gap = max(0., target - expected)
        result[name] = dict(expected_auc=expected, sd_one_draw_per_fold=variance ** .5,
                            cantelli_probability_upper=variance / (variance + gap ** 2),
                            max_draw_auc=float(np.mean([row["max_draw_auc"] for row in rows])))
    write_json(directory / "r4-population-summary.json", dict(
        fold_ids=[fold["fold"] for fold in folds], paper_auc=paper_auc, rounding_lower=target,
        archived_extra_draw_mean=float(np.mean([f["archived_extra_draw_mean"] for f in folds])),
        pools=result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["replay", "score", "summary"])
    parser.add_argument("--fold", type=int, choices=range(5), default=0)
    parser.add_argument("--dataset", choices=DATASETS, default="v3.2")
    args = parser.parse_args()
    dataset, paper_auc = DATASETS[args.dataset]
    data_path = ROOT / "data" / f"{dataset}.npz"
    result_path = ROOT / "results_r4" / f"{dataset}_triplet_none_s1234.json"
    directory = HERE / "evidence" / ("table4-" + args.dataset.replace(".", ""))
    stem = directory / f"r4-fold{args.fold}-seed1234"
    tensor = directory / f"r4-fold{args.fold}-population.npy"
    if args.action == "replay":
        replay(args.fold, stem, tensor, data_path, result_path)
    elif args.action == "score":
        score(args.fold, stem, tensor, data_path, result_path, args.dataset, paper_auc)
    else:
        summarize(directory, args.dataset, paper_auc)
