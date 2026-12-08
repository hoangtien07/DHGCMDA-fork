"""Rescore paired Figure 4a checkpoints on the four named v2.0 types and each alternative."""
import json

import numpy as np
from sklearn.metrics import precision_recall_fscore_support

from check_harmonic import LABELS, PANEL
from score_v32_anchor_times import BASE


def scores(truth, calls):
    predicted = np.eye(truth.shape[1], dtype=bool)[calls]
    hit = (truth & predicted).any(axis=1)
    assert truth.any(axis=1).all() and truth.any(axis=0).all()
    result = {}
    for average in ("samples", "macro", "micro"):
        p, r, f, _ = precision_recall_fscore_support(truth, predicted, average=average, zero_division=0)
        result[average] = [p, r, f]
    p = hit.mean()
    r = result["macro"][1]
    result["r4"] = [p, r, 2*p*r/(p+r) if p+r else 0.]
    size = truth.sum(axis=1)
    np.testing.assert_allclose(result["samples"], [p, (hit/size).mean(), (2*hit/(1+size)).mean()],
                               atol=1e-14, rtol=0)
    return result


def main():
    with np.load(BASE.parents[3] / "faithful_repro/data/v3.2_ref_MDAv3.2-3.npz") as data:
        tensor, names = data["Y"] > 0, data["type_names"].tolist()
    paper = np.array([PANEL["v3.2"][LABELS.index(arm)] for arm in ("DHGCMDA", "w/o DV")])/10000
    report = {"target_prf": paper.tolist(), "types": names, "runs": {}}
    for split, fit, folder in ((1234,1234,""), (1,1,"seed1"), (2,2,"seed2"),
                               (1,2,"split1-fit2"), (2,1,"split2-fit1")):
        root = BASE / folder
        fold_truth, probabilities, fold_ids = [], [], []
        for fold in range(5):
            arms = []
            for arm in ("none", "no_dv"):
                with np.load(root / f"fold{fold}-{arm}.npz") as data:
                    pairs, truth, prob = data["test"], data["truth"], data["probabilities"]
                    assert str(data["arm"]) == arm and int(data["seed"]) == fit
                    assert int(data["split_seed"] if "split_seed" in data else data["seed"]) == split
                    assert np.isfinite(prob).all() and prob.shape == truth.shape == (1747, 5)
                    np.testing.assert_array_equal(truth, tensor[tuple(pairs.T)])
                    if arm == "none":
                        fold_ids.append(pairs)
                        fold_truth.append(truth)
                    else:
                        np.testing.assert_array_equal(pairs, fold_ids[-1])
                    arms.append(prob)
            probabilities.append(arms)
        np.testing.assert_array_equal(np.unique(np.concatenate(fold_ids), axis=0), np.argwhere(tensor.any(2)))
        y = np.concatenate(fold_truth)
        run = {}
        for omitted in [None, *names]:
            channels = np.array([name != omitted for name in names])
            restricted = y[:, channels]
            policies = {"positive_in_scope": restricted.any(1)}
            if omitted:
                policies["no_omitted_label"] = ~y[:, names.index(omitted)]
            for policy, keep in policies.items():
                counts = [int(mask.sum()) for mask in np.split(keep, 5)]
                row = {"pairs": sum(counts), "fold_counts": counts, "ties": [], "changed_top1": [],
                       "fold_mean": {}, "pooled": {}}
                for arm in range(2):
                    prob = np.concatenate([pair[arm] for pair in probabilities])[keep]
                    available = prob[:, channels]
                    calls = available.argmax(axis=1)
                    row["ties"].append(int(((available == available.max(axis=1, keepdims=True)).sum(1)>1).sum()))
                    row["changed_top1"].append(int((np.flatnonzero(channels)[calls] != prob.argmax(1)).sum()))
                    truth = restricted[keep]
                    pooled = scores(truth, calls)
                    cuts = np.cumsum(counts)[:-1]
                    fold_scores = [scores(labels, predictions) for labels, predictions in
                                   zip(np.split(truth, cuts), np.split(calls, cuts), strict=True)]
                    for method, values in pooled.items():
                        row["pooled"].setdefault(method, []).append(values)
                        row["fold_mean"].setdefault(method, []).append(
                            np.mean([v[method] for v in fold_scores], axis=0).tolist())
                run[f"{omitted or 'five'}:{policy}"] = row
        previous = json.loads((root/"summary.json").read_bytes())["means"]
        for scorer, keys in (("samples", ("sample_full","sample_single")), ("r4", ("full","single"))):
            np.testing.assert_allclose(run["five:positive_in_scope"]["fold_mean"][scorer],
                                       [previous[k] for k in keys], atol=1e-14, rtol=0)
        report["runs"][f"{split}/{fit}"] = run
    comparisons = []
    for seeds, run in report["runs"].items():
        for case, row in run.items():
            if case.startswith("five:"):
                continue
            for aggregation in ("fold_mean", "pooled"):
                for scorer, values in row[aggregation].items():
                    comparisons.append({"seeds": seeds, "case": case, "aggregation": aggregation,
                                        "scorer": scorer, "pairs": row["pairs"], "prf": values,
                                        "max_abs_gap": float(np.abs(np.asarray(values) - paper).max())})
    report["maximum_observed_per_cell"] = np.max([r["prf"] for r in comparisons], axis=0).tolist()
    report["by_omitted_type"] = {}
    for name in names:
        cases = [r for r in comparisons if r["case"].split(":")[0] == name]
        report["by_omitted_type"][name] = {
            "cases": len(cases), "within_0.1_with_rounding": sum(r["max_abs_gap"] <= .10005 for r in cases),
            "closest": min(cases, key=lambda r: r["max_abs_gap"])}
    (BASE / "four-type-scoring.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
