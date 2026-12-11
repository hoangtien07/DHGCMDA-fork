"""Apply a versioned TDRC triplet metric to three explicit DHGCMDA score mappings."""
import sys
from types import SimpleNamespace

import numpy as np

from audit_release import REVISION
from check_release_anchors import triplets
from clean_protocol import load_module
from figure4b_v20_population import DATA, OUT
from research_score import HERE, digest, mean, read_json, write_json


TDRC = HERE.parent / "faithful_repro/lit/TDRC"
HEADS = ("existence", "type", "joint")


def score(evaluator, truth, values):
    metrics = evaluator.get_metrics(np.asmatrix(truth), np.asmatrix(values))
    return dict(zip(("aupr", "auc", "f1_best_test"), map(float, metrics[:3]), strict=True))


def c1_scores(evaluator, labels):
    folds = []
    for fold in range(1, 6):
        archive = HERE / f"evidence/cpu-plan/c1-cpu/fold_{fold}.npz"
        with np.load(archive) as data:
            pairs = np.vstack([data["test_pos"], data["test_neg"]])
            outputs = np.vstack([data["score_pos"], data["score_neg"]])
            pos = data["test_pos"]
            target = data["truth_pos"].astype(int)
            assert np.all((target >= 1) & (target <= 4))
            assert np.all(labels[pos[:, 0], pos[:, 1], target - 1] == 1)
            assert not labels[tuple(data["test_neg"].T)].any() and not data["truth_neg"].any()
        assert len(np.unique(pairs, axis=0)) == len(pairs) and outputs.shape == (len(pairs), 5)
        assert np.all((outputs >= 0) & (outputs <= 1))
        np.testing.assert_allclose(outputs[:, 1:].sum(1), 1, atol=3*np.finfo(outputs.dtype).eps, rtol=0)
        # Packing only held-out pairs keeps every sampled score out of the pair-CV fit rows.
        y = labels[tuple(pairs.T)][:, None, :].astype(int)
        positive = np.where(y == 1)
        ex = np.broadcast_to(outputs[:, None, :1], y.shape)
        types = outputs[:, None, 1:]
        tensors = dict(existence=ex, type=types, joint=ex * types)
        # Compare each recorded type to each unrecorded type of the very same pair.
        rows, present, absent = np.where((y[:, 0, :, None] == 1) & (y[:, 0, None, :] == 0))
        within = {}
        for head, tensor in tensors.items():
            a, b = tensor[rows, 0, present], tensor[rows, 0, absent]
            within[head] = float(np.mean((a > b) + 0.5 * (a == b)))
        assert within["existence"] == 0.5
        coordinates = np.arange(y.size).reshape(y.shape)
        draws = []
        for seed in range(10):
            # Ask the original sampler for its ordered coordinates and labels once for all mappings.
            capture = SimpleNamespace(get_metrics=lambda truth, ids: (np.asarray(truth).ravel(), np.asarray(ids).ravel()))
            truth, ids = type(evaluator).cv_tensor_model_evaluate(capture, y, coordinates, positive, seed)
            np.testing.assert_array_equal(truth, y.ravel()[ids])
            np.testing.assert_array_equal(truth, np.repeat([0, 1], len(positive[0])))
            draws.append({k: score(evaluator, truth, v.ravel()[ids]) for k, v in tensors.items()})
            if seed == 0:
                native = evaluator.cv_tensor_model_evaluate(y, tensors["joint"], positive, seed)
                np.testing.assert_array_equal(native[:3], list(draws[-1]["joint"].values()))
        folds.append(dict(fold=fold-1, archive_sha256=digest(archive), positive_triplets=len(positive[0]),
                          within_pair_contrasts=len(rows), within_pair_concordance=within,
                          zero_triplet_pool=int((y == 0).sum()), mean={k: mean([d[k] for d in draws]) for k in HEADS}))
    return dict(folds=folds, mean={k: mean([f["mean"][k] for f in folds]) for k in HEADS},
                within_pair_fold_mean=mean([f["within_pair_concordance"] for f in folds]))


def r4_scores(evaluator, record):
    folds = []
    for f in record["folds"]:
        results = {}
        with np.load(OUT / f["sources"]["full"]["archive"]) as z:
            positives, negatives = z["test"], z["test_negs"]
            assert negatives.shape == (10, *positives.shape)
        truth = np.repeat([0, 1], len(positives))
        raw_head_check = {}
        for arm, source in f["sources"].items():
            path = OUT / source["tensor"]
            assert digest(path) == source["tensor_sha256"]
            assert digest(OUT / source["archive"]) == source["archive_sha256"]
            with np.load(OUT / source["archive"]) as stored:
                np.testing.assert_array_equal(stored["test"], positives)
                np.testing.assert_array_equal(stored["test_negs"], negatives)
            tensor = np.load(path)
            mass = tensor.sum(axis=2, dtype=np.float64)
            if source["archive"] == f"r4-fold{f['fold']}-seed1234.npz":
                with np.load(OUT / source["archive"]) as ids, np.load(OUT / f"r4-fold{f['fold']}-heads.npz") as raw:
                    m, d, k = np.vstack([ids["val"], ids["val_neg"], positives, ids["test_neg"],
                                         negatives.reshape(-1, 3)]).T
                    for key, reconstructed in (("existence", mass[m, d]), ("type_score", tensor[m, d, k] / mass[m, d])):
                        np.testing.assert_allclose(reconstructed, raw[key], rtol=0, atol=1e-6)
                        raw_head_check[key] = float(np.max(np.abs(reconstructed - raw[key])))
            draws = []
            for neg in negatives:
                m, d, k = np.vstack([neg, positives]).T
                joint, ex = tensor[m, d, k], mass[m, d]
                assert np.all(ex > 0)
                draws.append({h: score(evaluator, truth, v) for h, v in zip(HEADS, (ex, joint/ex, joint), strict=True)})
            results[arm] = {h: mean([d[h] for d in draws]) for h in HEADS}
        delta = {h: {k: v-results["full"][h][k] for k, v in results["direct"][h].items()} for h in HEADS}
        folds.append(dict(fold=f["fold"], epoch=f["common_epoch"], **results, delta=delta,
                          full_raw_head_check_max_abs=raw_head_check))
    return dict(folds=folds, mean={arm: {h: mean([f[arm][h] for f in folds]) for h in HEADS}
                                  for arm in ("full", "direct", "delta")})


def main():
    hashes = {name: digest(TDRC / name) for name in ("experiments.py", "method.py")}
    assert list(hashes.values()) == ["0742c4e78e3eac1bf06e3622aca8b320b67c96cd204d1d36f380b89c59fb8b70",
                                     "74d8025ca09276285a751e53875aa54b46a535cbb27ac24d78ff95e285036493"]
    sys.path.insert(0, str(TDRC))
    cls = load_module(TDRC / "experiments.py", "tdrc_original").Experiments
    evaluator = cls.__new__(cls)
    with np.load(DATA) as z:
        labels = z["Y"]
        names = z["type_names"].tolist()
    assert names == ["circulation", "epigenetics", "target", "genetics"]
    assert set(map(tuple, np.argwhere(labels == 1) + 1)) == triplets("")
    source = OUT / "fig4b-hgt-common-negative-populations.json"
    population = read_json(source)
    result = dict(release=REVISION, tdrc_commit="1de1a878f5d79d3676ecf66f3b2329c3c90e5796", tdrc_sha256=hashes,
                  labels_sha256=digest(DATA), r4_source_sha256=digest(source), type_order=names,
                  c1_protocol="Native triplet draws over held-out pair-CV rows, recorded type truth, exact release channels",
                  r4_protocol="Frozen common epochs and ten archived balanced draws; mass and conditional type recovered from joint tensor",
                  c1=c1_scores(evaluator, labels), r4={s: r4_scores(evaluator, r) for s, r in population["seeds"].items()})
    write_json(OUT / "fig4b-tdrc-score-contract.json", result)


if __name__ == "__main__":
    main()
