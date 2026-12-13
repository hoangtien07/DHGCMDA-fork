"""Compare scalar and all-label supervision on the same held-out B/C miss IDs."""
import numpy as np

import check_v32_native_triplet as port
from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import FULL_COUNTS, SCALAR_FULL_COUNTS
from check_v32_outer_refit_matched_negatives import stem
from research_score import binary, digest, read_json, write_json
from summarize_v32_native_triplet import POOLS


CHANNELS = [1 + port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES]


def original_misses():
    prior = read_json(port.OUT / "split42-refit-common-misses.json")
    coverage, misses = [], []
    for row in prior["folds"]:
        i = row["fold"]
        _, labels, split, _, _, _, pairs, lookup, contract = port.inputs(i, 42)
        test = split["test"]
        m, d, k = test.T
        flat = np.ravel_multi_index(test.T, labels.shape)
        coverage.extend(flat)
        missed = np.ones(len(test), bool)
        for arm, expected in zip(("inner", "outer"), row["sources"], strict=True):
            path = stem(i, arm).with_suffix(".npz")
            assert digest(path) == expected and read_json(path.with_suffix(".json"))["split_sha256"] == contract["split_sha256"]
            with np.load(path) as data:
                np.testing.assert_array_equal(data["pairs"], pairs)
                h = data["heads"][lookup[m, d]]
            missed &= h[:, 0] * h[np.arange(len(k)), np.asarray(CHANNELS)[k]] < row["threshold"]
        np.testing.assert_array_equal(np.bincount(k[missed], minlength=5), row["common_misses"])
        misses.extend(flat[missed])
    np.testing.assert_array_equal(np.sort(coverage), np.flatnonzero(labels))
    return np.sort(misses)


def inspect(index, cohort):
    _, labels, split, _, target, native, pairs, lookup, contract = port.inputs(index)
    test = split["test"]
    flat = np.ravel_multi_index(test.T, labels.shape)
    keep = np.isin(flat, cohort)
    assert not np.intersect1d(flat, np.ravel_multi_index(split["train"].T, labels.shape)).size
    models = [load_run(f"{name}-fold{index}-selected") for name in (SCALAR_FULL_COUNTS, FULL_COUNTS)]
    a, b = [model[0] for model in models]
    for field in ("seed", "config_sha256", "split_sha256", "fit_negative_ids", "fit_target_sha256",
                  "view_sha256", "knn_input_sha256", "type_loss_weights", "type_loss_counts"):
        assert a[field] == b[field], field
    assert a["split_sha256"] == contract["split_sha256"]
    mask = np.zeros((*labels.shape[:2], 5), dtype=bool)
    m, d, k = split["train"].T
    mask[m, d, np.asarray(CHANNELS)[k] - 1] = True
    assert b["fit_type_mask_sha256"] == port.array_hash(mask) and "fit_type_mask_sha256" not in a
    scalar_counts = np.bincount(target.numpy().astype(int).ravel(), minlength=6)[1:]
    full_counts = mask.sum((0, 1))
    np.testing.assert_array_equal(scalar_counts, a["fit_counts"])
    np.testing.assert_array_equal(full_counts, b["type_loss_counts"])
    order = np.asarray(CHANNELS) - 1
    weights = np.asarray(a["type_loss_weights"])[order]
    training = {}
    for name, counts in (("scalar", scalar_counts[order]), ("all_labels", full_counts[order])):
        mass = counts * weights
        training[name] = dict(counts=counts.tolist(), normalized_mass=(mass / mass.sum()).tolist())
    points, cuts = [], []
    for meta, data in models:
        np.testing.assert_array_equal(data["pairs"], pairs)
        h = data["epoch30"]
        joint = h[:, :1] * h[:, CHANNELS]
        val = np.vstack((split["val"], split["val_neg"]))
        m, d, k = val.T
        assert lookup[m, d].min() >= 0
        metrics = binary(np.arange(len(val)) < len(split["val"]), joint[lookup[m, d], k], drop_intermediate=False)
        assert metrics == meta["metrics"]["epoch30"]["validation"]
        points.append(joint)
        cuts.append(metrics["threshold"])
    m, d, k = test.T
    ix = lookup[m, d]
    assert ix.min() >= 0
    query = np.stack([s[ix, k] for s in points])
    calls = {"scalar_cut": query >= cuts[0], "own_cuts": query >= np.asarray(cuts)[:, None]}
    rows = []
    for kind in range(5):
        selected = keep & (k == kind)
        unknown = ~labels[m[selected], d[selected]]
        row = dict(support=int(selected.sum()), available_comparisons=int(unknown.sum()))
        for name, (old, new) in calls.items():
            row[name] = np.bincount((2 * old.astype(int) + new)[selected], minlength=4).tolist()
            other = ~keep & (k == kind)
            row[name + "_outside"] = np.bincount((2 * old.astype(int) + new)[other], minlength=4).tolist()
        # Compare the held-out type to every unrecorded type for the same pair.
        for arm, s in zip(("scalar", "all_labels"), points, strict=True):
            block = s[ix[selected]]
            q = block[:, kind, None]
            row[arm + "_wins2"] = int(((2 * (q > block) + (q == block)) * unknown).sum())
        rows.append(row)
    pools = {}
    for pool, draws in zip(POOLS, (native, split["test_negs"]), strict=True):
        nm, nd, nk = draws.transpose(2, 0, 1)
        nix = lookup[nm, nd]
        assert nix.min() >= 0 and not labels[nm, nd, nk].any()
        comparison = {}
        for name, eligible in calls.items():
            for j, arm in enumerate(("scalar", "all_labels")):
                tp = int(eligible[j].sum())
                fp = (points[j][nix, nk] >= (cuts[0] if name == "scalar_cut" else cuts[j])).sum(1)
                f1 = float(np.mean(2 * tp / (len(test) + tp + fp)))
                if name == "own_cuts":
                    np.testing.assert_allclose(f1, models[j][0]["metrics"]["epoch30"][pool]["f1_validation"],
                                               rtol=0, atol=1e-12)
                comparison[name + "_" + arm] = dict(f1=f1, tp=tp, fp_mean=float(fp.mean()))
        pools[pool] = comparison
    return dict(fold=index, seed=a["seed"], split_sha256=a["split_sha256"],
                sources=[a["scores_sha256"], b["scores_sha256"]], validation_thresholds=cuts,
                training=training, types=rows, pools=pools), flat, np.flatnonzero(labels)


def evaluate():
    cohort = original_misses()
    ids, folds = [], []
    for i in range(5):
        row, flat, expected = inspect(i, cohort)
        folds.append(row)
        ids.extend(flat)
    np.testing.assert_array_equal(np.sort(ids), expected)
    by_type = []
    for kind in range(5):
        records = [r["types"][kind] for r in folds]
        by_type.append({key: np.sum([r[key] for r in records], axis=0).tolist() for key in records[0]})
    assert sum(r["support"] for r in by_type) == len(cohort) == 1506
    assert sum(sum(r["own_cuts_outside"]) for r in by_type) + len(cohort) == len(expected)
    means = {p: {key: float(np.mean([r["pools"][p][key]["f1"] for r in folds]))
                 for key in folds[0]["pools"][p]} for p in POOLS}
    training = {arm: {k: np.mean([f["training"][arm][k] for f in folds], axis=0).tolist()
                      for k in ("counts", "normalized_mass")} for arm in ("scalar", "all_labels")}
    return dict(types=port.prep.SOURCE_TYPES, epoch=30, calls=["both_below", "all_only", "scalar_only", "both_pass"],
                cohort=by_type, mean_training=training, mean_f1=means, folds=folds)


if __name__ == "__main__":
    result = evaluate()
    write_json(port.OUT / "refit-misses-label-supervision.json", result)
    print(result["cohort"], result["mean_f1"])
