"""Fold-0 paired control using the order recovered from archived named HMDD records."""
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch
from sklearn.metrics import roc_auc_score

from check_r4_tdrc_v32_axes import DATA, HISTORY, OUT
from check_v32_release_r4_contract import compare_scores
from check_v32_scalar_target_pilot import fit, r4
from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES
from research_score import digest, read_json, write_json


def run():
    lineage = read_json(OUT / "scalar-label-order-lineage.json")
    order = lineage["v32"]["orders_first_to_last"]["historical_names_tissue_5"]
    for variants in lineage["v32"]["raw_hmdd"].values():
        for check in variants.values():
            assert check["closest_orders"] == [order] and check["minimum_different_over_120"] == 0
    pilot = read_json(OUT / "scalar-target-fold0.json")
    control = pilot["rows"]["last_recount"]
    split = OUT / "r4-fold0-seed1234.npz"
    meta = read_json(split.with_suffix(".json"))
    assert digest(Path(r4.__file__)) == meta["code_sha256"] and digest(HISTORY) == meta["historical_sha256"]
    assert digest(DATA) == lineage["dataset_sha256"] and digest(split) == lineage["v32"]["fit_folds"][0]["split_sha256"]
    with np.load(DATA) as z:
        data = {k: z[k] for k in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    args.epochs = 30
    assert args.epochs == pilot["epochs"] and args.seed == 1234
    torch.set_num_threads(args.threads)
    fold = r4.make_splits(data["Y"], args, np.random.default_rng(args.seed))[0]
    with np.load(split) as z:
        for name, ids in fold.items():
            np.testing.assert_array_equal(ids, z[name])
    ex, tp, observations = fit(data, fold, args, [SOURCE_TYPES.index(k) for k in reversed(order)], recount=True)
    assert observations["first_prediction_sha256"] == control["first_prediction_sha256"]
    counts = lineage["v32"]["fit_folds"][0]["supports"]["historical_names_tissue_5"]
    assert observations["retained_by_type"] == [counts[RELEASE_TYPES.index(k)] for k in SOURCE_TYPES]
    native = OUT / "tdrc-triplet-v32-scores.npz"
    assert digest(native) == pilot["native_draws_sha256"]
    measures = compare_scores(ex, tp, fold["test"], archived=False)
    pilot_scores = OUT / "scalar-target-fold0-scores.npz"
    assert digest(pilot_scores) == pilot["scores_sha256"]
    with np.load(pilot_scores) as previous:
        pairs = previous["pairs"]
        old_ex, old_tp = previous["last_recount_existence"], previous["last_recount_type"]
    saved = OUT / "historical-scalar-fold0-scores.npz"
    np.savez_compressed(saved, pairs=pairs, existence=ex[tuple(pairs.T)], type=tp[tuple(pairs.T)])
    lookup = np.full(ex.shape, -1)
    lookup[tuple(pairs.T)] = np.arange(len(pairs))
    with np.load(saved) as s, np.load(native) as z:
        draws = z["b7_0_native_neg"]
        test = np.ravel_multi_index(fold["test"].T, tp.shape)
        np.testing.assert_array_equal(test, z["b7_0_pos"])
        rows = []
        for ids in draws:
            m, d, k = np.unravel_index(np.r_[test, ids], tp.shape)
            ix = lookup[m, d]
            assert ix.min() >= 0
            y = np.arange(len(ix)) < len(test)
            old = roc_auc_score(y, old_ex[ix] * old_tp[ix, k])
            new = roc_auc_score(y, s["existence"][ix] * s["type"][ix, k])
            rows.append(dict(control_auc=float(old), historical_auc=float(new), delta=float(new - old)))
    for key, ref in (("historical_auc", measures), ("control_auc", control["scoring"])):
        np.testing.assert_allclose(np.mean([row[key] for row in rows]), ref["mean"]["joint_exact_auc"],
                                   rtol=0, atol=1e-12)
    return dict(fold=0, seed=args.seed, epoch=args.epochs, source_type_order=SOURCE_TYPES,
                order_first_to_last=order, weight_counts="retained fit scalar labels", control="last_recount",
                split_sha256=digest(split), native_sha256=digest(native), scores_sha256=digest(saved),
                **observations, scores=measures, control_scores=control["scoring"], paired_draws=rows)


if __name__ == "__main__":
    write_json(OUT / "historical-scalar-fold0.json", run())
