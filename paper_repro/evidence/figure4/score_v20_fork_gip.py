"""Separate type-matrix masking and GIP masking on the matched-start v2.0 folds."""
import hashlib
import argparse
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


def summarize(factorial=False):
    endpoints = json.loads((OUT/"fork-matched-start-vs-masked-five-folds.json").read_bytes())
    raw = subprocess.check_output(["git", "show", f"{SOURCE}:v2.0_495m383D/M_GSM.txt"], cwd=ROOT)
    digest = hashlib.sha256(np.loadtxt(io.BytesIO(raw), dtype=np.float32).tobytes()).hexdigest()
    if factorial:
        from scipy.spatial.distance import pdist, squareform
        raw = subprocess.check_output(["git", "show", f"{SOURCE}:v2.0_495m383D/all_mirna_disease_pairs.csv"], cwd=ROOT)
        links = np.loadtxt(io.BytesIO(raw), dtype=int, delimiter=",")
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
            if factorial:
                path = OUT/f"fork-original-types-fit-gip-fold{k}"
                with np.load(path.with_suffix(".npz")) as z:
                    for key, expected in (("fit",fit), ("test",test), ("labels",y), ("visible_in_first_forward",y)):
                        np.testing.assert_array_equal(z[key], expected)
                    background = np.zeros(splits["scalar"].shape, dtype=bool)
                    background[links[:,0]-1, links[:,1]-1] = links[:,2]>0
                    assert background.sum() == 5430 and background[splits["scalar"]>0].all()
                    background[splits["scalar"]>0] = False
                    background[tuple(fit.T)] = True
                    assert background.sum() == z["gip_source_pairs_after_mask"] == 5004
                    assert not background[tuple(test.T)].any()
                    distances = squareform(pdist(background, metric="sqeuclidean"))
                    kernel = np.exp(-distances/background.sum(axis=1).mean()).astype(np.float32)
                    assert hashlib.sha256(kernel.tobytes()).hexdigest() == z["gip_sha256"].item()
                    gip_only = score_types(z["scores"][:,1:5], y, path)
                gip_first = change(arms["original"], gip_only, y)
                type_second = change(gip_only, arms["masked"], y)
                interaction = np.subtract(gip_step["delta_prf"], gip_first["delta_prf"])
                np.testing.assert_allclose(interaction, np.subtract(type_second["delta_prf"], type_step["delta_prf"]),
                                           rtol=0, atol=1e-14)
                with (np.load(OUT/f"{path.name}-rng.npz") as a, np.load(OUT/f"{ref['original_scores']}-rng.npz") as b):
                    original_rng_equal = {key: np.array_equal(a[key], b[key]) for key in a.files}
                rows[-1].update(gip_mask_scores=gip_only[1], mask_gip_at_full_types=gip_first,
                                mask_types_at_masked_gip=type_second, interaction_prf=interaction.tolist(),
                                end_rng_equal_to_original=original_rng_equal)
    assert len(rows) == 5 and len(seen) == 1340
    means = np.mean([r["type_mask_scores"]["prf"] for r in rows], axis=0)
    report = dict(unique_test=len(seen), gip_sha256_float32=digest, folds=rows,
                  original_mean_prf=endpoints["original_mean_prf"], type_mask_mean_prf=means.tolist(),
                  masked_mean_prf=endpoints["masked_mean_prf"])
    steps = ["mask_types_at_full_gip", "mask_gip_at_masked_types"]
    output = "fork-gip-decomposition-five-folds.json"
    if factorial:
        steps.extend(["mask_gip_at_full_types", "mask_types_at_masked_gip"])
        report["gip_mask_mean_prf"] = np.mean([r["gip_mask_scores"]["prf"] for r in rows], axis=0).tolist()
        report["interaction_prf"] = np.mean([r["interaction_prf"] for r in rows], axis=0).tolist()
        output = "fork-gip-factorial-five-folds.json"
    for step in steps:
        report[step] = {key: sum(r[step][key] for r in rows) for key in ("changed", "gained", "lost")}
        report[step]["mean_delta_prf"] = np.mean([r[step]["delta_prf"] for r in rows], axis=0).tolist()
    (OUT/output).write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--factorial", action="store_true", help="Include original types with masked GIP to measure the interaction.")
    summarize(parser.parse_args().factorial)
