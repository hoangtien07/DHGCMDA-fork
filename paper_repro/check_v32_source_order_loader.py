"""Follow the local triplet order through the port's actual CSV loader and splitter."""
from contextlib import chdir
import json
from fractions import Fraction
from pathlib import Path
from shutil import copyfile
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from check_v32_source_order_fit import GRAPH_OUT, labels
from check_v20_view_routing import digest, write_json
from prepare_v32 import ASSOCIATIONS, DATASET, HERE, PORT, RELEASE_TYPES, ROOT, SOURCE_TYPES
import numpy as np


def attainable(supports):
    from v32_runs import top1_five_types

    targets = tuple(map(Fraction, ("0.7915", "0.9421", "0.8600")))
    n, = {sum(row) for row in supports}
    total = 5 * n
    hits, = [k for k in range(total + 1) if Fraction(79145, 100000) <= Fraction(k, total) <= Fraction(79155, 100000)]
    # A miss in this fold and class costs exactly 1/(25 * support) in mean recall.
    cells = sorted(((size, f, c) for f, row in enumerate(supports) for c, size in enumerate(row)), reverse=True)
    max_r, errors = Fraction(1), 0
    best, best_errors = 1 - targets[0], 0
    for size, _, _ in cells:
        assert size > 0
        for _ in range(size):
            errors += 1
            max_r -= Fraction(1, 25 * size)
            p = Fraction(total - errors, total)
            lower = max(abs(p - targets[0]), targets[1] - max_r)
            if lower < best:
                best, best_errors = lower, errors
            if errors == total - hits:
                at_printed_precision = max_r
    assert errors == total and max_r == 0
    # Construct predictions attaining the lower bound, including the foldwise F1.
    remaining = best_errors
    misses = np.zeros((5, 5), dtype=int)
    for size, f, c in cells:
        count = min(remaining, size)
        misses[f, c] = count
        remaining -= count
    assert remaining == 0
    folds = []
    for row, wrong in zip(supports, misses.tolist(), strict=True):
        p = 1 - Fraction(sum(wrong), n)
        r = 1 - sum(Fraction(w, s) for w, s in zip(wrong, row))/5
        values = (p, r, 2*p*r/(p+r))
        y = np.repeat(np.arange(1, 6), row)
        pred = y.copy()
        for klass, count in enumerate(wrong, start=1):
            pred[np.flatnonzero(y == klass)[:count]] = klass % 5 + 1
        actual = top1_five_types(y, np.eye(6)[pred])
        np.testing.assert_allclose([actual[k] for k in ("top1_precision","top1_recall","top1_f1")],
                                   list(map(float, values)), atol=1e-15, rtol=0)
        folds.append(values)
    means = [sum(v)/5 for v in zip(*folds)]
    assert max(abs(a-b) for a,b in zip(means, targets)) == best
    return dict(precision_implied_hits=hits, total_errors_at_printed_precision=total-hits, class_supports=supports,
                max_macro_recall_at_printed_precision=str(at_printed_precision), decimal=float(at_printed_precision),
                minimum_max_error=str(best), minimum_max_error_decimal=float(best),
                constructed_misses_by_fold_class=misses.tolist(), constructed_mean_prf=list(map(float, means)))


def write_source_data(scratch):
    packed = HERE / "data/standard"
    destination = scratch / DATASET
    destination.mkdir()
    for p in (packed / DATASET).glob("*.txt"):
        copyfile(p, destination / p.name)
    rows = np.loadtxt(ROOT / DATASET / "triplets.csv", delimiter=",", skiprows=1, dtype=int)
    mapped = rows + 1
    mapped[:, 2] = np.array([RELEASE_TYPES.index(c) + 1 for c in SOURCE_TYPES])[rows[:, 2]]
    np.savetxt(destination / ASSOCIATIONS, mapped, delimiter=",", fmt="%d")


def audit(scratch):
    sys.path.insert(0, str(PORT))
    from prepareData import prepare_data
    from trainData import Dataset

    original, source = labels()
    packed = HERE / "data/standard"
    write_source_data(scratch)
    datasets = []
    states = {}
    native_shuffle = np.random.shuffle
    for name, path, expected in (("release", packed, original), ("source", scratch, source)):
        work = scratch / name
        work.mkdir()
        trace = []
        def observe(series):
            trace.append((len(series), np.random.get_state()))
            native_shuffle(series)
        with chdir(work):
            opt = SimpleNamespace(data_path=str(path), validation=5)
            with patch.object(np.random, "shuffle", observe):
                data = Dataset(opt, prepare_data(opt))
            assert [length for length, _ in trace] == np.bincount(expected.ravel()).tolist() + [8735]
            states[name] = trace[-1][1]
            np.testing.assert_array_equal(data[0][4], expected)
            np.testing.assert_array_equal(data[0][5], expected)
            datasets.append(data)

    assert states["release"][2] != states["source"][2] or not np.array_equal(states["release"][1],states["source"][1])
    restored = np.random.RandomState()
    restored.set_state(states["release"])
    reordered = np.argwhere(source > 0).tolist()
    restored.shuffle(reordered)
    full_order = np.array(reordered)
    entries = []
    pools = [set(), set()]
    supports = [[], []]
    for number in range(1, 6):
        a, b = (data[number - 1] for data in datasets)
        ref = json.loads((HERE / f"evidence/type-graph/fold{number}-A.json").read_bytes())
        hashes = [[digest(t) for t in item] if isinstance(item, (list, tuple)) else digest(item) for item in a]
        assert hashes == ref["fold_inputs"]
        block = len(a[3][0])
        np.testing.assert_array_equal(full_order[(number-1)*block:number*block], a[3][0])
        for key in (0, 1, 8, 9):
            np.testing.assert_array_equal(a[key], b[key])
        matches = {}
        for index, name in ((2, "fit"), (3, "test")):
            np.testing.assert_array_equal(a[index][1], b[index][1])
            ids = [f[index][0].numpy() for f in (a, b)]
            groups = [set(map(tuple, v)) for v in ids]
            assert len(groups[0]) == len(groups[1]) == len(ids[0]) == len(ids[1])
            if name == "test":
                for pool, group, support, mat, coords in zip(pools, groups, supports, (original, source), ids, strict=True):
                    assert pool.isdisjoint(group)
                    pool.update(group)
                    support.append(np.bincount(mat[tuple(coords.T)], minlength=6)[1:].tolist())
            matches[name] = dict(size=len(ids[0]), common=len(groups[0] & groups[1]),
                                 same_position=int((ids[0] == ids[1]).all(1).sum()),
                                 original_sha256=digest(ids[0]), source_sha256=digest(ids[1]))
        entries.append(dict(fold=number, positive_ids=matches,
                            integrated_views_equal=[np.array_equal(a[i], b[i]) for i in (10, 11)]))
    weights = {}
    for label, mat in (("original", original), ("source", source)):
        counts = np.bincount(mat.ravel())[1:]
        raw = (1 - 0.99999) / (1 - 0.99999 ** counts)
        weights[label] = dict(counts=counts.tolist(), normalized=(5 * raw / raw.sum()).tolist())
    return dict(folds=entries, original_test_union=len(pools[0]), source_test_union=len(pools[1]),
                common_test_union=len(pools[0] & pools[1]), fit_and_test_negative_ids_equal=True,
                restored_prefinal_rng_recovers_all_original_test_ids_in_order=True,
                prefinal_shuffle_state={k:dict(mt_words_sha256=digest(v[1]), offset=v[2]) for k,v in states.items()},
                four_primary_views_equal=True, port_class_weights_if_regenerated=weights,
                exact_metric_check={k:attainable(s) for k,s in zip(("release","source"), supports, strict=True)})


if __name__ == "__main__":
    with TemporaryDirectory(dir=HERE / "runs") as tmp:
        result = audit(Path(tmp))
    write_json(GRAPH_OUT / "native-loader.json", result)
