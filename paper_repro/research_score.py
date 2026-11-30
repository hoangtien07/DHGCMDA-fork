"""Rescore the archived pair predictions and the post-review evidence bundle."""

import argparse
import ast
import hashlib
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from sklearn.metrics import auc, average_precision_score, f1_score, precision_recall_curve, roc_curve

HERE = Path(__file__).resolve().parent
HISTORY = HERE / "evidence" / "cpu-plan"
BUNDLE = HERE / "evidence" / "post-review"
RUNS = ("c1-cpu", "c2-cpu", "v32-K_star-1234-cpu", "v32-T_star-1234-cpu")
SEEDS = (1234, 42, 2025)
REF_FOLDS = HERE.parent / "faithful_repro/independent_v32_outer_refit_20261117/evaluation"
SPLD = HERE.parent / "forensics/spld_recovered/SPLDHyperAWNTF/expriment.py"


def digest(path):
    if path.suffix in {".py", ".md"}:
        return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def read_npz(path):
    with np.load(path, allow_pickle=False) as data:
        return dict(data)


def mean(rows):
    return {key: float(np.mean([row[key] for row in rows])) for key in rows[0]}


def harmonic(p, r):
    return 2 * p * r / (p + r) if p + r else 0.0


def binary(truth, scores, drop_intermediate=True):
    fpr, tpr, thresholds = roc_curve(truth, scores, drop_intermediate=drop_intermediate)
    p, r, _ = precision_recall_curve(truth, scores)
    tp = np.rint(tpr * truth.sum())
    fp = np.rint(fpr * (~truth).sum())
    f1 = 2 * tp / (truth.sum() + tp + fp + 1e-7)
    best = f1.argmax()
    return dict(auc=float(auc(fpr, tpr)), aupr=float(auc(r, p)), f1=float(f1[best]),
                precision=float(tp[best] / (tp[best] + fp[best] + 1e-7)),
                recall=float(tp[best] / (truth.sum() + 1e-7)),
                threshold=float(thresholds[best]))


def release_fold(data):
    truth = data["truth_pos"].astype(int).ravel()
    scores = data["score_pos"]
    predicted = scores[:, 1:].argmax(1) + 1
    hit = predicted == truth
    p = hit.mean()
    r = np.mean([hit[truth == k].mean() for k in np.unique(truth)])
    eligible = np.flatnonzero(data["truth_neg"].ravel() == 0)
    target = np.repeat([True, False], len(truth))
    rows, maxima = [], []
    for seed in range(5):
        sample = np.random.RandomState(seed).permutation(eligible)[:len(truth)]
        assert len(sample) == len(truth)
        points = np.r_[scores[:, 0], data["score_neg"][sample, 0]]
        rows.append(binary(target, points))
        maxima.append(binary(target, points, drop_intermediate=False)["f1"])
    return dict(top1=dict(precision=float(p), recall=float(r), f1=float(harmonic(p, r))),
                binary=mean(rows), binary_max_f1=float(np.mean(maxima)), draws=rows,
                n_pos=len(truth), n_neg_pool=len(eligible),
                n_neg_per_draw=len(truth))


def scalar_recall_bound(folds, precision=0.7915):
    """Relax errors into the largest multi-hot class support in each equal fold."""
    sizes = [len(y) for y in folds]
    assert len(set(sizes)) == 1
    errors = sum(sizes) - int(np.floor((precision + 0.00005) * sum(sizes)))
    penalty = 0.0
    for support, size in sorted(zip([int(y.sum(0).max()) for y in folds], sizes), reverse=True):
        assigned = min(size, errors)
        penalty += assigned / support
        errors -= assigned
    assert errors == 0
    return 1 - penalty / (len(folds) * folds[0].shape[1])


def reproduction(labels):
    results = {}
    for name in RUNS:
        directory = HISTORY / name
        folds = [read_npz(directory / f"fold_{i}.npz") for i in range(1, 6)]
        reports = [release_fold(fold) for fold in folds]
        pairs = np.concatenate([fold["test_pos"] for fold in folds])
        assert len(np.unique(pairs, axis=0)) == len(pairs)
        expected = read_json(directory / "completion.json")
        b = mean([row["binary"] for row in reports])
        top = mean([row["top1"] for row in reports])
        for key in ("auc", "aupr", "f1", "precision", "recall"):
            np.testing.assert_allclose(b[key], expected["binary"][key], atol=2e-7, rtol=0)
        key = "top1_five_types" if name.startswith("v32") else "top1"
        for metric, value in top.items():
            np.testing.assert_allclose(value, expected[key]["top1_" + metric], atol=1e-10)
        result = dict(unique_positive_pairs=len(pairs), binary=b, top1=top, folds=reports,
                      binary_max_f1=float(np.mean([row["binary_max_f1"] for row in reports])))
        if name.startswith("v32"):
            assert len(pairs) == 7855
            truth = [labels[tuple(fold["test_pos"].T)] for fold in folds]
            for y, fold in zip(truth, folds):
                np.testing.assert_array_equal((y * np.arange(1, 6)).max(axis=1), fold["truth_pos"])
            result["scalar_macro_recall_upper_bound"] = scalar_recall_bound(truth)
            result["fold_max_multihot_class_support"] = [int(y.sum(0).max()) for y in truth]
        results[name] = result
    for name, run, values in (
        ("table4_v20_printed", "c1-cpu", (.9669, .9738, .9278)),
        ("table4_v20_swapped", "c1-cpu", (.9738, .9669, .9278)),
        ("table4_v32_printed", "v32-K_star-1234-cpu", (.9181, .9271, .8674)),
        ("table4_v32_swapped", "v32-K_star-1234-cpu", (.9271, .9181, .8674)),
    ):
        delta = {k: results[run]["binary"][k] - v for k, v in zip(("auc", "aupr", "f1"), values)}
        results[name] = dict(delta=delta, max_abs=max(abs(v) for v in delta.values()))
    assert results["table4_v20_printed"]["max_abs"] < .01
    assert results["table4_v20_swapped"]["max_abs"] < .01
    ref = [read_npz(REF_FOLDS / f"fold{i}_seed1234_static.npz")["pairs"] for i in range(5)]
    np.testing.assert_array_equal(np.unique(np.concatenate(ref), axis=0), np.argwhere(labels.any(2)))
    full_bound = scalar_recall_bound([labels[tuple(p.T)] for p in ref])
    assert round(full_bound, 4) == .9123
    results["full_reference_partition"] = dict(fold_sizes=[len(p) for p in ref], bound=full_bound)
    return results


def concordance(truth, scores):
    """One mean per pair. NaN marks a pair without a recorded/unrecorded comparison."""
    comparable = truth[:, :, None] & ~truth[:, None, :]
    above = scores[:, :, None] > scores[:, None, :]
    tied = scores[:, :, None] == scores[:, None, :]
    denominator = comparable.sum((1, 2))
    points = ((above + .5 * tied) * comparable).sum((1, 2))
    return np.divide(points, denominator, out=np.full(len(truth), np.nan), where=denominator > 0)


def ap_by_type(truth, scores):
    return average_precision_score(truth, scores, average=None)


def spld_metrics(truth, scores):
    predicted = np.argsort(scores, axis=1)[:, -1]
    hits = truth[np.arange(len(truth)), predicted]
    p, r = hits.mean(), hits.sum() / truth.sum()
    return dict(precision=float(p), micro_recall=float(r),
                pair_recall=float(np.mean(hits / truth.sum(1))), harmonic=float(harmonic(p, r)))


def fixtures():
    truth = np.array([[1, 0, 0, 0, 0], [1, 1, 0, 0, 0],
                      [1, 1, 1, 1, 1], [0, 0, 0, 0, 0]], dtype=bool)
    scores = np.array([[2, 2, 1, 0, 0], [3, 1, 2, 0, 0], [0, 1, 2, 3, 4], [0, 1, 2, 3, 4]])
    np.testing.assert_allclose(concordance(truth, scores), [.875, 5/6, np.nan, np.nan])
    # Same arithmetic as the recovered loop, with two unequal label counts.
    recovered = spld_metrics(truth[[1, 2]], scores[[1, 2]])
    np.testing.assert_allclose(list(recovered.values()), [1, 2/7, .35, 4/9])
    # Run the recovered CV/evaluator with fixed predictions in place of tensor fitting.
    source = ast.parse(SPLD.read_text(encoding="utf-8"))
    cls = next(node for node in source.body if isinstance(node, ast.ClassDef))
    scope = dict(np=np, math=math, tl=SimpleNamespace(tensor=np.asarray))
    exec(compile(ast.Module(body=[cls], type_ignores=[]), str(SPLD), "exec"), scope)
    fixture = scope[cls.name].__new__(scope[cls.name])
    fixture.mir_dis_data = SimpleNamespace(type_tensor=truth[[0, 1, 2, 0, 1]].reshape(5, 1, 5),
                                           mi_sim=np.eye(5), dis_sim=np.eye(1))
    fixture.parameters = dict.fromkeys(("r", "alpha", "beta", "lam_t", "lam_c"), 1)
    fixture.model = lambda: lambda *args, **kwargs: scores[[0, 1, 2, 0, 1]].reshape(5, 1, 5)
    # One pair each fold. The tie in row 0 is assigned to the last argsort column.
    np.testing.assert_allclose(fixture.CV_type(), [.6, .24, .24])


def ranking():
    meta = read_npz(BUNDLE / "v32-labels.npz")
    labels = meta["labels"]
    assert meta["channels"].tolist() == ["circulation", "epigenetics", "target", "genetics", "tissue"]
    assert labels.shape == (411, 271, 5) and labels.sum() == 11748
    positive = np.argwhere(labels.any(2))
    assert len(positive) == 8735 and labels.all(2).sum() == 24
    methods = ["logistic", "prior", "spld", "global", "graph", "simplified", "clean"]
    rows = {name: [] for name in methods}
    spld = []
    better = 0
    for seed in SEEDS:
        tests = []
        for fold in range(1, 6):
            data = read_npz(BUNDLE / f"v32-{seed}-{fold}.npz")
            pairs = data["test_pos"]
            tests.extend(map(tuple, pairs))
            truth = labels[tuple(pairs.T)]
            for method in methods:
                points = data[method + "_test"]
                c = concordance(truth, points)
                rows[method].append((np.nansum(c), np.isfinite(c).sum(), ap_by_type(truth, points)))
            better += rows["logistic"][-1][0] > rows["graph"][-1][0]
            spld.append(spld_metrics(truth, data["spld_test"]))
        assert sorted(tests) == list(map(tuple, positive))
    result = {}
    for name, values in rows.items():
        assert sum(n for _, n, _ in values) == 3 * 8711
        per_type = np.mean([ap for _, _, ap in values], axis=0)
        result[name] = dict(concordance=float(sum(c for c, _, _ in values) / (3 * 8711)),
                            macro_ap=float(per_type.mean()), ap=per_type.tolist())
    assert round(result["logistic"]["concordance"], 4) == .8373
    assert round(result["graph"]["concordance"], 4) == .7218
    return dict(positive=len(positive), eligible=8711, logistic_wins=int(better), methods=result,
                spld_evaluator=mean(spld), spld_control=spld_control())


def spld_control():
    results = {}
    for version in ("v20", "v32"):
        labels = read_npz(BUNDLE / f"{version}-labels.npz")["labels"]
        top, existence = [], []
        for seed in SEEDS:
            for fold in range(1, 6):
                data = read_npz(BUNDLE / f"{version}-{seed}-{fold}.npz")
                p, n = map(len, (data["val_pos"], data["test_pos"]))
                val, test = np.split(data["spld_existence"], [2*p])
                val_y = np.repeat([True, False], p)
                test_y = np.repeat([True, False], n)
                ps, rs, thresholds = precision_recall_curve(val_y, val)
                best = np.argmax(2 * ps[:-1] * rs[:-1] / (ps[:-1] + rs[:-1]))
                threshold = thresholds[best]
                row = binary(test_y, test)
                existence.append(dict(auc=row["auc"], ap=float(average_precision_score(test_y, test)),
                                      f1=float(f1_score(test_y, test >= threshold))))
                top.append(spld_metrics(labels[tuple(data["test_pos"].T)], data["spld_test"]))
        results[version] = dict(top1=mean(top), existence=mean(existence))
    return results


def verify_manifest():
    for path, expected in read_json(BUNDLE / "manifest.json")["files"].items():
        actual = digest(HERE.parent / path)
        if actual != expected:
            raise ValueError(f"SHA-256 differs: {path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    verify_manifest()
    fixtures()
    report = reproduction(read_npz(BUNDLE / "v32-labels.npz")["labels"])
    write_json(args.output, dict(reproduction=report, ranking=ranking()))


if __name__ == "__main__":
    main()
