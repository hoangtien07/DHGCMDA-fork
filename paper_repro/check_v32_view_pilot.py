"""Compare pre-specified fold-0 checkpoints using the archived triplet populations."""
import numpy as np

from check_v32_native_triplet import FORK_REV, OUT, array_hash, inputs, packaged_views, prep
from research_score import digest, read_json, write_json


def draw_auc(positive, negatives):
    ordered = np.sort(positive)
    left = np.searchsorted(ordered, negatives, side="left")
    right = np.searchsorted(ordered, negatives, side="right")
    return (1 - (left + right) / (2 * len(ordered))).mean(axis=1)


def run():
    _, labels, fold, views, target, native, pairs, lookup, _ = inputs(0)
    manifest = digest(prep.DATA / "manifest.json")
    kstar = read_json(prep.HERE / "evidence/cpu-plan/v32-K_star-1234-cpu/config.json")
    assert kstar["input_manifest"]["variant"] == "standard"
    assert kstar["input_manifest"]["dataset_sha256"] == manifest
    pools = {"native_draws": native, "r4_draws": fold["test_negs"]}
    port_indices = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])
    baseline = read_json(OUT / "native-triplet-fold0.json")
    reference = read_json(OUT / "native-triplet-tdrc-order.json")["folds"][0]
    assert baseline["best_epoch"] == reference["checkpoint"] == 10
    assert baseline["scores_sha256"] == reference["scores_sha256"]
    fit = target.numpy() > 0
    rows, hashes, contrasts = {}, {}, {}
    for condition in ("fit", "full_mirna", "semantic_disease", "both", "historical_fork"):
        stem = "native-triplet-fold0" if condition == "fit" else f"native-view-fold0-{condition}"
        path = OUT / (stem + ".npz")
        meta = read_json(path.with_suffix(".json"))
        for item in ("release", "code_sha256", "seed", "parameters", "hgt_layers", "fit_target_sha256",
                     "fit_negative_ids", "split_sha256", "native_sha256", "fit_weights", "config_sha256"):
            assert meta[item] == baseline[item], (condition, item)
        if condition != "fit":
            assert meta["stop_epoch"] == 30 and set(meta["metrics"]) == {"epoch10", "epoch30"}
        inputs_used = views if condition == "fit" else packaged_views(views, labels, condition)
        assert list(map(array_hash, inputs_used)) == meta["view_sha256"]
        assert digest(path) == meta["scores_sha256"]
        hashes[condition] = meta["scores_sha256"]
        rows[condition] = {}
        with np.load(path) as z:
            np.testing.assert_array_equal(z["pairs"], pairs)
            for epoch in (10, 30):
                key = "selected" if epoch == 10 and condition == "fit" else f"epoch{epoch}"
                h = z[key]
                joint = h[:, [0]] * h[:, port_indices]

                def points(ids):
                    m, d, k = np.moveaxis(ids, -1, 0)
                    return joint[lookup[m, d], k]

                pos = points(fold["test"])
                metrics = meta["metrics"][key]
                row = {"native_protected_auc": metrics["native_protected_auc"], "within_pair": metrics["within_pair"]}
                for pool, neg in pools.items():
                    aucs = draw_auc(pos, points(neg))
                    np.testing.assert_allclose(aucs.mean(), metrics[pool]["auc"], rtol=0, atol=1e-12)
                    row[pool] = dict(**metrics[pool], auc_per_draw=aucs.tolist())
                rows[condition][epoch] = row
    for epoch in (10, 30):
        contrasts[epoch] = {}
        for pool in pools:
            tdrc = reference["pools"][pool]["mean"]["tdrc"]
            val = {k: np.array(v[epoch][pool]["auc_per_draw"]) for k, v in rows.items()}
            contrasts[epoch][pool] = dict(
                tdrc_auc=tdrc, both_minus_tdrc=float(val["both"].mean() - tdrc),
                historical_minus_standard=float((val["historical_fork"] - val["both"]).mean()),
                mean_difference_from_fit={k: float((v - val["fit"]).mean()) for k, v in val.items()},
                interaction=float((val["both"] - val["full_mirna"] - val["semantic_disease"] + val["fit"]).mean()))
    standard = packaged_views(views, labels, "both")
    old = packaged_views(views, labels, "historical_fork")
    write_json(OUT / "native-view-fold0-comparison.json", dict(
        fold=0, seed=baseline["seed"], split_sha256=baseline["split_sha256"], scores_sha256=hashes,
        historical_fork=FORK_REV, standard_manifest_sha256=manifest,
        fit_pairs=int(fit.sum()), all_pairs=int(labels.any(2).sum()), test_triplets=len(fold["test"]),
        test_triplets_at_pairs_outside_fit=int((~fit[tuple(fold["test"][:, :2].T)]).sum()),
        changed_float32_cells={k: int(np.count_nonzero(a != b)) for k, a, b in
                               zip(baseline["view_order"], views, standard, strict=True)},
        standard_to_historical_max_abs={k: float(abs(a - b).max()) for k, a, b in
                                        zip(baseline["view_order"], standard, old, strict=True)},
        rows=rows, auc_contrasts=contrasts))


if __name__ == "__main__":
    run()
