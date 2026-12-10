"""Pair the fully masked v2.0 fork with its native no_hgt ablation on the five test folds."""
import argparse
import json

import numpy as np

from replay_v20_fork_anchor import OUT
from score_v20_fork_gip import change
from score_v20_masked_fork import score_types


def summarize(direct_fusion=False):
    baseline = json.loads((OUT/"fork-fit-only-five-folds.json").read_bytes())
    paper = json.loads((OUT.parent/"haswell-paired/summary.json").read_bytes())["paper_prf_full_and_without_hgt"]
    paper_delta = np.subtract(paper[1], paper[0])
    rows, seen = [], set()
    prefixes = {"full":"fork-fit-only", "no_hgt":"fork-fit-only-no-hgt"}
    if direct_fusion:
        prefixes["direct"] = "fork-fit-only-direct-fusion"
    with np.load(OUT/"fork-splits.npz") as splits:
        for fold, ref in enumerate(baseline["folds"], 1):
            fit, test = splits[f"train{fold}"], splits[f"test{fold}"]
            y = splits["scalar"][tuple(test.T)]
            ids = set(map(tuple,test))
            assert ref["fold"] == fold and len(ids) == len(y) == 268 and seen.isdisjoint(ids)
            seen.update(ids)
            scores = {}
            for arm, prefix in prefixes.items():
                path = OUT/f"{prefix}-fold{fold}"
                with np.load(path.with_suffix(".npz")) as z:
                    for key, expected in (("fit",fit), ("test",test), ("labels",y), ("visible_in_first_forward",np.zeros_like(y))):
                        np.testing.assert_array_equal(z[key], expected)
                    assert z["gip_source_pairs_after_mask"] == 5004
                    scores[arm] = score_types(z["scores"][:,1:5], y, path)
                    if arm == "no_hgt":
                        calls = {key:int(z[key]) for key in ("hgt","predictor_train","predictor_eval","directly_from_transforms")}
                        assert calls == dict(hgt=0, predictor_train=650, predictor_eval=1, directly_from_transforms=651)
                    if arm == "direct":
                        direct_calls = {key:int(z[key]) for key in ("hgt","predictor_train","predictor_eval","directly_from_fusion")}
                        assert direct_calls == dict(hgt=0, predictor_train=650, predictor_eval=1, directly_from_fusion=651)
            assert {**scores["full"][1], "fold":fold} == ref
            effect = change(scores["full"], scores["no_hgt"], y)
            rows.append(dict(fold=fold, full=scores["full"][1], no_hgt=scores["no_hgt"][1], **effect, calls=calls))
            if direct_fusion:
                rows[-1].update(direct=scores["direct"][1], direct_calls=direct_calls,
                                direct_vs_full=change(scores["full"],scores["direct"],y),
                                direct_vs_native=change(scores["no_hgt"],scores["direct"],y))
    assert len(seen) == baseline["unique_test"] == 1340 and len(rows) == 5
    mean = np.mean([r["no_hgt"]["prf"] for r in rows],axis=0)
    delta = np.mean([r["delta_prf"] for r in rows],axis=0)
    np.testing.assert_allclose(mean-baseline["mean_prf"],delta,atol=1e-14,rtol=0)
    totals = {key:sum(r[key] for r in rows) for key in ("changed","gained","lost")}
    report = dict(folds=rows, unique_test=len(seen), full_prf=baseline["mean_prf"], no_hgt_prf=mean.tolist(),
                  no_hgt_minus_full=delta.tolist(), paper_full_and_no_hgt=paper, paper_delta=paper_delta.tolist(),
                  difference_in_delta=(delta-paper_delta).tolist(), **totals)
    output = "fork-fit-only-hgt-five-folds.json"
    if direct_fusion:
        report["direct_prf"] = np.mean([r["direct"]["prf"] for r in rows],axis=0).tolist()
        for comparison in ("direct_vs_full","direct_vs_native"):
            report[comparison] = {key:sum(r[comparison][key] for r in rows) for key in ("changed","gained","lost")}
            report[comparison]["mean_delta_prf"] = np.mean([r[comparison]["delta_prf"] for r in rows],axis=0).tolist()
        report["direct_delta_minus_paper_delta"] = (report["direct_vs_full"]["mean_delta_prf"]-paper_delta).tolist()
        output = "fork-fit-only-direct-fusion-five-folds.json"
    (OUT/output).write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct-fusion",action="store_true",help="Compare direct fused embeddings with both reference arms.")
    summarize(parser.parse_args().direct_fusion)
