"""Attribute four-type R4 pair-F1 to the predicted type, preserving paired fold IDs."""
import json

import numpy as np

from check_v32_prediction_mix import OUT, R4, credits, fit_reference, permuted_calls


def main():
    dest = OUT / "four-type-fit"
    summary = json.loads((dest/"summary.json").read_bytes())
    with np.load(R4/"data/v3.2_ref_MDAv3.2-3.npz") as data:
        types = data["type_names"].tolist()
        assert types.pop() == "tissue"
        labels = data["Y"][:, :, :4] > 0
    folds, all_ids = [], []
    for f in range(5):
        with np.load(dest/f"fold{f}-none.npz") as full, np.load(dest/f"fold{f}-no_dv.npz") as single:
            for field in ("train", "val", "test", "truth"):
                np.testing.assert_array_equal(full[field], single[field])
            ids, truth, train = full["test"], full["truth"], full["train"]
            np.testing.assert_array_equal(truth, labels[tuple(ids.T)])
            all_ids.append(ids)
            calls = np.stack([np.eye(len(types))[z["probabilities"].argmax(1)] for z in (full, single)])
        hit = calls * truth
        credit = credits(truth)
        observed = (calls * credit).mean(axis=1)
        # Expected contributions with the two calls moved together within the same group.
        expected, fit_estimates = {}, {}
        train_credit = credits(labels[tuple(train.T)])
        for key, groups, fit_groups in (("fold", np.zeros(len(ids), int), np.zeros(len(train), int)),
                                        ("disease", ids[:, 1], train[:, 1]), ("mirna", ids[:, 0], train[:, 0])):
            by_type, _, movable = permuted_calls(credit, calls, groups)
            expected[key] = by_type.tolist()
            estimate, fallback = fit_reference(train_credit, fit_groups, groups, calls)
            fit_estimates[key] = {"delta":estimate, "fallback_ids":fallback, "movable_test_ids":movable}
        switch = np.einsum("ik,ij->kj", calls[0], calls[1]).astype(int)
        # Signed contribution counted by *transition*, including a change between two true labels.
        row_delta = ((calls[1]-calls[0])*credit).sum(1)
        transition_f1 = np.einsum("i,ik,ij->kj", row_delta, calls[0], calls[1])/len(ids)
        np.testing.assert_allclose(transition_f1.sum(), (observed[1]-observed[0]).sum(), atol=1e-14)
        folds.append({"fold":f, "n":len(ids), "support":truth.sum(0).tolist(),
                      "calls":calls.sum(1).astype(int).tolist(), "tp":hit.sum(1).astype(int).tolist(),
                      "f1_credit":observed.tolist(), "expected_credit":expected, "fit_estimates":fit_estimates,
                      "switch_counts":switch.tolist(), "switch_f1_delta":transition_f1.tolist()})
    ids = np.concatenate(all_ids)
    assert len(ids) == 6342
    np.testing.assert_array_equal(np.unique(ids, axis=0), np.argwhere(labels.any(2)))
    totals = {k:np.sum([row[k] for row in folds], axis=0).tolist()
              for k in ("support", "tp", "calls", "switch_counts")}
    observed = np.mean([r["f1_credit"] for r in folds], axis=0)
    delta = observed[1]-observed[0]
    for i, arm in enumerate(("none", "no_dv")):
        ref = summary["arms"][arm]["four_type_fit"]
        np.testing.assert_allclose(observed[i].sum(), ref["fold_mean"]["samples"][2], rtol=0, atol=1e-14)
        np.testing.assert_allclose(np.array(totals["tp"][i])/totals["support"], ref["recall_by_type_pooled"])
    controls = {}
    for key in folds[0]["expected_credit"]:
        expected = np.mean([r["expected_credit"][key] for r in folds], axis=0)
        expected_delta = expected[1]-expected[0]
        controls[key] = {"expected_f1":expected.sum(1).tolist(), "expected_delta_by_type":expected_delta.tolist(),
                         "expected_delta":float(expected_delta.sum()),
                         "observed_minus_expected_delta":float((delta-expected_delta).sum()),
                         "fit_reference_delta":float(np.mean([r["fit_estimates"][key]["delta"] for r in folds])),
                         "fallback_ids":sum(r["fit_estimates"][key]["fallback_ids"] for r in folds),
                         "movable_test_ids":sum(r["fit_estimates"][key]["movable_test_ids"] for r in folds)}
    report = {"types":types, "arm_order":["none","no_dv"], "counts":totals, "delta_by_type":delta.tolist(),
              "mean_switch_f1_delta":np.mean([r["switch_f1_delta"] for r in folds], axis=0).tolist(),
              "controls":controls, "folds":folds}
    (dest/"type-counts.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
