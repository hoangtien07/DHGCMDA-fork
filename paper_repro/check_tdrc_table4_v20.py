"""Compare TDRC's published triplet CV code with B7 on the same HMDD inputs."""
import contextlib
import os
import sys
from types import SimpleNamespace
from zipfile import ZipFile

import numpy as np

from check_triplet_score_contract import TDRC
from figure4b_v20_population import DATA, OUT
from research_score import digest, mean, read_json, write_json

sys.path[:0] = [str(TDRC), str(TDRC.parents[1] / "code")]
import faithful
from data import GetData
from experiments import Experiments
from tdrc_baseline import predict_with_iteration_stats


KEYS = ("aupr", "auc", "f1")
ARCHIVE = TDRC.parents[1] / "results_r5/B7_tdrc_v2.0_triplet_s1234.json"


def functional(mask, disease):
    # With symmetric nonnegative similarities, each direction uses the best
    # match to each miRNA's training diseases; empty sets contribute zero.
    assert np.array_equal(disease, disease.T) and np.isfinite(disease).all() and disease.min() >= 0
    semantic = disease.copy()
    np.fill_diagonal(semantic, 1)  # GetData applies this only for functional similarity.
    best = np.zeros(mask.shape)
    for i in np.flatnonzero(mask.any(1)):
        best[i] = semantic[mask[i]].max(axis=0)
    matches = best @ mask.T
    degree = mask.sum(1)
    counts = degree[:, None] + degree
    sim = np.divide(matches + matches.T, counts, out=np.zeros_like(matches), where=counts > 0)
    np.fill_diagonal(sim, 0)
    # Include the highest degree and an empty row when available.
    sample = np.unique([*range(8), degree.argmax(), degree.argmin()])
    obj = SimpleNamespace(miRNA_num=len(sample), dis_num=mask.shape[1], dis_sim=np.asmatrix(disease))
    with np.errstate(invalid="ignore"):
        ref = GetData.get_functional_sim(obj, mask[sample].astype(float))
    np.testing.assert_allclose(sim[np.ix_(sample, sample)], ref, atol=1e-14, rtol=0)
    return np.asmatrix(sim)


def run(data_path=DATA, archive_path=ARCHIVE, out=OUT, version="v20"):
    with np.load(data_path) as data:
        y = data["Y"].astype(float)
        disease = data["sim_d2"].astype(float)
    archive = read_json(archive_path)
    args = SimpleNamespace(**archive["args"])
    b7 = faithful.make_splits(y, args, np.random.default_rng(args.seed))
    evaluator = Experiments.__new__(Experiments)
    # Extract the shuffled zero IDs using the upstream sampler itself.
    flat = np.arange(y.size, dtype=np.int32).reshape(y.shape)
    positive = np.argwhere(y == 1)
    np.random.RandomState(0).shuffle(positive)
    width = len(positive) // 5
    native_tests = np.split(positive, [i * width for i in range(1, 5)])
    probe = tuple(native_tests[-1].T)
    capture = SimpleNamespace(get_metrics=lambda truth, ids: np.asarray(ids).ravel())
    native_neg = np.stack([Experiments.cv_tensor_model_evaluate(capture, y, flat, probe, i)[:len(probe[0])]
                           for i in range(10)])
    assert not y.ravel()[native_neg].any()
    saved, rows, native_predictions = {}, [], []
    for mode in ("b7", "native"):
        folds = [part["test"] for part in b7] if mode == "b7" else native_tests
        np.testing.assert_array_equal(np.sort(np.concatenate([flat[tuple(a.T)] for a in folds])), flat[y == 1])
        for fold, test in enumerate(folds):
            print(f"{mode} fold {fold + 1}/5", flush=True)
            train = y.copy()
            train[tuple(test.T)] = 0
            mi = functional(train.any(2), disease)
            with open(os.devnull, "w") as sink, contextlib.redirect_stdout(sink):
                tensor, stats, params = predict_with_iteration_stats(train, np.asmatrix(disease), mi, 500)
            assert params == archive["tdrc_params"] and stats["converged"] and np.isfinite(tensor).all()
            pos = flat[tuple(test.T)]
            pools = dict(native=native_neg[:, :len(pos)])
            if mode == "b7":
                pools["b7"] = flat[tuple(b7[fold]["test_negs"].transpose(2, 0, 1))]
            else:
                native_predictions.append((pos, tensor))
            pre = f"{mode}_{fold}"
            saved[pre + "_pos"] = pos
            saved[pre + "_pos_scores"] = tensor.ravel()[pos]
            metrics = {}
            for sampler, draws in pools.items():
                assert draws.shape == (10, len(pos)) and not y.ravel()[draws].any()
                saved[pre + "_" + sampler + "_neg"] = draws
                saved[pre + "_" + sampler + "_scores"] = tensor.ravel()[draws]
                native_rows, b7_rows = [], []
                for ids in draws:
                    ordered = np.r_[ids, pos]
                    truth, scores = y.ravel()[ordered], tensor.ravel()[ordered]
                    native = evaluator.get_metrics(np.asmatrix(truth), np.asmatrix(scores))
                    native_rows.append(dict(zip(KEYS, map(float, native[:3]))))
                    b7_result = faithful.evaluate(pos, ids, lambda indices: tensor.ravel()[indices])
                    b7_rows.append({k: b7_result[k] for k in KEYS})
                metrics[sampler] = dict(native=mean(native_rows), b7=mean(b7_rows))
            row = dict(split=mode, fold=fold, positives=len(test), iterations=stats["iterations"], metrics=metrics)
            if mode == "b7":
                old = archive["folds"][fold]
                row["archive_delta"] = {k: metrics["b7"]["b7"][k] - old[k] for k in KEYS}
                row["archive_iterations"] = old["iterations"]
                print("  archive differences", row["archive_delta"], flush=True)
            rows.append(row)

    # Replay the actual native CV loop. Check the complete training mask before
    # supplying its corresponding prediction and compare all three reported metrics.
    upstream = Experiments(SimpleNamespace(type_tensor=y, dis_sim=disease, get_functional_sim=lambda mask: [[0.]]),
                           r=4, alpha=0.125, beta=0.25, lam=0.001)
    def replay(train, *args, **kwargs):
        pos, tensor = next(predictions)
        np.testing.assert_array_equal(np.flatnonzero((train != y).ravel()), np.sort(pos))
        return tensor
    predictions = iter(native_predictions)
    upstream.model = lambda: replay
    rounded = upstream.CV_triplet()[0, :3]
    summary = {}
    for row in rows:
        for sampler, scorers in row["metrics"].items():
            for scorer, values in scorers.items():
                summary.setdefault(f"{row['split']}_{sampler}_{scorer}", []).append(values)
    summary = {k: mean(v) for k, v in summary.items()}
    np.testing.assert_array_equal(rounded, np.round(list(summary["native_native_native"].values()), 4))
    scores_path = out / f"tdrc-triplet-{version}-scores.npz"
    np.savez_compressed(scores_path, **saved)
    published = {"v20": dict(aupr=.9085, auc=.8973, f1=.8578), "v32": dict(aupr=.9059, auc=.8962, f1=.8309)}
    return dict(dataset_sha256=digest(data_path), shape=list(y.shape), flat_id_order="C: miRNA, disease, type",
                sources={p.name: digest(p) for p in (archive_path, TDRC/"method.py", TDRC/"experiments.py",
                         TDRC/"data.py", TDRC.parents[1]/"code/faithful.py", TDRC.parents[1]/"code/tdrc_baseline.py")},
                params=params, scores_sha256=digest(scores_path), published=published[version],
                native_cv_rounded=rounded.tolist(), order="split_sampler_scorer", summary=summary, folds=rows)


def zero_missing_cv(data, missing):
    """Independent convention: no disease similarity contribution from a missing entry."""
    raw = np.asarray(data.dis_sim)
    assert not np.isinf(raw).any()
    data.dis_sim = np.asmatrix(np.where(np.isnan(raw), 0, raw))
    result = distributed_cv(data, OUT / "tdrc-datav2-zero-scores.npz", missing)
    return dict(archive_sha256=digest(TDRC / "datav2.zip"), **result)


def distributed_cv(data, scores_path, missing=None):
    y = data.type_tensor
    params = dict(r=4, alpha=.125, beta=.25, lam=.001)
    evaluator = Experiments(data, **params)
    flat = np.arange(y.size, dtype=np.int32).reshape(y.shape)
    capture = SimpleNamespace(get_metrics=lambda truth, ids: np.asarray(ids).ravel())
    rows, saved = [], {}
    def fit(train, sd, sm, **options):
        with open(os.devnull, "w") as sink, contextlib.redirect_stdout(sink):
            prediction, stats, used = predict_with_iteration_stats(train, sd, sm, options["max_iter"])
        assert used == options and stats["converged"] and np.isfinite(prediction).all()
        rows.append(dict(iterations=stats["iterations"], draws=[]))
        saved[f"fold{len(rows)}_pos"] = np.flatnonzero(y != train)
        return prediction
    def evaluate(labels, tensor, test, seed):
        ids = Experiments.cv_tensor_model_evaluate(capture, labels, flat, test, seed)
        truth, scores = y.ravel()[ids], tensor.ravel()[ids]
        n = len(test[0])
        np.testing.assert_array_equal(np.sort(ids[n:]), saved[f"fold{len(rows)}_pos"])
        np.testing.assert_array_equal(truth, np.repeat([0, 1], n))
        metrics = Experiments.cv_tensor_model_evaluate(evaluator, labels, tensor, test, seed)
        np.testing.assert_array_equal(evaluator.get_metrics(np.asmatrix(truth), np.asmatrix(scores)), metrics)
        stem = f"fold{len(rows)}_draw{seed}"
        saved[stem + "_ids"], saved[stem + "_scores"] = ids, scores
        rows[-1]["draws"].append(dict(zip(KEYS, map(float, metrics[:3]))))
        return metrics
    evaluator.model = lambda: fit
    evaluator.cv_tensor_model_evaluate = evaluate
    with np.errstate(invalid="ignore"):
        rounded = evaluator.CV_triplet()[0, :3]
    all_pos = np.sort(np.concatenate([saved[f"fold{i}_pos"] for i in range(1, 6)]))
    np.testing.assert_array_equal(all_pos, np.flatnonzero(y))
    for i, row in enumerate(rows, 1):
        row["mean"] = mean(row.pop("draws"))
        if missing is not None:
            diseases = np.unravel_index(saved[f"fold{i}_pos"], y.shape)[1]
            row["test_pos_missing_disease"] = int(missing[diseases].sum())
    overall = mean([row["mean"] for row in rows])
    np.testing.assert_array_equal(np.round(list(overall.values()), 4), rounded)
    np.savez_compressed(scores_path, **saved)
    similarity = {} if missing is None else dict(unknown_similarity="zero after GetData diagonal handling")
    return dict(shape=list(y.shape), positives=len(all_pos),
                params={**params, "tol": 1e-6, "max_iter": 500}, **similarity,
                split="Experiments.CV_triplet seed 0; ten native balanced draws per fold", flat_id_order="C: miRNA, disease, type",
                scores_sha256=digest(scores_path), folds=rows, mean=overall, rounded=rounded.tolist())


def distributed_data(zero_missing=False):
    path = TDRC / "datav2.zip"
    prefix = "datav2.0/datav2.0/"
    with ZipFile(path) as z:
        types = []
        for k in range(1, 5):
            with z.open(prefix + f"Type{k}_matrix.csv") as src:
                types.append(np.loadtxt(src, delimiter=","))
        with z.open(prefix + "semantic_similarity_matrix.txt") as src:
            disease = np.loadtxt(src)
    y = np.stack(types, axis=2)
    assert y.shape == (324, 169, 4) and np.isin(y, (0, 1)).all() and y.sum() == 1675
    data = GetData.__new__(GetData)
    data.miRNA_num, data.dis_num = y.shape[:2]
    data.type_tensor = y
    # Follow the diagonal handling in the distributed GetData loader.
    data.dis_sim = np.asmatrix(disease - np.diag(disease.diagonal()))
    missing = np.isnan(disease).all(1)
    np.testing.assert_array_equal(np.isnan(disease), missing[:, None] | missing[None, :])
    if zero_missing:
        return zero_missing_cv(data, missing)
    with ZipFile(path) as z:
        names = z.read(prefix + "disease_name_of_type_data.txt").decode().splitlines()
    positive = np.argwhere(y == 1)
    np.random.RandomState(0).shuffle(positive)
    test = positive[:len(positive) // 5]
    train = y.copy()
    train[tuple(test.T)] = 0
    # Exercise the first native fold through its 500-iteration limit. A rank
    # metric on nonfinite predictions would have no meaningful interpretation.
    with np.errstate(invalid="ignore"), open(os.devnull, "w") as sink, contextlib.redirect_stdout(sink):
        mi = data.get_functional_sim(train.any(2).astype(float))
        tensor, stats, params = predict_with_iteration_stats(train, data.dis_sim, np.asmatrix(mi), 500)
    assert not np.isfinite(tensor).any() and not stats["converged"] and stats["iterations"] == 500
    return dict(archive_sha256=digest(path), shape=list(y.shape), positives=int(y.sum()),
                missing_disease_similarity_cells=int(np.isnan(disease).sum()),
                missing_diseases=[names[i] for i in np.flatnonzero(missing)],
                positives_on_missing_diseases=int(y[:, missing, :].sum()), params=params,
                fold0=dict(held_out=len(test), iterations=stats["iterations"],
                           finite_mirna_similarity_cells=int(np.isfinite(mi).sum()),
                           finite_predictions=int(np.isfinite(tensor).sum()), predictions=tensor.size),
                disease_sim_diagonal="zeroed by subtracting diagonal as in GetData; NaN stays NaN")


if __name__ == "__main__":
    if sys.argv[1:] == ["--v32"]:
        from check_r4_tdrc_v32_axes import DATA as V32_DATA, OUT as V32_OUT
        baseline = ARCHIVE.with_name("B7_tdrc_v3.2_ref_MDAv3.2-3_triplet_s1234.json")
        write_json(V32_OUT / "tdrc-triplet-v32.json", run(V32_DATA, baseline, V32_OUT, "v32"))
    elif sys.argv[1:] == ["--distributed-data"]:
        write_json(OUT / "tdrc-datav2-triplet.json", distributed_data())
    elif sys.argv[1:] == ["--distributed-data-zero"]:
        write_json(OUT / "tdrc-datav2-zero.json", distributed_data(zero_missing=True))
    elif not sys.argv[1:]:
        write_json(OUT / "tdrc-triplet-v20.json", run())
    else:
        raise SystemExit("usage: check_tdrc_table4_v20.py [--v32 | --distributed-data | --distributed-data-zero]")
