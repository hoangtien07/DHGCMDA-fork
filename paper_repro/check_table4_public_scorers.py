"""Isolate binary scoring conventions on fixed Table 4 triplet products and IDs."""
import sys
from functools import partial

import numpy as np

from audit_release import RELEASE, REVISION, git
from check_table4_pooled_folds import load_fold
from check_triplet_score_contract import TDRC
from check_v32_hgt_cadence import load_run
from check_v32_preserved_class_mass import FOUR_ARMS, CHANNELS, port
from clean_protocol import load_module
from research_score import HERE, digest, mean, write_json
from summarize_v32_native_triplet import POOLS, rank_metrics


def scorers():
    path = RELEASE / "Calculate_Metrics.py"
    assert path.read_bytes() == git("show", f"{REVISION}:Calculate_Metrics.py")
    other = TDRC / "experiments.py"
    assert digest(other) == "0742c4e78e3eac1bf06e3622aca8b320b67c96cd204d1d36f380b89c59fb8b70"
    release = load_module(path, "locked_dhg_metrics").OptimizedMetricCalculator(cache_size=0)
    sys.path.insert(0, str(TDRC))
    cls = load_module(other, "locked_tdrc_metrics").Experiments
    return release.get_metrics, cls.__new__(cls).get_metrics


def grid(pos, neg):
    levels = np.unique(np.r_[pos, neg])
    cuts = levels[(len(levels) * np.arange(1, 1000)) // 1000][::-1]
    p, n = len(pos), len(neg)
    tp = p - np.searchsorted(np.sort(pos), cuts)
    fp = n - np.searchsorted(np.sort(neg), cuts)
    recall, fpr = tp / p, fp / n
    precision = tp / (tp + fp)
    # Conventional endpoints and threshold order, sampling only the TDRC grid.
    auc = np.trapz(np.r_[0, recall, 1], np.r_[0, fpr, 1])
    aupr = np.trapz(np.r_[1, precision, p / (p + n)], np.r_[0, recall, 1])
    f1 = (2 * tp / (p + tp + fp)).max()
    # Independently mimic the original endpoint replacement and tie ordering.
    roc = np.column_stack((np.r_[fpr, 1], np.r_[recall, 1]))
    roc[0] = [0, 0]
    order = np.lexsort((-precision, recall))
    pr = np.column_stack((np.r_[recall[order], 1], np.r_[precision[order], 0]))
    pr[0] = [0, 1]
    return dict(auc=float(auc), aupr=float(aupr), f1=float(f1)), [
        np.trapz(pr[:, 1], pr[:, 0]), np.trapz(roc[:, 1], roc[:, 0]), f1]


def score(pos, neg, threshold, release, tdrc):
    assert np.isfinite(pos).all() and np.isfinite(neg).all() and len(pos) == len(neg)
    y = np.arange(len(pos) + len(neg)) >= len(neg)
    points = np.r_[neg, pos]
    ref = rank_metrics(pos, neg, threshold)
    dhg = release(y, points)
    public = tdrc(np.asmatrix(y.astype(float)), np.asmatrix(points))
    sampled, checked = grid(pos, neg)
    np.testing.assert_allclose(dhg[:3], [ref["auc"], ref["aupr"], ref["f1_test_ceiling"]], rtol=0, atol=1e-7)
    np.testing.assert_allclose(public[:3], checked, rtol=0, atol=1e-12)
    assert public[2] <= ref["f1_test_ceiling"] + 1e-12
    return dict(validation_f1=ref["f1_validation"], release_auc=float(dhg[0]), release_aupr=float(dhg[1]),
                release_f1=float(dhg[2]), tdrc_auc=float(public[1]), tdrc_aupr=float(public[0]),
                tdrc_f1=float(public[2]), grid_auc=sampled["auc"], grid_aupr=sampled["aupr"])


def records(version):
    for i in range(5):
        f, expected = load_fold(version, i)
        yield ("locked", i, f["ids"], expected, f["pos"], {p: f["draws"][p]["scores"] for p in POOLS},
               f["threshold"], f["source"], f["reference"])
        if version == "v32":
            _, labels, split, _, _, native, pairs, lookup, _ = port.inputs(i)
            test = split["test"]
            for arm, stem in FOUR_ARMS.items():
                meta, saved = load_run(f"{stem}-fold{i}")
                np.testing.assert_array_equal(saved["pairs"], pairs)
                h = saved["epoch30"]
                joint = h[:, :1] * h[:, CHANNELS]

                def gather(triples):
                    m, d, k = np.moveaxis(triples, -1, 0)
                    ix = lookup[m, d]
                    assert ix.min() >= 0
                    return joint[ix, k]

                ref = meta["metrics"]["epoch30"]
                yield (arm, i, np.ravel_multi_index(test.T, labels.shape), np.flatnonzero(labels), gather(test),
                       {p: gather(v) for p, v in zip(POOLS, (native, split["test_negs"]), strict=True)},
                       ref["validation"]["threshold"], meta["scores_sha256"], ref)


def evaluate(version, compare):
    rows, seen = {}, {}
    for arm, i, ids, expected, pos, draws, cut, source, ref in records(version):
        seen.setdefault(arm, []).extend(ids)
        pools = {}
        for pool in POOLS:
            assert draws[pool].shape == (10, len(pos))
            points = [compare(pos, neg, cut) for neg in draws[pool]]
            averages = mean(points)
            np.testing.assert_allclose([averages[k] for k in ("release_auc", "release_aupr", "validation_f1")],
                                       [ref[pool][k] for k in ("auc", "aupr", "f1_validation")], atol=1e-12, rtol=0)
            pools[pool] = dict(draws=points, mean=averages)
        rows.setdefault(arm, []).append(dict(fold=i, scores_sha256=source, positives=len(ids), pools=pools))
    means = {}
    for arm, folds in rows.items():
        np.testing.assert_array_equal(np.sort(seen[arm]), expected)
        means[arm] = {p: mean([f["pools"][p]["mean"] for f in folds]) for p in POOLS}
    return dict(version=version, positive_ids=len(expected), release_revision=REVISION,
                tdrc_scorer_sha256=digest(TDRC / "experiments.py"), means=means, folds=rows)


if __name__ == "__main__":
    release, tdrc = scorers()
    compare = partial(score, release=release, tdrc=tdrc)
    compare(np.array([.2, .2, .8, .9]), np.array([.1, .2, .2, .9]), .5)
    for dataset in ("v20", "v32"):
        result = evaluate(dataset, compare)
        write_json(HERE / f"evidence/table4-{dataset}/public-binary-scorers.json", result)
        print(dataset, result["means"]["locked"], flush=True)
