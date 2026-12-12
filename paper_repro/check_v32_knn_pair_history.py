"""Attribute the scalar TDRC versus refreshed KNN AUC gap to positive-pair history."""
import numpy as np

from check_v32_hgt_cadence import load_run
from check_v32_matched_auc_types import contributions
from check_v32_native_triplet import DATA, OUT, array_hash, inputs, prep
from check_v32_tdrc_scalar_fit import evaluate
from research_score import digest, mean, read_json, write_json


def contrast(left, right, weight):
    difference = dict(
        gap=left["auc"] - right["auc"],
        seen=weight * (left["auc_seen_positive"] - right["auc_seen_positive"]),
        unseen=(1 - weight) * (left["auc_unseen_positive"] - right["auc_unseen_positive"]),
        both_unseen_gap=left["auc_both_pairs_outside_fit"] - right["auc_both_pairs_outside_fit"],
    )
    np.testing.assert_allclose(difference["seen"] + difference["unseen"], difference["gap"], atol=1e-12, rtol=0)
    return difference


def unseen_type_gap(tensor, seen_pairs, test, draws, scalar_draws, periodic_draws):
    pos = test[~seen_pairs[tuple(test[:, :2].T)]]
    pos_counts = np.bincount(pos[:, 2], minlength=5)
    rows = []
    for neg, ref, periodic in zip(draws, scalar_draws, periodic_draws, strict=True):
        neg = neg[~seen_pairs[tuple(neg[:, :2].T)]]
        weight = (pos_counts @ np.bincount(neg[:, 2], minlength=5)) / (len(pos) * len(neg))
        assert 0 < weight < 1 and len(neg) == ref["negatives"]
        np.testing.assert_allclose(weight, ref["same_weight"], rtol=0, atol=1e-12)
        cells = contributions(tensor[tuple(pos.T)], tensor[tuple(neg.T)], pos[:, 2], neg[:, 2])
        np.testing.assert_allclose(cells.sum(), periodic["auc_both_pairs_outside_fit"], rtol=0, atol=1e-12)
        same = weight * ref["scalar_same"] - cells.trace()
        cross = (1 - weight) * ref["scalar_cross"] - (cells.sum() - cells.trace())
        np.testing.assert_allclose(same + cross, ref["scalar"] - cells.sum(), rtol=0, atol=1e-12)
        rows.append(dict(same_weight=weight, same=same, cross=cross))
    return mean(rows)


def run():
    path = OUT / "tdrc-scalar-fit-comparison.json"
    reference = read_json(path)
    types_path = OUT / "unseen-scalar-type-auc.json"
    type_reference = read_json(types_path)
    assert type_reference["reference_sha256"] == digest(path) and type_reference["types"] == reference["types"]
    assert digest(DATA) == reference["data_sha256"] and reference["types"] == list(prep.SOURCE_TYPES)
    channels = [1 + prep.RELEASE_TYPES.index(name) for name in prep.SOURCE_TYPES]
    rows, held_out = [], []
    for i, ref in enumerate(reference["folds"]):
        _, labels, fold, _, target, native, pairs, _, contract = inputs(i)
        assert ref["fold"] == i and ref["split_sha256"] == contract["split_sha256"]
        assert ref["fit_target_sha256"] == array_hash(target)
        seen_pairs = target.numpy() > 0
        test = fold["test"]
        seen = int(seen_pairs[tuple(test[:, :2].T)].sum())
        assert len(test) == ref["test"] and seen == ref["test_at_fit_pairs"]
        type_fold = type_reference["folds"][i]
        assert type_fold["split_sha256"] == ref["split_sha256"] and type_fold["positives"] == len(test) - seen
        held_out.append(np.ravel_multi_index(test.T, labels.shape))
        pools = {"native_draws": native, "r4_draws": fold["test_negs"]}
        weight = seen / len(test)
        fold_row = dict(fold=i, seen=seen, unseen=len(test) - seen, split_sha256=ref["split_sha256"],
                        scores_sha256={}, epochs={})
        for arm, stem in (("periodic", "native-knn-five"), ("held", "native-knn-hold-first")):
            meta, scores = load_run(f"{stem}-fold{i}")
            assert meta["native_sha256"] == contract["native_sha256"] and meta["split_sha256"] == ref["split_sha256"]
            assert meta["fit_target_sha256"] == ref["fit_target_sha256"]
            assert meta["source_channels"] == list(prep.SOURCE_TYPES) and meta["release_channels"] == list(prep.RELEASE_TYPES)
            np.testing.assert_array_equal(scores["pairs"], pairs)
            fold_row["scores_sha256"][arm] = meta["scores_sha256"]
            for epoch in ("epoch10", "epoch30"):
                heads = scores[epoch]
                tensor = np.full(labels.shape, np.nan, dtype=heads.dtype)
                tensor[tuple(pairs.T)] = heads[:, [0]] * heads[:, channels]
                measured = evaluate(tensor, fold, pools, seen_pairs)
                epoch_row = fold_row["epochs"].setdefault(epoch, {})
                for pool, values in measured["pools"].items():
                    scalar = ref["scalar"]["pools"][pool]
                    np.testing.assert_allclose(values["mean"]["auc"], meta["metrics"][epoch][pool]["auc"],
                                               atol=1e-12, rtol=0)
                    gaps = [contrast(a, b, weight) for a, b in zip(scalar["draws"], values["draws"], strict=True)]
                    result = epoch_row.setdefault(pool, {})
                    result["scalar_minus_" + arm] = mean(gaps)
                    if arm == "periodic":
                        parts = unseen_type_gap(tensor, seen_pairs, test, pools[pool],
                                                type_fold["pools"][pool]["draws"], values["draws"])
                        np.testing.assert_allclose(parts["same"] + parts["cross"],
                                                   result["scalar_minus_periodic"]["both_unseen_gap"], atol=1e-12, rtol=0)
                        result["unseen_type_contributions"] = parts
                    for label, source in (("scalar", scalar), (arm, values)):
                        result[label] = {k: v for k, v in source["mean"].items() if k.startswith("auc")}
                    if arm == "held":
                        result["periodic_minus_held"] = contrast(result["periodic"], result["held"], weight)
        rows.append(fold_row)
    np.testing.assert_array_equal(np.sort(np.concatenate(held_out)), np.flatnonzero(labels))
    summary = {}
    for epoch, pools in rows[0]["epochs"].items():
        summary[epoch] = {}
        for pool, fields in pools.items():
            entries = [r["epochs"][epoch][pool] for r in rows]
            summary[epoch][pool] = {key: mean([v[key] for v in entries]) for key in fields}
    return dict(tdrc_reference_sha256=digest(path), type_reference_sha256=digest(types_path), seen=sum(r["seen"] for r in rows),
                unseen=sum(r["unseen"] for r in rows), folds=rows, summary=summary,
                aggregation="Seen means a positive fit pair. Keep all negatives for the additive contributions. "
                            "Weight by positive support within fold, average 10 draws then five folds equally. "
                            "both_unseen_gap also restricts negatives and is a separate conditional AUC difference.")


if __name__ == "__main__":
    write_json(OUT / "native-knn-pair-history.json", run())
