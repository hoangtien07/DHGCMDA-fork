"""Compare held-out triplet and held-out pair Top-1 metrics on fixed R4 predictions."""
import numpy as np
from sklearn.metrics import precision_recall_fscore_support

from check_r4_negative_population import ROOT, check_scores
from research_score import HERE, digest, harmonic, mean, read_json, write_json

TARGETS = {"table3": (.7915, .9421, .8600), "figure4a": (.6005, .5253, .5678)}


def measure(truth, predicted):
    called = np.eye(truth.shape[1], dtype=bool)[predicted]
    tp = (truth & called).sum(axis=0)
    support = truth.sum(axis=0)
    total = called.sum(axis=0)
    assert support.min() > 0
    p = tp / np.maximum(total, 1)
    r = tp / support
    f = 2 * tp / (support + total)
    pp, rr, ff, _ = precision_recall_fscore_support(truth, called, average=None, zero_division=0)
    np.testing.assert_allclose([p, r, f], [pp, rr, ff], rtol=0, atol=1e-14)
    hit = tp.sum() / len(truth)
    return dict(n=len(truth), tp=tp.tolist(), support=support.tolist(), predicted=total.tolist(),
                metrics=dict(macro_p=p.mean(), macro_r=r.mean(), macro_f1=f.mean(),
                             harmonic_macro_pr=harmonic(p.mean(), r.mean()),
                             hit=hit, harmonic_hit_r=harmonic(hit, r.mean())))


def differences(p, r, f):
    vals = np.array([p, r, f])
    return {name: dict(delta_prf=(vals - target).tolist(),
                       within_point_one=bool(np.all(abs(vals - target) <= .1)))
            for name, target in TARGETS.items()}


def main():
    base = HERE / "evidence/table4-v32"
    dataset = "v3.2_ref_MDAv3.2-3"
    data_path = ROOT / "data" / f"{dataset}.npz"
    data_hash = digest(data_path)
    with np.load(data_path) as src:
        labels, names = src["Y"].astype(bool), src["type_names"].tolist()
    coverage = np.zeros(labels.shape, dtype=int)
    folds = []
    for i in range(5):
        archive = base / f"r4-fold{i}-seed1234.npz"
        path = base / f"r4-fold{i}-population.npy"
        meta = read_json(path.with_suffix(".json"))
        assert meta["dataset_sha256"] == data_hash and meta["fold"] == i
        assert digest(archive) == meta["archived_sha256"] and digest(path) == meta["tensor_sha256"]
        scores = np.load(path)
        with np.load(archive) as a:
            check_scores(scores, a)
            test, train, val = a["test"], a["train"], a["val"]
        held = np.zeros_like(labels)
        held[tuple(test.T)] = True
        assert not held[tuple(train.T)].any() and not held[tuple(val.T)].any()
        assert held.sum() == len(test)
        coverage += held
        pairs = np.argwhere(held.any(axis=2))
        seen = np.zeros(labels.shape[:2], dtype=bool)
        seen[tuple(train[:, :2].T)] = True
        groups = {}
        for unit, ids, truth in (("triplet", test[:, :2], np.eye(len(names), dtype=bool)[test[:, 2]]),
                                 ("pair", pairs, held[tuple(pairs.T)])):
            v = scores[tuple(ids.T)]
            top = v.argmax(axis=1)
            in_fit = seen[tuple(ids.T)]
            groups[unit] = {key: measure(truth[mask], top[mask]) for key, mask in (
                ("all", np.ones_like(in_fit)), ("seen", in_fit), ("unseen", ~in_fit))}
            groups[unit]["top_ties"] = int(((v == v.max(axis=1, keepdims=True)).sum(axis=1) > 1).sum())
        for key in ("all", "seen", "unseen"):
            for field in ("tp", "support"):
                assert groups["triplet"][key][field] == groups["pair"][key][field]
        folds.append(groups)
    np.testing.assert_array_equal(coverage, labels)
    summary = {}
    for unit in ("triplet", "pair"):
        summary[unit] = {}
        for key in ("all", "seen", "unseen"):
            rows = [fold[unit][key] for fold in folds]
            m = mean([row["metrics"] for row in rows])
            summary[unit][key] = dict(n=sum(row["n"] for row in rows), metrics=m,
                comparisons={f: differences(m[p], m["macro_r"], m[f]) for p, f in (
                    ("macro_p", "macro_f1"), ("macro_p", "harmonic_macro_pr"), ("hit", "harmonic_hit_r"))})
    hist = read_json(ROOT / "results_r4" / f"{dataset}_type_none_s1234.json")
    assert hist["args"]["protocol"] == "type" and hist["args"]["seed"] == 1234
    keys = ("top1_precision", "top1_recall", "top1_f1")
    native = [float(np.mean([f[k] for f in hist["folds"]])) for k in keys]
    np.testing.assert_allclose(native, [hist["summary"][k][0] for k in keys], rtol=0, atol=1e-14)
    write_json(HERE / "evidence/table3-v32/r4-top1-units.json",
               dict(types=names, targets=TARGETS, folds=folds, summary=summary,
                    native_pair_cv=dict(prf=native, comparisons=differences(*native))))


if __name__ == "__main__":
    main()
