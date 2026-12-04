"""Bound five-type macro-recall over equal pair folds and exhibit a tolerance witness."""
from fractions import Fraction
import argparse
import json

import numpy as np
from sklearn.metrics import precision_recall_fscore_support

from research_score import BUNDLE, HERE, digest, read_json
from review_table3_splits import TRIALS, sampled_partitions


def random_partition_check(truth):
    seed = 20261203
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[0])
    bounds = []
    for counts, patterns in sampled_partitions(truth, rng, TRIALS):
        support = counts @ patterns
        assert np.all(support > 0) and np.all(counts.sum(1) == 1747)
        smallest = np.where(patterns, support[:, None, :], np.inf).min(2)
        optimum = float((counts / smallest).sum() / 25)
        if len(bounds) in (0, TRIALS - 1):
            fold_recalls = []
            for count in counts:
                labels = np.repeat(patterns, count, axis=0)
                freq = labels.sum(0)
                calls = np.where(labels, freq, len(labels) + 1).argmin(1)
                tp = np.bincount(calls, minlength=len(freq))
                fold_recalls.append(np.mean(tp / freq))
            np.testing.assert_allclose(optimum, np.mean(fold_recalls), rtol=0, atol=1e-12)
        bounds.append(optimum)
    from scipy.stats import binomtest
    hits = int(np.count_nonzero(np.asarray(bounds) >= .8421))
    ci = binomtest(hits, TRIALS, alternative="less").proportion_ci(confidence_level=.95, method="exact")
    return dict(seed=seed, trials=TRIALS, min_median_max=np.quantile(bounds, [0, .5, 1]).tolist(),
                threshold=.8421, hits=hits, one_sided_95_upper=ci.high)


def joint_witness(y):
    """y follows the constructed order, with axes fold, pair, and class."""
    support = y.sum(axis=1)
    calls = np.where(y, support[:, None, :], y.shape[1] + 1).argmin(axis=2)
    folds, pairs = np.where(~y.all(axis=2))
    # Equal fold sizes: one miss costs least where its best true label is commonest.
    n_errors = calls.size // 8
    order = np.argsort(-support[folds, calls[folds, pairs]], kind="stable")
    for j, k in enumerate(order[:n_errors]):
        f, i = folds[k], pairs[k]
        wrong = np.flatnonzero(~y[f, i])
        calls[f, i] = wrong[j % len(wrong)]
    rows = []
    for truth, call in zip(y, calls):
        predicted = np.eye(y.shape[2], dtype=bool)[call]
        tp = (truth & predicted).sum(axis=0)
        actual, guessed = truth.sum(axis=0), predicted.sum(axis=0)
        hit = tp.sum() / len(call)
        p, r, f1 = (tp / np.maximum(guessed, 1)).mean(), (tp / actual).mean(), (2 * tp / (actual + guessed)).mean()
        np.testing.assert_allclose([p, r, f1], precision_recall_fscore_support(
            truth, predicted, average="macro", zero_division=0)[:3], atol=1e-12, rtol=0)
        rows.append(dict(tp=tp.tolist(), actual=actual.tolist(), guessed=guessed.tolist(),
                         pair_p=hit, macro_p=p, recall=r, harmonic_pair=2*hit*r/(hit+r),
                         harmonic_macro=2*p*r/(p+r), macro_f1=f1))
    assert sum(sum(row["tp"]) for row in rows) == calls.size - n_errors
    means = {k: np.mean([v[k] for v in rows]) for k in
             ("pair_p", "macro_p", "recall", "harmonic_pair", "harmonic_macro", "macro_f1")}
    for precision, f1 in (("pair_p", "harmonic_pair"), ("macro_p", "harmonic_macro"), ("macro_p", "macro_f1")):
        assert np.all(np.abs(np.array([means[precision], means["recall"], means[f1]]) - [.7915, .9421, .8600]) <= .1)
    return dict(errors=n_errors, means=means, folds=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--random-splits", action="store_true")
    options = parser.parse_args()
    path = BUNDLE / "v32-labels.npz"
    assert digest(path) == read_json(BUNDLE / "manifest.json")["files"][path.relative_to(HERE.parent).as_posix()]
    with np.load(path) as archive:
        labels = archive["labels"]
        assert np.isin(labels, [0, 1]).all()
        truth = labels[labels.any(axis=2)].astype(bool)
    pairs, classes = truth.shape
    assert (pairs, classes) == (8735, 5) and pairs % 5 == 0
    if options.random_splits:
        print(json.dumps(random_partition_check(truth), indent=2))
        return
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
                          upper_fraction=str(upper), upper=float(upper), witness=witness, folds=rows,
                          joint=joint_witness(truth[order].reshape(5, fold_size, classes))), indent=2))


if __name__ == "__main__":
    main()
