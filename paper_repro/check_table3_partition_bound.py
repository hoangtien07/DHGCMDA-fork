"""Bound five-type macro-recall over equal pair folds and exhibit a tolerance witness."""
from fractions import Fraction
import json

import numpy as np

from research_score import BUNDLE, HERE, digest, read_json


def main():
    path = BUNDLE / "v32-labels.npz"
    assert digest(path) == read_json(BUNDLE / "manifest.json")["files"][path.relative_to(HERE.parent).as_posix()]
    with np.load(path) as archive:
        labels = archive["labels"]
        assert np.isin(labels, [0, 1]).all()
        truth = labels[labels.any(axis=2)].astype(bool)
    pairs, classes = truth.shape
    assert (pairs, classes) == (8735, 5) and pairs % 5 == 0
    fold_size = pairs // 5
    missed = int(truth.sum()) - pairs
    # A missed label costs at least 1/(classes * fold_size) in its fold.
    upper = 1 - Fraction(missed, 5 * classes * fold_size)
    # Deterministic existence witness: multiplicity descending, then original pair ID.
    order = np.argsort(-truth.sum(1), kind="stable")
    rows = []
    for ids in np.split(order, 5):
        y = truth[ids]
        support = y.sum(0)
        assert support.min() > 0
        calls = np.where(y, support, fold_size + 1).argmin(1)
        assert y[np.arange(fold_size), calls].all()
        tp = np.bincount(calls, minlength=classes)
        recall = sum(Fraction(int(n), int(s)) for n, s in zip(tp, support)) / classes
        assert recall <= 1 - Fraction(int(y.sum()) - fold_size, classes * fold_size)
        rows.append(dict(support=support.tolist(), tp=tp.tolist(), recall=float(recall)))
    np.testing.assert_array_equal(np.sort(order), np.arange(pairs))
    witness = sum(row["recall"] for row in rows) / 5
    assert .8421 < witness <= upper < Fraction("0.94205")
    print(json.dumps(dict(pairs=pairs, positives=int(truth.sum()), missed_at_least=missed,
                          upper_fraction=str(upper), upper=float(upper), witness=witness, folds=rows), indent=2))


if __name__ == "__main__":
    main()
