"""Seal one validation-selected blend per fold, then score paired outer tests."""

import argparse
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

from research_score import (BUNDLE, SEEDS, ap_by_type, concordance, digest,
                            read_json, read_npz, verify_manifest, write_json)

GRID = (0, .05, .10, .20, .35, .50, .75, 1)
TARGET = .01


def logits(scores):
    return logit(np.clip(scores.astype(np.float64), 1e-6, 1 - 1e-6))


def standardized(scores, transform):
    center, scale = transform
    return (logits(scores) - center) / scale


def calibrate(score, truth):
    x, y = score.ravel(), truth.ravel()

    def objective(params):
        slope, intercept = params
        f = slope * x + intercept
        residue = expit(f) - y
        return np.mean(np.logaddexp(0, f) - y * f), np.array([(residue * x).mean(), residue.mean()])

    result = minimize(objective, [1., 0.], jac=True, method="L-BFGS-B",
                      bounds=[(.01, 100.), (None, None)])
    if not result.success:
        raise RuntimeError(result.message)
    return result.x.tolist()


def folds():
    for seed in SEEDS:
        for fold in range(1, 6):
            path = BUNDLE / f"v32-{seed}-{fold}.npz"
            yield path, read_npz(path)


def validation_parameters(labels, data):
    truth = labels[tuple(data["val_pos"].T)]
    raw = data["logistic_val"], data["graph_val"]
    transforms = [[float(logits(s).mean()), float(logits(s).std())] for s in raw]
    assert all(scale > 0 for _, scale in transforms)
    lr, graph = [standardized(s, t) for s, t in zip(raw, transforms)]
    validation = [float(np.nanmean(concordance(truth, (1-a)*lr + a*graph))) for a in GRID]
    # Treat sub-1e-12 numerical differences in the mean as tied.
    index = int(np.flatnonzero(np.max(validation) - validation <= 1e-12)[0])
    alpha = GRID[index]
    return dict(alpha=alpha, validation=validation, scales=transforms,
                base_calibration=calibrate(lr, truth),
                mix_calibration=calibrate((1-alpha)*lr + alpha*graph, truth))


def select(labels):
    selected = {}
    for path, data in folds():
        parameters = validation_parameters(labels, data)
        test = tuple(data["test_pos"].T)
        altered = labels.copy()
        altered[test] = ~altered[test]
        assert parameters == validation_parameters(altered, data), path
        selected[path.stem] = dict(sha256=digest(path), **parameters)
    return dict(grid=list(GRID), threshold=TARGET, mode="retrospective",
                script_sha256=digest(Path(__file__)), folds=selected)


def budget_hits(truth, score, pairs):
    budget = int(np.ceil(.05 * len(truth)))
    hits = []
    for k in range(truth.shape[1]):
        order = np.lexsort((pairs[:, 1], pairs[:, 0], -score[:, k]))
        hits.append(int(truth[order[:budget], k].sum()))
    return np.array(hits)


def paired_summary(pairs, deltas, shape):
    assert deltas.shape == (len(SEEDS), len(pairs))
    delta = deltas.mean(0)
    rng = np.random.default_rng(20261130)
    sampled = []
    for _ in range(2000):
        m, d = [np.bincount(rng.integers(n, size=n), minlength=n) for n in shape]
        w = m[pairs[:, 0]] * d[pairs[:, 1]]
        sampled.append(np.average(delta, weights=w))
    return dict(delta=float(delta.mean()), ci95=np.quantile(sampled, [.025, .975]).tolist())


def score(labels, disease_names, selection):
    assert selection["grid"] == list(GRID) and selection["threshold"] == TARGET
    assert selection["script_sha256"] == digest(Path(__file__))
    names = ("base", "blend", "graph", "prior", "global")
    n_channels = labels.shape[-1]
    aps = {name: [] for name in names}
    hits = {name: np.zeros(n_channels, dtype=int) for name in names}
    values = {name: np.full((len(SEEDS), *labels.shape[:2]), np.nan) for name in names}
    brier = {name: [] for name in ("base", "blend")}
    raw_delta = np.full_like(values["base"], np.nan)
    fold_rows = {}
    for path, data in folds():
        seal = selection["folds"][path.stem]
        assert digest(path) == seal["sha256"]
        index = SEEDS.index(int(path.stem.split("-")[1]))
        pairs = data["test_pos"]
        loc = (index, *pairs.T)
        truth = labels[tuple(pairs.T)]
        lr, graph = [standardized(data[key], t) for key, t in zip(
            ("logistic_test", "graph_test"), seal["scales"])]
        alpha = seal["alpha"]
        mix = (1-alpha)*lr + alpha*graph
        points = (lr, mix, graph, data["prior_test"], data["global_test"])
        for name, s in zip(names, points):
            values[name][loc] = concordance(truth, s)
            aps[name].append(ap_by_type(truth, s))
            hits[name] += budget_hits(truth, s, pairs)
        for name, s, key in (("base", lr, "base_calibration"), ("blend", mix, "mix_calibration")):
            slope, intercept = seal[key]
            brier[name].append(float(((expit(slope*s + intercept) - truth)**2).mean()))
        raw_delta[loc] = concordance(truth, data["logistic_test"]) - concordance(truth, data["graph_test"])
        fold_rows[path.stem] = {name: float(np.nanmean(values[name][loc])) for name in names}
    eligible = labels.any(2) & ~labels.all(2)
    pairs = np.argwhere(eligible)
    assert len(pairs) == 8711
    support = labels.sum((0, 1)) * len(SEEDS)
    methods = {}
    for name in names:
        ap = np.mean(aps[name], axis=0)
        arr = values[name][:, eligible]
        assert np.isfinite(arr).all()
        methods[name] = dict(concordance=float(arr.mean()), macro_ap=float(ap.mean()), ap=ap.tolist(),
                             top5_hits=hits[name].tolist(), top5_recall=(hits[name]/support).tolist())
        if name in brier:
            methods[name]["brier"] = float(np.mean(brier[name]))
    delta = (values["blend"] - values["base"])[:, eligible]
    summary = paired_summary(pairs, delta, labels.shape[:2])
    rare = np.argsort(support)[:2]
    counts = labels[..., rare].sum((0, 2))
    omitted = np.lexsort((np.arange(len(counts)), -counts))[:5]
    sensitivity = [
        dict(disease_id=int(i), disease=str(disease_names[i]), rare_labels=int(counts[i]),
             delta=float(delta[:, pairs[:, 1] != i].mean())) for i in omitted
    ]
    return dict(methods=methods, per_fold=fold_rows, primary=summary,
                threshold=TARGET, advance=summary["delta"] >= TARGET,
                historical_logistic_minus_graph=paired_summary(pairs, raw_delta[:, eligible], labels.shape[:2]),
                sensitivity=sensitivity)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["select", "score"])
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    verify_manifest()
    meta = read_npz(BUNDLE / "v32-labels.npz")
    if args.mode == "select":
        write_json(args.selection, select(meta["labels"]))
    else:
        if args.output is None:
            parser.error("--output is required for score")
        result = score(meta["labels"], meta["disease"], read_json(args.selection))
        write_json(args.output, dict(result, selection_sha256=digest(args.selection)))


if __name__ == "__main__":
    main()
