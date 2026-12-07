"""Replay HMDD v3.2 R4 and measure negative sampling at fixed predictions."""
import argparse
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from research_score import HERE, digest, read_json, write_json

ROOT = HERE.parent / "faithful_repro"
OUT = HERE / "evidence/table4-v32"
DATA = ROOT / "data/v3.2_ref_MDAv3.2-3.npz"
RESULT = ROOT / "results_r4/v3.2_ref_MDAv3.2-3_triplet_none_s1234.json"


def check_scores(scores, a):
    for i, ids in enumerate([a["test_neg"], *a["test_negs"]]):
        selected = np.r_[scores[tuple(a["test"].T)], scores[tuple(ids.T)]]
        np.testing.assert_array_equal(selected, a["test_scores"][i])


def replay(index, stem, tensor):
    import torch
    sys.path.insert(0, str(ROOT / "code"))
    import faithful_r4 as r4

    meta = read_json(stem.with_suffix(".json"))
    assert digest(Path(r4.__file__)) == meta["code_sha256"]
    assert digest(DATA) == meta["input_sha256"]
    assert digest(stem.with_suffix(".npz")) == meta["scores_sha256"]
    assert digest(RESULT) == meta["historical_sha256"]
    args = SimpleNamespace(**read_json(RESULT)["args"])
    # The archived validation winner is known. Later discarded epochs cannot change its weights.
    args.epochs = meta["selected_epoch"]
    with np.load(DATA) as source:
        data = {k: source[k] for k in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
    torch.set_num_threads(args.threads)
    fold = r4.make_splits(data["Y"], args, np.random.default_rng(args.seed))[index]
    r4.seed_all(args.seed + index)
    forward = r4.DHGCMDA.forward
    scores = None

    def capture(model, *inputs):
        nonlocal scores
        output = forward(model, *inputs)
        if not model.training:
            ex, tp = (x.detach().cpu().numpy() for x in output[:2])
            scores = ex[:, :, None] * tp
        return output

    with np.load(stem.with_suffix(".npz")) as archived:
        for key, ids in fold.items():
            np.testing.assert_array_equal(ids, archived[key])
        with patch.object(r4.DHGCMDA, "forward", capture):
            run = r4.run_fold(data, fold, args, torch.device("cpu"), print)
        assert run["best_epoch"] == meta["selected_epoch"]
        assert scores.shape == data["Y"].shape and np.isfinite(scores).all()
        check_scores(scores, archived)
        val = np.vstack((fold["val"], fold["val_neg"]))
        np.testing.assert_array_equal(scores[tuple(val.T)], archived["best_val_scores"])
    np.save(tensor, scores, allow_pickle=False)


def summarize_pool(pos, negatives, seed):
    from sklearn.metrics import roc_auc_score

    n, population = len(pos), len(negatives)
    ordered = np.sort(pos)
    # AUC is the average fraction of positives beating each sampled negative.
    wins = (2 * n - np.searchsorted(ordered, negatives, "left")
            - np.searchsorted(ordered, negatives, "right")) / (2 * n)
    avg = float(wins.mean())
    truth = np.repeat([True, False], [n, population])
    np.testing.assert_allclose(roc_auc_score(truth, np.r_[pos, negatives]), avg, atol=1e-12, rtol=0)
    sd = np.sqrt((1 - n / population) * wins.var(ddof=1) / n)
    rng = np.random.default_rng(seed)
    draws = np.array([wins[rng.choice(population, n, replace=False)].mean() for _ in range(10000)])
    max_draw = float(np.partition(wins, population - n)[-n:].mean())
    return dict(n_candidates=population, expected_auc=avg, exact_draw_sd=float(sd), max_draw_auc=max_draw,
                draw_quantiles_025_50_975=np.quantile(draws, [.025, .5, .975]).tolist(),
                simulated_draws=len(draws), draws_at_or_above_paper_mean=int((draws >= .9181).sum()))


def score(index, stem, tensor):
    from check_table4_test_draw_mask import sample_pairs

    meta = read_json(stem.with_suffix(".json"))
    assert digest(stem.with_suffix(".npz")) == meta["scores_sha256"]
    assert digest(DATA) == meta["input_sha256"]
    scores = np.load(tensor, allow_pickle=False)
    with np.load(DATA) as source:
        labels = source["Y"].astype(bool)
    assert scores.shape == labels.shape and np.isfinite(scores).all()
    with np.load(stem.with_suffix(".npz")) as a:
        check_scores(scores, a)
        pos = scores[tuple(a["test"].T)]
        mask = np.zeros(labels.shape[:2], dtype=bool)
        _, selected = sample_pairs(a, mask.shape, SimpleNamespace(**read_json(RESULT)["args"]))
        mask[tuple(selected.T)] = True
        np.testing.assert_array_equal(mask[tuple(a["test_negs"].reshape(-1, 3)[:, :2].T)], False)
    unknown = ~labels
    no_known_type = ~labels.any(axis=2, keepdims=True)
    protected = ~mask[:, :, None]
    sim_seed = 20261207 + index
    pools = {key: summarize_pool(pos, scores[eligible], sim_seed) for key, eligible in (
        ("all", unknown), ("all_excluding_fit_negative_pairs", unknown & protected),
        ("no_known_type", unknown & no_known_type),
        ("no_known_type_excluding_fit_negative_pairs", unknown & no_known_type & protected))}
    draws = [row["auc"] for row in meta["test_draws"]]
    write_json(tensor.with_suffix(".json"), dict(
        dataset="v3.2", fold=index, seed=1234, epoch=meta["selected_epoch"],
        model_code_sha256=meta["code_sha256"], dataset_sha256=digest(DATA),
        archived_sha256=meta["scores_sha256"], tensor_sha256=digest(tensor), shape=list(scores.shape),
        n_positive=len(pos), n_fit_negative_pairs=int(mask.sum()), archived_auc=draws,
        archived_extra_draw_mean=float(np.mean(draws[1:])), simulation_seed=sim_seed, pools=pools))


def summarize():
    folds = [read_json(OUT / f"r4-fold{i}-population.json") for i in range(5)]
    target = .91805  # Lower rounding boundary of Table 4 ROC-AUC, 0.9181.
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
    write_json(OUT / "r4-population-summary.json", dict(
        fold_ids=[fold["fold"] for fold in folds], paper_auc=.9181, rounding_lower=target,
        archived_extra_draw_mean=float(np.mean([f["archived_extra_draw_mean"] for f in folds])),
        pools=result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["replay", "score", "summary"])
    parser.add_argument("--fold", type=int, choices=range(5), default=0)
    args = parser.parse_args()
    stem = OUT / f"r4-fold{args.fold}-seed1234"
    tensor = OUT / f"r4-fold{args.fold}-population.npy"
    if args.action == "replay":
        replay(args.fold, stem, tensor)
    elif args.action == "score":
        score(args.fold, stem, tensor)
    else:
        summarize()
