"""Bound Table 4 F1 with one threshold per CSV type on archived v2.0 joint scores."""

import numpy as np
from check_r4_score_heads import max_test_f1
from check_v20_release_triplet import CV, archive_path, components, inputs, native_draws
from research_score import binary, digest, mean, read_json, write_json


def cut_counts(y, scores):
    assert y.any() and (~y).any() and np.isfinite(scores).all()
    order = np.argsort(-scores, kind="stable")
    ends = np.r_[np.flatnonzero(np.diff(scores[order])), len(y) - 1]
    called = np.r_[0, ends + 1]
    tp = np.r_[0, y[order].cumsum()[ends]]
    return tp, called


def pooled_oracle(groups, positives):
    # For each attainable total TP, keep the fewest positive calls.
    impossible = sum(int(called[-1]) for _, called in groups) + 1
    fewest = np.array([0])
    for tp, called in groups:
        best = np.full(len(fewest) + tp[-1], impossible)
        for hits, calls in zip(tp, called):
            dest = best[hits:hits + len(fewest)]
            np.minimum(dest, fewest + calls, out=dest)
        fewest = best
    assert len(fewest) == positives + 1
    possible = np.flatnonzero(fewest < impossible)
    hits = possible[np.argmax(2 * possible / (positives + fewest[possible]))]
    numerator, denominator = 2 * hits, positives + fewest[hits]
    # Exact certificate: no combination can exceed numerator / denominator.
    bound = sum(int(np.max(2 * tp * denominator - numerator * called)) for tp, called in groups)
    assert bound == numerator * positives
    # The first maximum selects the highest cutoff on objective ties.
    chosen = [int(np.argmax(2 * tp * denominator - numerator * called)) for tp, called in groups]
    return int(hits), int(fewest[hits]), chosen


def counts(y, predicted):
    return 2 * np.count_nonzero(y & predicted) / (y.sum() + predicted.sum())


def score_draw(y, scores, codes, thresholds, pooled_thresholds, shared):
    cuts, strata = [], []
    predicted = scores >= thresholds[codes]
    for code in range(4):
        mask = codes == code
        truth, values = y[mask], scores[mask]
        tp, called = cut_counts(truth, values)
        cuts.append((tp, called))
        metrics = binary(truth, values)
        strata.append(dict(auc=metrics["auc"], aupr=metrics["aupr"],
                           f1_validation=counts(truth, predicted[mask]),
                           f1_oracle=float(np.max(2 * tp / (truth.sum() + called)))))
    tp, called, _ = pooled_oracle(cuts, y.sum())
    pooled = binary(y, scores)
    row = dict(pooled_auc=pooled["auc"], pooled_aupr=pooled["aupr"],
               pooled_shared_validation=counts(y, scores >= shared),
               pooled_shared_oracle=max_test_f1(scores[y], scores[~y]),
               pooled_four_validation=counts(y, predicted), pooled_four_oracle=2 * tp / (y.sum() + called))
    row["pooled_four_optimized_on_pooled_validation"] = counts(y, scores >= pooled_thresholds[codes])
    row.update({"macro_" + key: value for key, value in mean(strata).items()})
    assert max(row["pooled_shared_oracle"], row["pooled_four_validation"],
               row["pooled_four_optimized_on_pooled_validation"]) <= row["pooled_four_oracle"] + 1e-14
    assert row["macro_f1_validation"] <= row["macro_f1_oracle"] + 1e-14
    return dict(metrics=row, positive=int(y.sum()), oracle_tp=tp, oracle_called=called)


def main():
    folds = []
    for index in range(5):
        data, _, fold, split = inputs(index)
        path = archive_path("bundled", index)
        reference = read_json(path.with_suffix(".json"))
        assert digest(path) == reference["scores_sha256"] and split["scores_sha256"] == reference["split_sha256"]
        with np.load(path) as archive:
            heads = archive["selected"]
            lookup = np.full(data["Y"].shape[:2], -1)
            lookup[tuple(archive["pairs"].T)] = np.arange(len(heads))
        val = np.vstack((fold["val"], fold["val_neg"]))
        truth = np.arange(len(val)) < len(fold["val"])
        values = components(heads, lookup, val)[2]
        thresholds = []
        for code in range(4):
            mask = val[:, 2] == code
            thresholds.append(binary(truth[mask], values[mask], drop_intermediate=False)["threshold"])
        thresholds = np.array(thresholds)
        masks = [val[:, 2] == code for code in range(4)]
        tp, called, chosen = pooled_oracle([cut_counts(truth[m], values[m]) for m in masks], truth.sum())
        pooled_thresholds = np.array([np.r_[np.inf, np.unique(values[m])[::-1]][i]
                                      for m, i in zip(masks, chosen)])
        assert counts(truth, values >= pooled_thresholds[val[:, 2]]) == 2 * tp / (truth.sum() + called)
        shared = binary(truth, values, drop_intermediate=False)["threshold"]
        selected = reference["metrics"]["selected"]
        assert shared == selected["validation"]["threshold"]
        pos = fold["test"]
        pos_scores = components(heads, lookup, pos)[2]
        pools = {}
        for pool, draws in (("r4_draws", fold["test_negs"]),
                            ("native_draws", native_draws(index, pos, data["Y"].shape))):
            rows = []
            assert draws.shape == (10, *pos.shape)
            for neg in draws:
                y = np.repeat([True, False], len(pos))
                scores = np.r_[pos_scores, components(heads, lookup, neg)[2]]
                rows.append(score_draw(y, scores, np.r_[pos[:, 2], neg[:, 2]], thresholds, pooled_thresholds, shared))
            avg = mean([r["metrics"] for r in rows])
            np.testing.assert_allclose([avg["pooled_auc"], avg["pooled_aupr"], avg["pooled_shared_validation"]],
                                       [selected[pool][k] for k in ("auc", "aupr", "f1_validation")],
                                       atol=1e-12, rtol=0)
            pools[pool] = dict(mean=avg, draws=rows)
        folds.append(dict(fold=index, epoch=reference["selected_epoch"], scores_sha256=digest(path),
                          split_sha256=split["scores_sha256"], validation_thresholds=thresholds.tolist(),
                          pooled_validation_thresholds=[float(t) if np.isfinite(t) else None for t in pooled_thresholds],
                          shared_validation_threshold=shared, pools=pools))
    pools = {}
    for pool in folds[0]["pools"]:
        results = [f["pools"][pool] for f in folds]
        avg = mean([r["mean"] for r in results])
        for metric in ("pooled_four_oracle", "macro_f1_oracle"):
            avg[metric + "_best_draw_per_fold"] = float(np.mean([
                max(draw["metrics"][metric] for draw in r["draws"]) for r in results
            ]))
        pools[pool] = avg
    best_of_twenty = {metric: float(np.mean([
        max(draw["metrics"][metric] for pool in f["pools"].values() for draw in pool["draws"])
        for f in folds
    ])) for metric in ("pooled_four_oracle", "macro_f1_oracle")}
    write_json(CV / "type-threshold-bounds.json",
               dict(folds=folds, mean=pools, best_of_twenty_per_fold=best_of_twenty))


if __name__ == "__main__":
    main()
