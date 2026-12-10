"""Score the masked fork's no_cl arm against the same five full-model test folds."""
import argparse
import json

import numpy as np

from replay_v20_fork_anchor import OUT
from score_v20_fork_gip import change
from score_v20_masked_fork import score_types


def summarize(train_seed=None):
    suffix = "" if train_seed is None else f"-seed{train_seed}"
    reference = json.loads((OUT/"fork-fit-only-five-folds.json").read_bytes())
    figure = json.loads((OUT.parent/"v20-fixed-histogram.json").read_bytes())
    paper_delta = np.subtract(figure["w/o CL"]["published"], figure["DHGCMDA"]["published"])
    rows, seen = [], set()
    with np.load(OUT/"fork-splits.npz") as splits:
        for k, ref in enumerate(reference["folds"], 1):
            fit, test = splits[f"train{k}"], splits[f"test{k}"]
            y = splits["scalar"][tuple(test.T)]
            ids = set(map(tuple, test))
            assert ref["fold"] == k and len(ids) == len(test) == 268 and seen.isdisjoint(ids)
            seen.update(ids)
            scores = {}
            initial_parameters = {}
            for arm, prefix in (("full", "fork-fit-only"), ("no_cl", "fork-fit-only-no-cl")):
                path = OUT/f"{prefix}{suffix}-fold{k}"
                with np.load(path.with_suffix(".npz")) as z:
                    for key, expected in (("fit", fit), ("test", test), ("labels", y),
                                          ("visible_in_first_forward", np.zeros_like(y))):
                        np.testing.assert_array_equal(z[key], expected)
                    assert z["gip_source_pairs_after_mask"] == 5004
                    if train_seed is not None:
                        assert int(z["training_seed"]) == train_seed
                        initial_parameters[arm] = str(z["initial_parameters_sha256"].item())
                    if arm == "no_cl":
                        audit = {key:int(z[key]) for key in ("zero_cl_forwards", "cl_leaf_backward_calls")}
                        assert audit == dict(zero_cl_forwards=650, cl_leaf_backward_calls=1300)
                    scores[arm] = score_types(z["scores"][:,1:5], y, path)
            if train_seed is None:
                assert ref == dict(fold=k, **scores["full"][1])
            else:
                assert initial_parameters["full"] == initial_parameters["no_cl"]
                audit["initial_parameters_sha256"] = initial_parameters["full"]
            rows.append(dict(fold=k, full=scores["full"][1], no_cl=scores["no_cl"][1],
                             **change(scores["full"], scores["no_cl"], y), audit=audit))
    assert len(rows) == 5 and len(seen) == reference["unique_test"] == 1340
    mean = np.mean([row["no_cl"]["prf"] for row in rows], axis=0)
    full = np.mean([row["full"]["prf"] for row in rows], axis=0)
    effect = np.mean([row["delta_prf"] for row in rows], axis=0)
    np.testing.assert_allclose(mean-full, effect, atol=1e-14, rtol=0)
    totals = {key:sum(row[key] for row in rows) for key in ("changed", "gained", "lost")}
    report = dict(folds=rows, unique_test=len(seen), full_prf=full.tolist(), no_cl_prf=mean.tolist(),
                  no_cl_minus_full=effect.tolist(), paper_full=figure["DHGCMDA"]["published"],
                  paper_no_cl=figure["w/o CL"]["published"], paper_delta=paper_delta.tolist(),
                  difference_in_delta=(effect-paper_delta).tolist(), **totals)
    if train_seed is not None:
        assert len({row["audit"]["initial_parameters_sha256"] for row in rows}) == len(rows)
        report.update(split_seed=1, training_seed=train_seed)
    (OUT/f"fork-fit-only-cl{suffix}-five-folds.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-seed", type=int)
    summarize(parser.parse_args().train_seed)
