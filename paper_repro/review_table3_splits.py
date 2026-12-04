"""Check the paired weight experiment and the precision-constrained recall bound."""
from fractions import Fraction

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import eye, kron
from scipy.stats import binomtest
from sklearn.metrics import confusion_matrix

from research_score import BUNDLE, HERE, digest, read_json, write_json

OUT = HERE / "evidence/table3-v32"
P_CAP = .89155
R_MIN = .84205
TRIALS = 10_000


def verify_pair():
    runs = OUT / "loss-cv"
    records = [read_json(runs / name / "fold2.json") for name in ("logits", "fit-weights")]
    assert records[0]["first"] == records[1]["first"]
    rows, predictions = [], []
    for name, record in zip(("logits", "fit-weights"), records):
        path = runs / name / "fold2.npz"
        assert digest(path) == record["sha256"]
        with np.load(path) as data:
            if predictions:
                np.testing.assert_array_equal(ids, data["ids"])
                np.testing.assert_array_equal(truth, data["truth"])
            ids, truth = data["ids"], data["truth"]
            assert int(data["optimizer_steps"]) == 650 and len(np.unique(ids, axis=0)) == len(ids) == 1141
            scores = data["scores"][:, 1:]
            np.testing.assert_allclose(scores.sum(1), 1, atol=3e-7, rtol=0)
            assert np.isfinite(scores).all() and (scores >= 0).all()
            call = 1 + scores.argmax(1)
            matrix = confusion_matrix(truth, call, labels=[1, 2, 3, 4])
            np.testing.assert_array_equal(matrix, record["confusion"])
            p = np.mean(call == truth)
            r = np.mean(matrix.diagonal() / matrix.sum(1))
            prf = [float(p), float(r), float(2 * p * r / (p + r))]
            np.testing.assert_allclose(prf, [record["metrics"]["top1_" + key] for key in
                                             ("precision", "recall", "f1")], atol=1e-12, rtol=0)
            rows.append(prf)
            predictions.append(call)
    a, b = predictions
    counts = dict(gained=int(np.sum((a != truth) & (b == truth))),
                  lost=int(np.sum((a == truth) & (b != truth))), changed=int(np.sum(a != b)))
    archived = read_json(runs / "fit-weights/paired.json")
    assert all(archived[key] == val for key, val in counts.items())
    # A counterexample to ruling out this arm from one fold. Use labels only.
    # Allocate just enough errors on fold 1 to bring the mean P below 0.8915.
    fold1 = runs / "logits/fold1.npz"
    assert digest(fold1) == read_json(runs / "logits/fold1.json")["sha256"]
    with np.load(fold1) as data:
        y = data["truth"]
        assert len(y) == len(ids) and np.unique(y).tolist() == [1, 2, 3, 4]
        calls = y.copy()
        errors = int(np.ceil((rows[1][0] + 4 - 5*.8915) * len(y)))
        majority = int(np.bincount(y.astype(int)).argmax())
        indices = np.flatnonzero(y == majority)[:errors]
        assert len(indices) == errors
        calls[indices] = majority % 4 + 1
        p = np.mean(calls == y)
        r = np.mean([np.mean(calls[y == k] == k) for k in np.unique(y)])
        witness = np.mean([[p, r, 2*p*r/(p+r)], rows[1], *[[1., 1., 1.]]*3], axis=0)
        assert np.all(abs(witness - [.7915, .9421, .86]) <= .1)
    return dict(prf=rows, paired=counts, hypothetical_mean_prf=witness.tolist(),
                hypothetical_fold1_errors=errors, fold2_conditional_recall_upper=(rows[1][1] + 4) / 5,
                required_mean_other_four=(5 * .8421 - rows[1][1]) / 4)


def ceiling(counts, patterns, crosscheck):
    # counts[f, m] is the number of pairs with membership mask m in fold f.
    sizes = counts.sum(1)
    support = counts @ patterns
    assert np.all(support > 0)
    folds, classes = support.shape
    cost = np.broadcast_to(1 / (folds * sizes[:, None]), counts.shape)
    reward = 1 / (folds * classes * np.where(patterns, support[:, None, :], np.inf).min(2))
    # Every possible call hits on all-label pairs (the last mask).
    budget = P_CAP - np.sum(counts[:, -1] * cost[:, -1])
    baseline = np.sum(counts[:, -1] * reward[:, -1])
    price = cost[:, :-1].ravel()
    gain = reward[:, :-1].ravel()
    order = np.argsort(-(gain / price))
    weight = (counts[:, :-1].ravel() * price)[order]
    spent = np.minimum(np.maximum(budget - (np.cumsum(weight) - weight), 0), weight)
    bound = baseline + np.sum(spent * (gain / price)[order])
    if crosscheck:
        # Independent LP allocates every pattern to predicted classes directly.
        hit = np.broadcast_to(patterns, (*counts.shape, classes))
        recall = hit / (folds * classes * support[:, None, :])
        precision = hit / (folds * sizes[:, None, None])
        result = linprog(-recall.ravel(), A_ub=precision.reshape(1, -1), b_ub=[P_CAP],
                         A_eq=kron(eye(counts.size), np.ones((1, classes))), b_eq=counts.ravel())
        assert result.success
        np.testing.assert_allclose(bound, -result.fun, rtol=0, atol=1e-10)
    return float(bound)


def sampled_partitions(truth, rng, trials):
    classes = truth.shape[1]
    bits = 1 << np.arange(classes)
    numbers = np.arange(1, 2**classes)
    patterns = ((numbers[:, None] & bits) > 0).astype(int)
    population = np.bincount(truth @ bits, minlength=2**classes)[1:]
    n = int(population.sum())
    small, extra = divmod(n, 5)
    sizes = [small + int(f < extra) for f in range(5)]
    for _ in range(trials):
        remaining = population.copy()
        groups = []
        for size in sizes[:-1]:
            draw = rng.multivariate_hypergeometric(remaining, size, method="marginals")
            groups.append(draw)
            remaining -= draw
        groups.append(remaining)
        yield np.array(groups), patterns


def experiment(truth, rng):
    n = len(truth)
    sizes = [len(f) for f in np.array_split(np.arange(n), 5)]
    bounds = [ceiling(groups, patterns, crosscheck=i in (0, TRIALS-1))
              for i, (groups, patterns) in enumerate(sampled_partitions(truth, rng, TRIALS))]
    passes = int(np.count_nonzero(np.array(bounds) >= R_MIN))
    interval = binomtest(passes, TRIALS).proportion_ci(confidence_level=1-.05/3)
    return dict(pairs=n, fold_sizes=sizes, min_median_max=np.quantile(bounds, [0, .5, 1]).tolist(),
                upper_at_least_threshold=passes, simultaneous_95=[interval.low, interval.high])


def main():
    source = BUNDLE / "v32-labels.npz"
    sha = digest(source)
    assert sha == read_json(BUNDLE / "manifest.json")["files"][source.relative_to(HERE.parent).as_posix()]
    with np.load(source) as archive:
        assert archive["channels"].tolist() == ["circulation", "epigenetics", "target", "genetics", "tissue"]
        labels = archive["labels"]
        assert np.all((labels == 0) | (labels == 1))
        labels = labels[labels.any(2)].astype(int)
    partitions = {}
    seeds = np.random.SeedSequence(20261203).spawn(3)
    for drop, seed in zip((None, 4, 2), seeds):
        subset = labels if drop is None else np.delete(labels, drop, axis=1)
        key = {None: "five", 4: "omit_tissue", 2: "omit_target"}[drop]
        partitions[key] = experiment(subset[subset.any(1)], np.random.default_rng(seed))
    result = dict(tensor_sha256=sha, seed=20261203, trials_per_scenario=TRIALS, p_cap=P_CAP,
                  recall_min=R_MIN, partitions=partitions, fold2_review=verify_pair())
    dest = OUT / "split-review/results.json"
    write_json(dest, result)
    verify_v20_anchor()


def verify_v20_anchor():
    """Compare three scalar conventions on identical archived C1 calls."""
    folder = HERE / "evidence/cpu-plan/c1-cpu"
    manifest = read_json(BUNDLE / "manifest.json")["files"]
    rows = []
    all_ids = []
    observed_hits = 0
    for fold in range(1, 6):
        path = folder / f"fold_{fold}.npz"
        assert digest(path) == manifest[path.relative_to(HERE.parent).as_posix()]
        with np.load(path) as data:
            ids, truth, scores = data["test_pos"], data["truth_pos"], data["score_pos"]
            assert scores.shape == (268, 5) and np.isfinite(scores).all()
            all_ids.append(ids)
            calls = scores[:, 1:].argmax(1) + 1
            cm = confusion_matrix(truth, calls, labels=[1, 2, 3, 4])
            assert cm.sum() == 268 and np.all(cm.sum(1) > 0)
            correct = cm.diagonal()
            observed_hits += int(correct.sum())
            p = correct.sum() / cm.sum()
            mp = (correct / np.maximum(1, cm.sum(0))).mean()
            r = (correct / cm.sum(1)).mean()
            f = (2 * correct / (cm.sum(0) + cm.sum(1))).mean()
            rows.append([[p, r, 2*p*r/(p+r)], [mp, r, 2*mp*r/(mp+r)], [mp, r, f]])
    assert len(np.unique(np.vstack(all_ids), axis=0)) == 1340
    avg = np.mean(rows, axis=0)
    archive = read_json(folder / "completion.json")["top1"]
    np.testing.assert_allclose(avg[0], [archive["top1_" + key] for key in ("precision", "recall", "f1")],
                               atol=1e-12, rtol=0)
    target = np.array([.5842, .6341, .5970])
    source = "v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv"
    inputs = {r["path"]: r["sha256"] for r in read_json(HERE / "release_manifest.json")["files"]}
    path = HERE / "release" / source
    assert digest(path) == inputs[source]
    all_pairs = set(map(tuple, np.loadtxt(path, delimiter=",", dtype=int)[:, :2] - 1))
    tested = set(map(tuple, np.vstack(all_ids)))
    assert tested <= all_pairs and len(all_pairs) == 1498
    missing = len(all_pairs - tested)
    sizes = sorted(map(len, np.array_split(np.arange(len(all_pairs)), 5)))
    def best_precision(hits):
        total = Fraction(0)
        for size in sizes:
            assigned = min(hits, size)
            total += Fraction(assigned, 5 * size)
            hits -= assigned
        return total
    required = next(h for h in range(len(all_pairs)+1) if best_precision(h) >= Fraction("0.58415"))
    completion = dict(observed_hits=observed_hits, missing=missing, sizes=sizes,
                      max_precision=float(best_precision(observed_hits+missing)),
                      hits_needed_at_printed_precision=required,
                      minimum_extra_correct_on_observed=required-observed_hits-missing)
    result = dict(methods=["pair_P_harmonic", "macro_P_harmonic", "macro_P_per_class_F1"],
                  target=target.tolist(), fold_prf=rows, mean_prf=avg.tolist(),
                  within_point_one=np.all(np.abs(avg-target) <= .1, axis=1).tolist(),
                  coverage_completion=completion)
    path = OUT / "split-review/v20-scorers.json"
    write_json(path, result)


if __name__ == "__main__":
    main()
