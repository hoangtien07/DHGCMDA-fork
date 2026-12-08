"""Decompose the paired single-view F1 change at fixed prediction frequencies."""
import hashlib
import json

import numpy as np

from check_v32_single_view_seeds import OUT, R4


def credits(truth):
    return 2.0 * truth / (1 + truth.sum(axis=1, keepdims=True))


def permuted_calls(credit, calls, groups):
    """Exact expected score of each arm when paired calls move together within groups."""
    n = len(credit)
    by_class = np.zeros((2, credit.shape[1]))
    variance = 0.0
    movable = 0
    for group in np.unique(groups):
        mask = groups == group
        w = credit[mask]
        a = calls[:, mask]
        by_class += a.sum(axis=1) * w.mean(axis=0)
        if len(w) > 1:
            movable += len(w)
            # Variance of the sum under one uniform permutation of the paired difference.
            x = a[1] - a[0]
            x -= x.mean(axis=0)
            w = w - w.mean(axis=0)
            variance += np.sum((x.T @ x) * (w.T @ w)) / (len(w)-1)
    assert variance >= -1e-10
    return by_class / n, max(0.0, variance) / n**2, movable


def fit_reference(train_credit, train_group, test_group, calls):
    size = max(train_group.max(), test_group.max()) + 1
    counts = np.bincount(train_group, minlength=size)
    sums = np.zeros((size, train_credit.shape[1]))
    np.add.at(sums, train_group, train_credit)
    avg = np.tile(train_credit.mean(axis=0), (size, 1))
    np.divide(sums, counts[:, None], out=avg, where=counts[:, None] > 0)
    value = (calls*avg[test_group]).sum(axis=2).mean(axis=1)
    return float(value[1]-value[0]), int((counts[test_group]==0).sum())


def analyse(seed, labels):
    folder = OUT if seed == 1234 else OUT / f"seed{seed}"
    summary = json.loads((folder/"summary.json").read_bytes())
    ids = np.argwhere(labels.any(2))
    np.random.default_rng(seed).shuffle(ids)
    splits = np.split(ids, 5)
    folds = []
    for f,test in enumerate(splits):
        rest = np.concatenate(splits[:f]+splits[f+1:])
        train = rest[round(0.1*len(rest)):]
        assert (len(train),len(test)) == (6289,1747)
        truth = labels[tuple(test.T)]
        train_credit, test_credit = credits(labels[tuple(train.T)]), credits(truth)
        calls = []
        for arm in ("none","no_dv"):
            with np.load(folder/f"fold{f}-{arm}.npz") as z:
                assert int(z["seed"]) == seed and str(z["arm"]) == arm
                assert json.loads(str(z["hashes"])) == summary["sha256"]
                np.testing.assert_array_equal(z["test"],test)
                np.testing.assert_array_equal(z["truth"],truth)
                calls.append(np.eye(5)[z["probabilities"].argmax(1)])
        calls = np.stack(calls)
        observed = (calls*test_credit).sum(axis=2).mean(axis=1)
        expected = {}
        for key, test_group, train_group in (
                ("fold", np.zeros(len(test),int), np.zeros(len(train),int)),
                ("mirna", test[:,0], train[:,0]), ("disease", test[:,1], train[:,1])):
            parts, var, movable = permuted_calls(test_credit,calls,test_group)
            fit_delta, fallback = fit_reference(train_credit,train_group,test_group,calls)
            expected[key] = {"expected_f1": parts.sum(axis=1).tolist(),
                             "delta": float(np.diff(parts.sum(axis=1))[0]), "delta_variance": var,
                             "delta_by_class": (parts[1]-parts[0]).tolist(),
                             "ids_in_groups_of_two_or_more":movable,
                             "fit_reference_delta":fit_delta, "fit_fallback_ids":fallback}
        prev = summary["folds"][f]
        np.testing.assert_allclose(observed,[prev["sample_full"][2],prev["sample_single"][2]],
                                   rtol=0,atol=1e-14)
        folds.append({"fold":f,"observed_f1":observed.tolist(),"call_counts":calls.sum(axis=1).astype(int).tolist(),
                      "expected":expected})
    observed = np.mean([r["observed_f1"] for r in folds],axis=0)
    delta = float(observed[1]-observed[0])
    totals = np.sum([r["call_counts"] for r in folds],axis=0)
    result = {"observed_f1":observed.tolist(), "observed_delta":delta,
              "call_count_change":(totals[1]-totals[0]).tolist(), "controls":{}, "folds":folds}
    for key in folds[0]["expected"]:
        rows = [r["expected"][key] for r in folds]
        mean = float(np.mean([r["delta"] for r in rows]))
        result["controls"][key] = {
            "permuted_delta":mean, "observed_minus_permuted":delta-mean,
            "permutation_sd":float(np.sqrt(sum(r["delta_variance"] for r in rows))/len(rows)),
            "fit_reference_delta":float(np.mean([r["fit_reference_delta"] for r in rows])),
            "movable_ids":sum(r["ids_in_groups_of_two_or_more"] for r in rows),
            "fit_fallback_ids":sum(r["fit_fallback_ids"] for r in rows)}
    return result


if __name__=="__main__":
    archive = R4/"data/v3.2_ref_MDAv3.2-3.npz"
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert digest == json.loads((OUT/"summary.json").read_bytes())["sha256"][archive.name]
    with np.load(archive) as z:
        labels, types = z["Y"]>0, z["type_names"].tolist()
    report = {"data_sha256":digest,"types":types,"by_seed":{s:analyse(s,labels) for s in (1234,1,2)}}
    (OUT/"prediction-mix.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())
