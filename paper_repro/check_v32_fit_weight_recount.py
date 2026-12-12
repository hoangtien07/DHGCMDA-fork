"""Compare Eq. 34 class supports before and after scalar collapse on identical fit predictions."""
import argparse

import numpy as np
import torch
import torch.nn.functional as F

import check_v32_native_triplet as port
from check_v32_fit_label_gradient import score_pilot
from check_v32_knn_training import AugmentedKNN
from research_score import digest, read_json, write_json


def compare_fit(index):
    args, _, fold, _, target, _, _, _, contract = port.inputs(index)
    prior = read_json(port.OUT / "native-direct-fit-label-gradient.json")["folds"][index]
    path = port.OUT / f"native-direct-fit-fold{index}.npz"
    assert digest(path) == prior["fit_scores_sha256"] and prior["split_sha256"] == contract["split_sha256"]
    with np.load(path) as archive:
        pairs = archive["pairs"]
        heads = archive["heads"][:, 1:]
    np.testing.assert_array_equal(pairs, torch.nonzero(target).numpy())
    rows = np.full(target.shape, -1)
    rows[tuple(pairs.T)] = np.arange(len(pairs))
    m, d, k = fold["train"].T
    channels = np.array([port.prep.RELEASE_TYPES.index(t) for t in port.prep.SOURCE_TYPES])
    assert rows[m, d].min() >= 0
    labels = torch.zeros((len(pairs), len(channels)), dtype=torch.bool)
    labels[rows[m, d], channels[k]] = True
    assert labels.sum() == len(k) and labels.gather(1, target[tuple(pairs.T)].long()[:, None] - 1).all()
    for split in ("val", "test"):
        m, d, k = fold[split].T
        seen = rows[m, d] >= 0
        assert not labels[rows[m[seen], d[seen]], channels[k[seen]]].any()
    counts = labels.sum(0).tolist()
    weights = port.effective_weights(counts, args.beta)
    # Independent float64 computation in release channel order.
    beta32 = float(np.float32(args.beta))
    precise = (1 - beta32) / -np.expm1(np.asarray(counts) * np.log(beta32))
    np.testing.assert_allclose(weights, precise * len(counts) / precise.sum(), rtol=1e-5)
    z = torch.tensor(heads, dtype=torch.float64).log().requires_grad_()
    p = z.detach().softmax(1)
    np.testing.assert_allclose(p, heads, atol=2e-7, rtol=0)
    gradients, arms = [], {}
    for name, vector in (("scalar_counts", contract["weights"]), ("full_counts", weights)):
        weighted = labels * torch.tensor(vector, dtype=z.dtype)
        total = weighted.sum()
        loss = -(weighted * z.log_softmax(1)).sum() / total
        gradient = torch.autograd.grad(loss, z)[0]
        torch.testing.assert_close(gradient, (weighted.sum(1, keepdim=True) * p - weighted) / total,
                                   rtol=0, atol=1e-12)
        gradients.append(gradient)
        arms[name] = dict(weights=vector, loss=loss.item(), share=(weighted.sum(0) / total).tolist())
    np.testing.assert_allclose(arms["scalar_counts"]["share"], prior["full_weight_share"], atol=1e-12, rtol=0)
    old, new = gradients
    single = labels.sum(1) == 1
    torch.testing.assert_close(F.cosine_similarity(old[single], new[single], dim=1, eps=1e-25),
                               torch.ones_like(old[single, 0]), atol=1e-10, rtol=0)
    return dict(fold=index, epoch=prior["epoch"], fit_pairs=len(pairs), beta=args.beta, scalar_counts=contract["fit_counts"],
                full_counts=counts, arms=arms, gradient_cosine=F.cosine_similarity(old.flatten(), new.flatten(), dim=0).item(),
                gradient_norm_ratio=(new.norm() / old.norm()).item(),
                positive_gradient_sign_changes=(((old * new) < 0) & labels).sum(0).tolist(),
                split_sha256=prior["split_sha256"], scores_sha256=prior["fit_scores_sha256"])


def train_fixed(index, recount):
    port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
             direct_log=True, all_fit_types=True, full_weight_denominator=True, recount_type_weights=recount)


def score_cv(fits):
    pilot = read_json(port.OUT / "native-fit-weight-recount.json")
    assert fits == pilot["folds"]
    folds, test_ids = [], []
    stems = {"scalar": "native-knn-direct-log", "full_weight_sum": "native-knn-all-fit-weight-sum",
             "full_counts": "native-knn-full-count-weights"}
    for fit in fits:
        index = fit["fold"]
        measured = score_pilot(check_denominator=True, check_recount=True, index=index)
        if index == 0:
            assert measured == pilot["pilot"]
        sources = {arm: read_json(port.OUT / f"{stem}-fold{index}.json") for arm, stem in stems.items()}
        old, new = sources["full_weight_sum"], sources["full_counts"]
        assert old["fit_weights"] == fit["arms"]["scalar_counts"]["weights"]
        assert new["type_loss_weights"] == fit["arms"]["full_counts"]["weights"] and new["type_loss_counts"] == fit["full_counts"]
        assert old["code_sha256"] == new["code_sha256"] and old["fit_type_mask_sha256"] == new["fit_type_mask_sha256"]
        assert all(meta["stop_epoch"] == 30 and meta["split_sha256"] == fit["split_sha256"] for meta in sources.values())
        measured["validation_aupr"] = {arm: meta["validation_aupr"] for arm, meta in sources.items()}
        measured["scores_sha256"] = {arm: meta["scores_sha256"] for arm, meta in sources.items()}
        folds.append(measured)
        with np.load(port.OUT / f"r4-fold{index}-seed1234.npz") as split:
            test_ids.append(split["test"])
    with np.load(port.DATA) as data:
        labels = data["Y"].astype(bool)
    ids = np.concatenate(test_ids)
    assert len(ids) == labels.sum() and len(np.unique(ids, axis=0)) == len(ids) and labels[tuple(ids.T)].all()
    means = {}
    for epoch in ("epoch10", "epoch30"):
        means[epoch] = {}
        for arm in stems:
            row = {}
            for pool in ("native_draws", "r4_draws"):
                values = [fold["epochs"][epoch][arm][pool] for fold in folds]
                row[pool] = {metric: float(np.mean([v[metric] for v in values])) for metric in values[0]}
            means[epoch][arm] = row
    return dict(test_triplets=len(ids), folds=folds, mean=means)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("gradient", "train", "score", "train-fold", "cv"))
    parser.add_argument("--fold", type=int, choices=range(5))
    parser.add_argument("--counts", choices=("scalar", "full"))
    cli = parser.parse_args()
    if cli.action == "train-fold":
        if cli.fold is None or cli.counts is None:
            parser.error("train-fold requires --fold and --counts")
        train_fixed(cli.fold, cli.counts == "full")
        raise SystemExit(0)
    if cli.fold is not None or cli.counts is not None:
        parser.error("--fold and --counts apply to train-fold")
    folds = [compare_fit(i) for i in range(5)]
    result = dict(types=port.prep.RELEASE_TYPES, folds=folds)
    if cli.action == "gradient":
        for row in folds:
            print(row["fold"], [row["arms"][a]["share"][1] for a in ("scalar_counts", "full_counts")],
                  row["gradient_cosine"], row["gradient_norm_ratio"])
    elif cli.action == "cv":
        write_json(port.OUT / "native-fit-weight-recount-cv.json", score_cv(folds))
    else:
        if cli.action == "train":
            train_fixed(0, True)
        meta = read_json(port.OUT / "native-knn-full-count-weights-fold0.json")
        assert meta["type_loss_weights"] == folds[0]["arms"]["full_counts"]["weights"]
        assert meta["type_loss_counts"] == folds[0]["full_counts"]
        result["pilot"] = score_pilot(check_denominator=True, check_recount=True)
        old = read_json(port.OUT / "native-knn-fit-denominator-pilot.json")["pilot"]
        for epoch, arms in old["epochs"].items():
            assert all(result["pilot"]["epochs"][epoch][arm] == values for arm, values in arms.items())
        write_json(port.OUT / "native-fit-weight-recount.json", result)
