"""Bound v3.2 macro-recall when each R4 test pair keeps one admissible type."""
import sys
from itertools import permutations, product
from types import SimpleNamespace

import numpy as np

from check_r4_negative_population import ROOT, check_scores
from research_score import HERE, digest, read_json, write_json


def recall(truth, pred, classes):
    support = np.bincount(truth, minlength=classes)
    assert support.min() > 0
    tp = np.bincount(truth[truth == pred], minlength=classes)
    return float(np.mean(tp / support))


def enumerate_choices(truth, pred, orders):
    classes = truth.shape[1]
    hit = truth[np.arange(len(pred)), pred]
    assert truth[truth.sum(axis=1) == 1].any(axis=0).all()
    regular, oracle = [], []
    for order in orders:
        scalar = order[np.argmax(truth[:, order], axis=1)]
        regular.append(recall(scalar, pred, classes))
        # First take every possible hit, then allocate false negatives by this order.
        oracle.append(recall(np.where(hit, pred, scalar), pred, classes))
    return np.array(regular), np.array(oracle)


def native_bound(labels, dataset):
    sys.path.insert(0, str(ROOT / "code"))
    from faithful_r4 import make_splits

    log = read_json(ROOT / "results_r4" / f"{dataset}_type_none_s1234.json")
    args = SimpleNamespace(**log["args"])
    assert args.protocol == "type" and args.seed == 1234 and args.data == dataset
    splits = make_splits(labels, args, np.random.default_rng(args.seed))
    rows = []
    for i, (fold, row) in enumerate(zip(splits, log["folds"], strict=True)):
        truth = labels[tuple(fold["test"].T)]
        support = truth.sum(axis=0)
        counts = support * row["per_type_recall"]
        tp = np.rint(counts).astype(int)
        assert row["fold"] == i and len(truth) == row["n"]
        np.testing.assert_allclose(counts, tp, atol=1e-10, rtol=0)
        np.testing.assert_allclose(tp.sum() / len(truth), row["top1_precision"], atol=1e-12, rtol=0)
        single = truth[truth.sum(axis=1) == 1].sum(axis=0)
        # At most tp[k] of the singletons of type k can be correct.
        fn_min = np.maximum(0, single - tp)
        assert single.min() > 0
        upper = np.mean(tp / (tp + fn_min))
        rows.append(dict(fold=i, n=len(truth), tp=tp.tolist(), support=support.tolist(),
                         singletons=single.tolist(), fn_lower=fn_min.tolist(), recall_upper=float(upper)))
    return dict(folds=rows, reported=log["summary"]["top1_recall"][0],
                recall_upper=float(np.mean([r["recall_upper"] for r in rows])))


def main():
    dataset = "v3.2_ref_MDAv3.2-3"
    data = ROOT / "data" / f"{dataset}.npz"
    with np.load(data) as source:
        labels, classes = source["Y"].astype(bool), source["type_names"].tolist()
    orders = np.array(list(permutations(range(len(classes)))))
    out = HERE / "evidence/table4-v32"
    regular, optima, rows = [], [], []
    coverage = np.zeros(labels.shape, dtype=int)
    for i in range(5):
        path = out / f"r4-fold{i}-population.npy"
        archive = out / f"r4-fold{i}-seed1234.npz"
        meta = read_json(path.with_suffix(".json"))
        assert digest(data) == meta["dataset_sha256"] and digest(path) == meta["tensor_sha256"]
        assert digest(archive) == meta["archived_sha256"]
        scores = np.load(path)
        with np.load(archive) as a:
            check_scores(scores, a)
            test = a["test"]
        held = np.zeros_like(labels)
        held[tuple(test.T)] = True
        coverage += held
        pairs = held.any(axis=2)
        truth, pred = held[pairs], np.argmax(scores[pairs], axis=1)
        fixed, oracle = enumerate_choices(truth, pred, orders)
        regular.append(fixed)
        optima.append(float(oracle.max()))
        rows.append(dict(fold=i, pairs=len(pred), ambiguous=int((truth.sum(1) > 1).sum()),
                         best_oracle_order=orders[oracle.argmax()].tolist(), exact_oracle=optima[-1]))
    np.testing.assert_array_equal(coverage, labels)
    means = np.mean(regular, axis=0)
    result = dict(classes=classes, folds=rows,
                  fixed_orders=[dict(order=o.tolist(), recall=float(v)) for o, v in zip(orders, means)],
                  fixed_min=float(means.min()), fixed_max=float(means.max()),
                  exact_oracle=float(np.mean(optima)), native_pair=native_bound(labels, dataset))
    write_json(HERE / "evidence/table3-v32/r4-scalar-choices.json", result)


if __name__ == "__main__":
    # Check the exact optimum against individual assignments on a small multilabel fixture.
    truth = np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,0,1],[0,1,1],[1,1,1]], dtype=bool)
    orders = np.array(list(permutations(range(3))))
    for pred in (np.array([0,1,2,2,1,0,1]), np.array([2,0,1,1,2,2,0])):
        _, oracle = enumerate_choices(truth, pred, orders)
        exhaustive = max(recall(np.array(y), pred, 3) for y in product(*(np.flatnonzero(row) for row in truth)))
        np.testing.assert_allclose(oracle.max(), exhaustive, rtol=0, atol=1e-14)
    main()
