"""Separate type-matrix masking and GIP masking on the matched-start v2.0 folds."""
import hashlib
import io
import json
import subprocess

import numpy as np

from replay_v20_fork_anchor import OUT, ROOT, SOURCE
from score_v20_masked_fork import score_types


def change(before, after, y):
    p, scores = before
    q, next_scores = after
    return dict(delta_prf=np.subtract(next_scores["prf"], scores["prf"]).tolist(),
                changed=int((p != q).sum()), gained=int(((p != y) & (q == y)).sum()),
                lost=int(((p == y) & (q != y)).sum()))


def summarize():
    endpoints = json.loads((OUT/"fork-matched-start-vs-masked-five-folds.json").read_bytes())
    raw = subprocess.check_output(["git", "show", f"{SOURCE}:v2.0_495m383D/M_GSM.txt"], cwd=ROOT)
    digest = hashlib.sha256(np.loadtxt(io.BytesIO(raw), dtype=np.float32).tobytes()).hexdigest()
    seen, rows = set(), []
    with np.load(OUT/"fork-splits.npz") as splits:
        for ref in endpoints["folds"]:
            k = ref["fold"]
            fit, test = splits[f"train{k}"], splits[f"test{k}"]
            y = splits["scalar"][tuple(test.T)]
            ids = set(map(tuple, test))
            assert len(ids) == len(y) == 268 and not seen.intersection(ids) and ref["same_start"]
            seen.update(ids)
            arms = {}
            for arm, name in (("original", ref["original_scores"]), ("type_mask", f"fork-fit-original-gip-fold{k}"),
                              ("masked", f"fork-fit-only-fold{k}")):
                path = OUT/name
                with np.load(path.with_suffix(".npz")) as z:
                    for key, expected in (("fit", fit), ("test", test), ("labels", y),
                                          ("visible_in_first_forward", y if arm == "original" else np.zeros_like(y))):
                        np.testing.assert_array_equal(z[key], expected)
                    if arm == "type_mask":
                        assert z["gip_source_pairs"] == 5430 and z["gip_test_pairs"] == 268
                        assert z["gip_sha256"].item() == digest
                    if arm == "masked":
                        assert z["gip_source_pairs_after_mask"] == 5004
                    arms[arm] = score_types(z["scores"][:, 1:5], y, path)
            assert arms["original"][1] == ref["original"] and arms["masked"][1] == ref["masked"]
            type_step = change(arms["original"], arms["type_mask"], y)
            gip_step = change(arms["type_mask"], arms["masked"], y)
            np.testing.assert_allclose(np.add(type_step["delta_prf"], gip_step["delta_prf"]),
                                       ref["masked_minus_original"], rtol=0, atol=1e-14)
            with (np.load(OUT/f"fork-fit-original-gip-fold{k}-rng.npz") as a,
                  np.load(OUT/f"fork-fit-only-fold{k}-rng.npz") as b):
                rng_equal = {key: np.array_equal(a[key], b[key]) for key in a.files}
            rows.append(dict(fold=k, type_mask_scores=arms["type_mask"][1], mask_types_at_full_gip=type_step,
                             mask_gip_at_masked_types=gip_step, end_rng_equal_to_masked=rng_equal))
    assert len(rows) == 5 and len(seen) == 1340
    means = np.mean([r["type_mask_scores"]["prf"] for r in rows], axis=0)
    report = dict(unique_test=len(seen), gip_sha256_float32=digest, folds=rows,
                  original_mean_prf=endpoints["original_mean_prf"], type_mask_mean_prf=means.tolist(),
                  masked_mean_prf=endpoints["masked_mean_prf"])
    for step in ("mask_types_at_full_gip", "mask_gip_at_masked_types"):
        report[step] = {key: sum(r[step][key] for r in rows) for key in ("changed", "gained", "lost")}
        report[step]["mean_delta_prf"] = np.mean([r[step]["delta_prf"] for r in rows], axis=0).tolist()
    (OUT/"fork-gip-decomposition-five-folds.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    summarize()
