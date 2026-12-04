"""Check joint scalar accuracy/macro-recall feasibility on HMDD v3.2."""
from fractions import Fraction as Q
from math import ceil, comb, floor
import argparse
import json

import numpy as np
from sklearn.metrics import precision_recall_fscore_support

from research_score import BUNDLE, HERE, HISTORY, SEEDS, digest, mean, read_json, write_json
from v32_runs import top1_five_types

OUT = HERE / "evidence/table3-v32"
PRINTED = [Q(x) for x in ("0.7915", "0.9421", "0.8600")]
HALF = Q(1, 20000)
P_UP, R_LOW = PRINTED[0] + HALF, PRINTED[1] - HALF
manifest = read_json(BUNDLE / "manifest.json")["files"]
sources = {}


def checked(path):
    key = path.relative_to(HERE.parent).as_posix()
    sources[key] = digest(path)
    assert sources[key] == manifest[key]
    return np.load(path, allow_pickle=False)


def fraction_metrics(n, h):
    p = Q(sum(h), sum(n))
    recalls = [Q(a, b) for a, b in zip(h, n) if b]
    r = sum(recalls) / len(recalls)
    return p, r, 2*p*r/(p+r) if p+r else Q(0)


def label_rows(y, mode):
    width = 5 if mode == "five" else 4
    keep = y[:, :width].any(1)
    if mode == "drop_scalar_five":
        keep &= ~y[:, 4]
    eligible = y[keep, :width]
    scalar = np.where(eligible, np.arange(width), -1).max(1)
    return keep, eligible, scalar


def macro_metrics(truth, prediction):
    pc, rc, fc, support = precision_recall_fscore_support(
        truth, prediction, labels=range(5), average=None, zero_division=0)
    assert np.all(support > 0)
    p, r = float(pc.mean()), float(rc.mean())
    return dict(precision=p, recall=r, harmonic=2*p*r/(p+r) if p+r else 0.0,
                mean_class_f1=float(fc.mean()))


def check_counts(truth, prediction):
    cm = np.bincount(5*truth+prediction, minlength=25).reshape(5, 5)
    n, g, tp = cm.sum(1), cm.sum(0), cm.diagonal()
    np.testing.assert_array_equal(n, np.bincount(truth, minlength=5))
    np.testing.assert_array_equal(g, np.bincount(prediction, minlength=5))
    assert tp.sum() == (truth == prediction).sum() and cm.sum() == len(truth)
    p = np.mean(tp / np.maximum(g, 1))
    r = np.mean(tp / n)
    f = np.mean(2 * tp / (n + g))
    metrics = macro_metrics(truth, prediction)
    np.testing.assert_allclose([p, r, 2*p*r/(p+r) if p+r else 0, f], list(metrics.values()),
                               rtol=0, atol=1e-10)
    scores = np.column_stack([np.ones(len(truth)), np.eye(5)[prediction]])
    pair = top1_five_types(truth + 1, scores)
    vals = fraction_metrics(n.tolist(), tp.tolist())
    np.testing.assert_allclose(list(map(float, vals)), list(pair.values()), rtol=0, atol=1e-10)
    return cm.tolist()


# All true classes present, class 5 never predicted. F1 averaging differs by convention.
fixture_y = np.arange(5)
fixture_pred = np.array([0, 0, 0, 0, 1])
check_counts(fixture_y, fixture_pred)
a = macro_metrics(fixture_y, fixture_pred)
b = macro_metrics(fixture_y, fixture_y)
assert a["precision"] == .05 and a["recall"] == .2
p, r = [(a[k] + b[k])/2 for k in ("precision", "recall")]
assert abs((a["harmonic"] + b["harmonic"])/2 - 2*p*r/(p+r)) > 1e-3


def conditional_bounds(counts, eligible):
    width = len(counts[0])
    sizes = [sum(row) for row in counts]
    largest = max(Q(max(row), n) for row, n in zip(counts, sizes))
    possible = max(Q(max(row), n) for row, n in zip(eligible, sizes))
    result = dict(fold_sizes=sizes, scalar_support=counts, eligible_support=eligible,
                  largest_scalar_share=float(largest), largest_eligible_share=float(possible),
                  r_upper_given_printed_p=float(1 - (1-P_UP)/(width*largest)),
                  r_upper_any_eligible_choice=float(1 - (1-P_UP)/(width*possible)))
    if len(set(sizes)) == 1:
        # Equal folds: one more error costs 1/(F * present_classes * class_support).
        # For a fixed total number of errors, fill the cheapest cells first.
        total = sum(sizes)
        hits = floor(P_UP * total)
        if Q(hits, total) >= PRINTED[0] - HALF:
            left = total - hits
            loss = Q(0)
            correct = [row.copy() for row in counts]
            cells = [(sum(v > 0 for v in row)*v, f, k)
                     for f, row in enumerate(counts) for k, v in enumerate(row) if v]
            for denom, f, k in sorted(cells, reverse=True):
                capacity = counts[f][k]
                used = min(capacity, left)
                correct[f][k] -= used
                loss += Q(used, len(counts)*denom)
                left -= used
            assert left == 0
            folds = [fraction_metrics(n, h) for n, h in zip(counts, correct)]
            witness = [sum(col)/len(folds) for col in zip(*folds)]
            assert witness[1] == 1-loss and witness[0] == Q(hits, total)
            result.update(max_correct_at_printed_p=hits, exact_r_max=float(1-loss),
                          exact_r_max_fraction=str(1-loss), max_witness_correct=correct,
                          max_witness_mean=list(map(float, witness)))
        else:
            result["accuracy_rounding_interval_empty"] = True
    return result


def hypergeom_tail(pop, support, size, cutoff):
    first, last = max(cutoff, size-(pop-support)), min(size, support)
    if first > last:
        return Q(0)
    term = comb(support, first)*comb(pop-support, size-first)
    favorable = term
    for k in range(first, last):
        term, rem = divmod(term*(support-k)*(size-k), (k+1)*(pop-support-size+k+1))
        assert rem == 0
        favorable += term
    return Q(favorable, comb(pop, size))


def uniform_bound(eligible):
    pop, width = eligible.shape
    minimum = (1-P_UP)/(width*(1-R_LOW))
    sizes = [len(x) for x in np.array_split(eligible, 5)]
    supports = eligible.sum(0).tolist()
    bound = sum(hypergeom_tail(pop, s, n, ceil(minimum*n)) for n in sizes for s in supports)
    return dict(n=pop, support=supports, fold_sizes=sizes, minimum_share=float(minimum),
                minimum_counts=[ceil(minimum*n) for n in sizes],
                union_probability_upper_approx=format(float(bound), ".5e"))


with checked(BUNDLE / "v32-labels.npz") as data:
    labels = data["labels"].astype(bool)
    channels = data["channels"].tolist()
assert channels == ["circulation", "epigenetics", "target", "genetics", "tissue"]
cohort = labels[labels.any(2)]
modes = ("five", "project_four", "drop_scalar_five")
bounds, observed = {}, {}
observed_counts = {}
for group in ("K_star", "T_star", *SEEDS):
    supports = {mode: [] for mode in modes}
    eligible_supports = {mode: [] for mode in modes}
    measured = []
    alternative = []
    tested = []
    for i in range(1, 6):
        archived = isinstance(group, str)
        path = (HISTORY / f"v32-{group}-1234-cpu" / f"fold_{i}.npz" if archived else
                BUNDLE / f"v32-{group}-{i}.npz")
        with checked(path) as a:
            ids = a["test_pos"]
            assert np.issubdtype(ids.dtype, np.integer) and ids.shape[1] == 2
            assert (ids >= 0).all() and (ids < labels.shape[:2]).all()
            tested.append(ids)
            y = labels[tuple(ids.T)]
            score = a["score_pos"][:, 1:] if archived else a["graph_test"]
            assert y.shape == score.shape and np.isfinite(score).all() and y.any(1).all()
            for mode in modes:
                keep, eligible, scalar = label_rows(y, mode)
                n = np.bincount(scalar, minlength=eligible.shape[1]).tolist()
                supports[mode].append(n)
                eligible_supports[mode].append(eligible.sum(0).tolist())
                if mode == "five":
                    if archived:
                        np.testing.assert_array_equal(scalar+1, a["truth_pos"])
                        observed_counts.setdefault(group, []).append(check_counts(scalar, score.argmax(1)))
                    hit = score.argmax(1) == scalar
                    h = np.bincount(scalar[hit], minlength=5).tolist()
                    vals = fraction_metrics(n, h)
                    measured.append(dict(zip(("precision", "recall", "f1"), map(float, vals))))
                    alternative.append(macro_metrics(scalar, score.argmax(1)))
    joined = np.concatenate(tested)
    assert len(np.unique(joined, axis=0)) == len(joined) == (7855 if archived else 8735)
    if group == "K_star":
        kstar_ids = tested
    if group == "T_star":
        for ids_k, ids_t in zip(kstar_ids, tested):
            np.testing.assert_array_equal(ids_k, ids_t)
    bounds[str(group)] = {m: conditional_bounds(supports[m], eligible_supports[m]) for m in modes}
    observed[str(group)] = dict(folds=measured, means=mean(measured),
                                macro_folds=alternative, macro_means=mean(alternative))

# Construct a counterexample on exactly the real scalar histogram (all 8,735 IDs).
# Each row is an artificial fold. Errors can always be assigned to a different class.
support = np.array([[8,50,16,373,1300], [8,50,17,372,1300], [8,18,1280,4,437],
                    [7,18,1280,4,438], [1280,19,20,3,425]])
correct = np.array([[8,50,16,373,1050], [8,50,17,365,906], [8,18,916,4,432],
                    [7,18,933,4,433], [834,19,20,3,422]])
scalar = label_rows(cohort, "five")[2]
np.testing.assert_array_equal(support.sum(0), np.bincount(scalar, minlength=5))
np.testing.assert_array_equal(support.sum(1), np.repeat(1747, 5))
assert ((correct >= 0) & (correct <= support)).all()
rows = [fraction_metrics(n, h) for n, h in zip(support.tolist(), correct.tolist())]
values = [sum(col)/len(rows) for col in zip(*rows)]
assert all(abs(x-y) < HALF for x, y in zip(values, PRINTED))
# Realize the witness using actual pair IDs in coordinate order within each class.
# A score of one selects a scalar label; all other type scores are zero.
by_class = [iter(np.flatnonzero(scalar == k)) for k in range(5)]
assigned = []
for n, h, expected in zip(support, correct, rows):
    indices = [np.fromiter((next(by_class[k]) for _ in range(size)), dtype=int, count=size)
               for k, size in enumerate(n)]
    ids = np.concatenate(indices)
    assigned.extend(ids.tolist())
    predictions = np.concatenate([np.r_[np.full(h[k], k), np.full(n[k]-h[k], (k+1) % 5)]
                                  for k in range(5)])
    scores = np.column_stack((np.ones(len(ids)), np.eye(5)[predictions]))
    result = top1_five_types(scalar[ids]+1, scores)
    np.testing.assert_allclose([result[k] for k in ("top1_precision", "top1_recall", "top1_f1")],
                               list(map(float, expected)), rtol=0, atol=1e-14)
np.testing.assert_array_equal(np.sort(assigned), np.arange(len(scalar)))

# Keep the actual K* folds and scalar labels. Construct confusion counts with errors
# only from tissue to epigenetics or genetics. This witnesses a different scorer.
errors = [160, 293, 307, 159, 96]
to_epigenetics = [119, 289, 181, 88, 94]
confusions, exact_macro, empirical_macro = [], [], []
for ids, e, x in zip(kstar_ids, errors, to_epigenetics):
    actual = label_rows(labels[tuple(ids.T)], "five")[2]
    pred = actual.copy()
    tissue = np.flatnonzero(actual == 4)[:e]
    assert len(tissue) == e and 0 <= x <= e
    pred[tissue[:x]], pred[tissue[x:]] = 1, 3
    matrix = np.bincount(5*actual+pred, minlength=25).reshape(5, 5)
    np.testing.assert_array_equal(matrix, check_counts(actual, pred))
    confusions.append(matrix.tolist())
    tp = matrix.diagonal().tolist()
    p = sum(Q(t, s) for t, s in zip(tp, matrix.sum(0).tolist()))/5
    r = sum(Q(t, s) for t, s in zip(tp, matrix.sum(1).tolist()))/5
    exact_macro.append([p, r, 2*p*r/(p+r)])
    metrics = macro_metrics(actual, pred)
    empirical_macro.append(metrics)
    np.testing.assert_allclose([metrics[k] for k in ("precision", "recall", "harmonic")],
                               list(map(float, exact_macro[-1])), rtol=0, atol=1e-14)
macro_witness = [sum(col)/len(exact_macro) for col in zip(*exact_macro)]
assert all(abs(x-y) < HALF for x, y in zip(macro_witness, PRINTED))

# Jensen gap for classwise harmonic means (proof in SCALAR_JOINT_VI.md).
p_hi, r_hi = PRINTED[0]+HALF, PRINTED[1]+HALF
macro_upper = {}
for classes in (4, 5):
    gap = ((R_LOW-p_hi)/(R_LOW+p_hi))**2 * max(0, 1-classes*(1-R_LOW))**2/classes
    upper = 2*p_hi*r_hi/(p_hi+r_hi) - gap
    assert upper < PRINTED[2]-HALF
    macro_upper[classes] = dict(jensen_gap_lower=float(gap), class_f1_upper=float(upper),
                                class_f1_upper_exact=str(upper))
assert all(b["r_upper_any_eligible_choice"] < float(R_LOW)
           for group in bounds.values() for b in group.values())
result = dict(
    channels=channels, sources=sources, observed=observed, bounds=bounds,
    uniform_balanced={m: uniform_bound(label_rows(cohort, m)[1]) for m in modes},
    constructed_example=dict(support=support.tolist(), correct=correct.tolist(),
                             mean_exact=list(map(str, values)), mean=list(map(float, values))),
    kstar_macro_example=dict(confusion_matrices=confusions, mean_exact=list(map(str, macro_witness)),
                             means=mean(empirical_macro)), macro_class_f1_bounds=macro_upper,
    observed_confusions=observed_counts)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--verify", action="store_true")
dest = OUT / "scalar-joint.json"
if parser.parse_args().verify:
    assert json.loads(json.dumps(result)) == read_json(dest)
    print("Verified inputs, counts, scalar bounds and K*/T* metrics.")
else:
    write_json(dest, result)
