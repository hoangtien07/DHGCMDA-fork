"""Audit paired CL runs and extend the masked fork split without moving an old test ID."""
import json

import numpy as np

from check_v20_ablations import independent
from replay_v20_fork_anchor import OUT, ROOT


def f1(hits, support):
    p = sum(hits) / sum(support)
    r = np.mean(hits / support)
    return 2*p*r/(p+r)


def main():
    full, no_cl = independent()[:2]
    delta = no_cl[1] - full[1]
    report = {"round2": dict(full_f1=full[0][2], no_cl_f1=no_cl[0][2], fold_delta=delta.tolist(),
                             drop_one_fold=[np.delete(delta, i).mean() for i in range(5)])}
    with np.load(ROOT/"faithful_repro/data/v2.0.npz") as ds:
        known = ds["Y"].any(2)
    with np.load(OUT/"fork-splits.npz") as ds:
        scalar = ds["scalar"]
        np.testing.assert_array_equal(known, scalar > 0)
        legacy = [ds[f"test{k}"] for k in range(1, 6)]
        for k, test in enumerate(legacy):
            fit = np.concatenate(legacy[:k] + legacy[k+1:])
            assert set(map(tuple, fit)) == set(map(tuple, ds[f"train{k+1}"]))
    ids = np.argwhere(known)
    reserve_mask = known.copy()
    for test in legacy:
        assert len(test) == 268 and reserve_mask[tuple(test.T)].all()
        reserve_mask[tuple(test.T)] = False
    reserve = np.argwhere(reserve_mask)
    assert len(reserve) == 158
    round2_ids = ids.copy()
    np.random.default_rng(1234).shuffle(round2_ids)
    report["round2"]["reserve_by_fold"] = [int(reserve_mask[tuple(p.T)].sum())
                                          for p in np.array_split(round2_ids, 5)]

    # Assignment uses IDs only; no labels or model outputs enter the shuffle.
    np.random.default_rng(1).shuffle(reserve)
    added = np.array_split(reserve, 5)
    tests = [np.concatenate((old, extra)) for old, extra in zip(legacy, added, strict=True)]
    combined = np.concatenate(tests)
    assert len(combined) == 1498
    np.testing.assert_array_equal(np.unique(combined, axis=0), ids)
    report["extension"] = dict(index_base=0, split_seed_for_reserve=1,
                               added_test_ids=[extra.tolist() for extra in added],
                               test_sizes=[len(test) for test in tests],
                               fit_sizes=[len(ids)-len(test) for test in tests],
                               reserve_support=np.bincount(scalar[tuple(reserve.T)], minlength=5)[1:].tolist())
    report["fixed_old_predictions"] = {}
    for seed in (1, 1234):
        suffix = "" if seed == 1 else f"-seed{seed}"
        reference = json.loads((OUT/f"fork-fit-only-cl{suffix}-five-folds.json").read_bytes())
        bounds = []
        for i, (old, extra, row) in enumerate(zip(legacy, added, reference["folds"], strict=True), 1):
            extra_support = np.bincount(scalar[tuple(extra.T)], minlength=5)[1:]
            support = np.asarray(row["full"]["support"]) + extra_support
            arm_f1 = {}
            for arm, mode in (("full",""), ("no_cl","-no-cl")):
                with np.load(OUT/f"fork-fit-only{mode}{suffix}-fold{i}.npz") as ds:
                    np.testing.assert_array_equal(ds["test"], old)
                    y = scalar[tuple(old.T)]
                    np.testing.assert_array_equal(ds["labels"], y)
                    pred = ds["scores"][:,1:5].argmax(axis=1)+1
                hits = np.bincount(y[pred == y], minlength=5)[1:]
                np.testing.assert_array_equal(row[arm]["hits"], hits)
                np.testing.assert_array_equal(row[arm]["support"], np.bincount(y, minlength=5)[1:])
                arm_f1[arm] = (f1(hits, support), f1(hits+extra_support, support))
            # Both endpoints are attainable by independent hypothetical calls in the two arms.
            bounds.append([arm_f1["no_cl"][0] - arm_f1["full"][1],
                           arm_f1["no_cl"][1] - arm_f1["full"][0]])
        report["fixed_old_predictions"][seed] = dict(old_delta=reference["no_cl_minus_full"][2],
                                                    fold_bounds=bounds, mean_bounds=np.mean(bounds, axis=0).tolist())
    (OUT/"cl-coverage-inventory.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
