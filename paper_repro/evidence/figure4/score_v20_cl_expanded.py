"""Score paired expanded fits and separate test coverage from refitting on legacy IDs."""
import json
import sys

import numpy as np

from replay_v20_fork_anchor import OUT, ROOT, expanded_ids
from score_v20_fork_gip import change
from score_v20_masked_fork import score_types


def main():
    sys.path.insert(0, str(ROOT))
    from faithful_repro.code.faithful_round2 import top1

    csv = ROOT/"v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv"
    triplets = np.loadtxt(csv, delimiter=",", dtype=int)-1
    with np.load(ROOT/"faithful_repro/data/v2.0.npz") as ds:
        multi = ds["Y"].astype(bool)
    rebuilt = np.zeros_like(multi)
    rebuilt[tuple(triplets.T)] = True
    np.testing.assert_array_equal(rebuilt, multi)
    baseline = json.loads((OUT/"fork-fit-only-cl-seed1234-five-folds.json").read_bytes())
    rows = []
    with np.load(OUT/"fork-splits.npz") as splits:
        for k in range(1, 6):
            fit, test = expanded_ids(splits, k)
            y = splits["scalar"][tuple(test.T)]
            n = len(splits[f"test{k}"])
            groups = {"all":slice(None), "legacy":slice(n), "added":slice(n, None)}
            scored = {name:{} for name in groups}
            row = {"fold":k}
            for arm, infix in (("full", ""), ("no_cl", "-no-cl")):
                prefix = f"fork-fit-only{infix}-seed1234"
                path = OUT/f"{prefix}-1498-fold{k}"
                with np.load(path.with_suffix(".npz")) as z, np.load(OUT/f"{prefix}-fold{k}.npz") as old:
                    for key, expected in (("test", test), ("fit", fit), ("labels", y),
                                          ("visible_in_first_forward", np.zeros_like(y))):
                        np.testing.assert_array_equal(z[key], expected)
                    assert z["training_seed"] == 1234 and z["gip_source_pairs_after_mask"] == 5430-len(test)
                    assert z["initial_parameters_sha256"].item() == old["initial_parameters_sha256"].item() == baseline["folds"][k-1]["audit"]["initial_parameters_sha256"]
                    if arm == "no_cl":
                        assert z["zero_cl_forwards"] == 650 and z["cl_leaf_backward_calls"] == 1300
                    row[f"all_labels_{arm}"] = top1(multi[tuple(test.T)], z["scores"][:,1:5])
                    for name, part in groups.items():
                        scored[name][arm] = score_types(z["scores"][part,1:5], y[part], path if name=="all" else None)
                    np.testing.assert_array_equal(old["test"], test[:n])
                    np.testing.assert_array_equal(old["labels"], y[:n])
                    old_scores = score_types(old["scores"][:,1:5], y[:n])
                    assert old_scores[1] == baseline["folds"][k-1][arm]
                    row[f"refit_{arm}"] = change(old_scores, scored["legacy"][arm], y[:n])
            for name, arms in scored.items():
                row[name] = dict(full=arms["full"][1], no_cl=arms["no_cl"][1],
                                 **change(arms["full"], arms["no_cl"], y[groups[name]]))
            rows.append(row)
    summary = {}
    for name in groups:
        full, no_cl = [np.mean([row[name][arm]["prf"] for row in rows], axis=0) for arm in ("full", "no_cl")]
        summary[name] = dict(full_prf=full.tolist(), no_cl_prf=no_cl.tolist(), delta_prf=(no_cl-full).tolist(),
                             full_hits=sum(sum(row[name]["full"]["hits"]) for row in rows),
                             no_cl_hits=sum(sum(row[name]["no_cl"]["hits"]) for row in rows))
    old = baseline["no_cl_minus_full"][2]
    restricted = summary["legacy"]["delta_prf"][2]
    all_pairs = summary["all"]["delta_prf"][2]
    report = dict(folds=rows, mean=summary, old_fit_old_test_delta_f1=old,
                  refit_change_in_delta_f1=restricted-old, coverage_change_in_delta_f1=all_pairs-restricted,
                  all_labels_mean_f1={arm:np.mean([r[f"all_labels_{arm}"]["top1_f1"] for r in rows])
                                      for arm in ("full", "no_cl")},
                  paper_delta_f1=baseline["paper_delta"][2])
    (OUT/"cl-expanded-five-folds.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
