"""Compare existence and joint scoring on the same locked v3.2 triplet population."""

import numpy as np

from check_r4_negative_population import auc_credit
from check_v32_negative_population import cut_counts, paths, tail
from check_v32_native_triplet import OUT, inputs, prep
from research_score import binary, digest, mean, read_json, write_json
from score_v20_release_population import evaluate
from summarize_v32_native_triplet import PAPER, rank_metrics
from trace_table3_metrics import released_functions


METRICS = ("expected_auc", "expected_draw_aupr", "expected_draw_f1")


def within_pair(scores, labels, test):
    m, d, k = test.T
    positive = scores[m, d, k][:, None]
    alternatives = ~labels[m, d]
    wins = (positive > scores[m, d])[alternatives]
    ties = (positive == scores[m, d])[alternatives]
    return dict(comparisons=len(wins), wins=int(wins.sum()), ties=int(ties.sum()),
                credit=float(wins.mean() + .5 * ties.mean()))


def score_fold(index, ref, binary_metric):
    _, labels, fold, _, _, native, pairs, _, contract = inputs(index, 42)
    source, path = paths(index)
    meta = read_json(source.with_suffix(".json"))
    assert meta["scores_sha256"] == ref["source_sha256"] == digest(source)
    assert contract["split_sha256"] == meta["split_sha256"] == ref["split_sha256"]
    assert ref["fold"] == index and ref["epoch"] == meta["best_epoch"] and ref["population_sha256"] == digest(path)
    h = np.load(path, mmap_mode="r")
    with np.load(source) as archive:
        np.testing.assert_array_equal(archive["pairs"], pairs)
        np.testing.assert_array_equal(h[tuple(pairs.T)], archive["selected"])
    channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    assert list(prep.RELEASE_TYPES) == meta["release_channels"] and labels.shape == (*h.shape[:2], len(channels))
    joint = h[:, :, :1] * h[:, :, channels]
    existence = np.broadcast_to(h[:, :, :1], labels.shape)
    val = np.vstack((fold["val"], fold["val_neg"]))
    truth = np.arange(len(val)) < len(fold["val"])
    test = fold["test"]
    assert labels[tuple(test.T)].all() and np.array_equal(labels[tuple(val.T)], truth)
    val_joint = binary(truth, joint[tuple(val.T)], drop_intermediate=False)
    val_ex = binary(truth, existence[tuple(val.T)], drop_intermediate=False)
    assert val_joint == meta["metrics"]["selected"]["validation"] and val_joint["threshold"] == ref["validation_threshold"]
    pos_joint, pos_ex = joint[tuple(test.T)], existence[tuple(test.T)]
    draws = {}
    for name, ids in (("native_draws", native), ("r4_draws", fold["test_negs"])):
        assert ids.shape == (10, *test.shape) and not labels[tuple(ids.reshape(-1, 3).T)].any()
        draws[name] = {}
        for arm, tensor, pos, threshold in (("joint", joint, pos_joint, val_joint["threshold"]),
                                            ("existence", existence, pos_ex, val_ex["threshold"])):
            results = [rank_metrics(pos, tensor[tuple(neg.T)], threshold) for neg in ids]
            draws[name][arm] = mean(results)
            if arm == "existence":
                published_code = []
                for neg, row in zip(ids, results, strict=True):
                    scores = np.r_[pos, tensor[tuple(neg.T)]]
                    values = binary_metric(np.arange(len(scores)) < len(pos), scores)
                    np.testing.assert_allclose(values[:2], [row["auc"], row["aupr"]], rtol=0, atol=1e-12)
                    assert 0 < values[2] <= row["f1_test_ceiling"] + 1e-12
                    published_code.append(dict(auc=float(values[0]), aupr=float(values[1]), f1=float(values[2])))
                draws[name]["release_binary"] = mean(published_code)
            if arm == "joint":
                np.testing.assert_allclose([draws[name][arm][k] for k in PAPER],
                                           [meta["metrics"]["selected"][name][k] for k in PAPER], rtol=0, atol=1e-12)
    unknown = ~labels
    typed = labels.any(2)[:, :, None]
    pools = {}
    for name, mask in (("all_unknown", unknown), ("unrecorded_pair", unknown & ~typed),
                       ("other_type_on_recorded_pair", unknown & typed)):
        neg_joint, neg_ex = joint[mask], existence[mask]
        row = evaluate(pos_ex, neg_ex, val_ex["threshold"])
        baseline = ref["pools"][name]
        assert row["candidates"] == baseline["candidates"] and row["positives"] == baseline["positives"]
        diff = {k: row[k] - baseline[k] for k in METRICS}
        per_neg = auc_credit(pos_ex, neg_ex) - auc_credit(pos_joint, neg_joint)
        np.testing.assert_allclose(per_neg.mean(), diff["expected_auc"], rtol=0, atol=1e-12)
        pools[name] = dict(existence=row, joint={k: baseline[k] for k in METRICS}, difference=diff)
    within = {arm: within_pair(s, labels, test) for arm, s in (("existence", existence), ("joint", joint))}
    assert within["existence"]["credit"] == .5 and within["existence"]["comparisons"] == within["joint"]["comparisons"]
    tp, fp = cut_counts(pos_ex, existence[unknown])
    size, n = int(unknown.sum()), len(test)
    center = float(np.max(2 * tp / (n + tp + n * fp / size)))
    return (dict(fold=index, epoch=ref["epoch"], population_sha256=ref["population_sha256"], split_sha256=ref["split_sha256"],
                 validation=dict(existence=val_ex, joint=val_joint), draws=draws, within_pair=within, pools=pools),
            (n, size, tp, fp), center)


def main():
    path = OUT / "native-fit-only-negative-population.json"
    baseline = read_json(path)
    assert baseline["split_seed"] == 42 and baseline["paper"] == PAPER and len(baseline["folds"]) == 5
    runtime, release_hashes = released_functions()
    binary_metric = runtime["Metric_fun"]().get_metrics
    results = [score_fold(i, ref, binary_metric) for i, ref in enumerate(baseline["folds"])]
    folds, tail_inputs, centers = zip(*results, strict=True)
    assert sum(f["pools"]["all_unknown"]["existence"]["positives"] for f in folds) == baseline["test_positives"]
    pools = {}
    for name in folds[0]["pools"]:
        per_fold = [f["pools"][name] for f in folds]
        pools[name] = {arm: mean([{k: row[arm][k] for k in METRICS} for row in per_fold])
                       for arm in ("existence", "joint", "difference")}
    draws = {name: {arm: mean([f["draws"][name][arm] for f in folds]) for arm in ("joint", "existence", "release_binary")}
             for name in folds[0]["draws"]}
    levels = np.array(centers) + (baseline["f1_rounding_lower"] - np.mean(centers))
    assert np.all(levels > 0) and abs(levels.mean() - baseline["f1_rounding_lower"]) < 1e-12
    write_json(OUT / "native-fit-only-population-heads.json", dict(reference_sha256=digest(path), metric_source_sha256=release_hashes, folds=folds,
               pools=pools, draws=draws, existence_single_test_threshold_tail=tail(tail_inputs, levels),
               within_pair_fold_mean={a: float(np.mean([f["within_pair"][a]["credit"] for f in folds]))
                                      for a in ("joint", "existence")}))


if __name__ == "__main__":
    main()
