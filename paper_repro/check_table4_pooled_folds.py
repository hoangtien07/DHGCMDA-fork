"""Compare averaging fold metrics with scoring the concatenated held-out predictions."""
import numpy as np

import check_v20_release_triplet as v20
import check_v32_native_triplet as v32
from check_r4_score_heads import max_test_f1
from check_v20_triplet_type_thresholds import cut_counts
from check_v32_negative_population import paths
from research_score import HERE, binary, digest, mean, read_json, write_json
from summarize_v32_native_triplet import POOLS, rank_metrics


def load_fold(version, i, include_heads=False, include_type_ranks=False, include_channels=False, include_validation=False):
    if version == "v20":
        data, _, fold, source = v20.inputs(i)
        labels = data["Y"].astype(bool)
        native = v20.native_draws(i, fold["test"], labels.shape)
        pairs = v20.evaluation_pairs(i, fold, labels.shape)
        path = v20.archive_path("bundled", i)
        split_hash = source["scores_sha256"]
        channels = np.arange(labels.shape[2]) + 1
    else:
        _, labels, fold, _, _, native, pairs, _, source = v32.inputs(i, 42)
        path, _ = paths(i)
        split_hash = source["split_sha256"]
        channels = 1 + np.array([v32.prep.RELEASE_TYPES.index(k) for k in v32.prep.SOURCE_TYPES])
    meta = read_json(path.with_suffix(".json"))
    assert meta["split_sha256"] == split_hash and meta["scores_sha256"] == digest(path)
    with np.load(path) as z:
        np.testing.assert_array_equal(z["pairs"], pairs)
        heads = z["selected"]
    lookup = np.full(labels.shape[:2], -1)
    lookup[tuple(pairs.T)] = np.arange(len(pairs))

    def components(ids):
        m, d, k = np.moveaxis(ids, -1, 0)
        rows = lookup[m, d]
        assert np.all(rows >= 0)
        return heads[rows, 0], heads[rows, channels[k]]

    def points(ids):
        e, t = components(ids)
        return e * t

    ref = meta["metrics"]["selected"]
    val = np.vstack([fold["val"], fold["val_neg"]])
    assert binary(np.arange(len(val)) < len(fold["val"]), points(val), drop_intermediate=False) == ref["validation"]
    pos = fold["test"]
    pos_ids = np.ravel_multi_index(pos.T, labels.shape)
    assert labels[tuple(pos.T)].all()
    draws = {}
    for pool, neg in zip(POOLS, (native, fold["test_negs"]), strict=True):
        ids = np.ravel_multi_index(np.moveaxis(neg, -1, 0), labels.shape)
        assert ids.shape == (10, len(pos)) and not labels.ravel()[ids].any()
        draws[pool] = dict(scores=points(neg), types=neg[:, :, 2], ids=ids)
        if include_heads:
            draws[pool]["heads"] = np.stack(components(neg), axis=-1)
    row = dict(ids=pos_ids, pos=points(pos), types=pos[:, 2], draws=draws, reference=ref,
               threshold=ref["validation"]["threshold"], source=meta["scores_sha256"], split=split_hash)
    if include_validation:
        row["validation_scores"] = points(val)
    if include_heads:
        row["heads"] = np.stack(components(pos), axis=-1)
    if include_channels:
        ordered = heads[:, np.r_[0, channels]]
        row["channels"] = ordered[lookup[tuple(pos[:, :2].T)]]
        for pool, neg in zip(POOLS, (native, fold["test_negs"]), strict=True):
            draws[pool]["channels"] = ordered[lookup[neg[..., 0], neg[..., 1]]]
    if include_type_ranks:
        # Work in the dataset's type order, including v3.2's channel permutation.
        probs = heads[:, channels]
        np.testing.assert_allclose(probs.sum(axis=1), 1, rtol=0, atol=2e-6)

        def ranks(ids):
            m, d, k = np.moveaxis(ids, -1, 0)
            vectors = probs[lookup[m, d]]
            _, selected = components(ids)
            np.testing.assert_array_equal(np.take_along_axis(vectors, k[..., None], axis=-1)[..., 0], selected)
            # Include every query tied at the cutoff, giving the most permissive gate.
            return 1 + (vectors > selected[..., None]).sum(axis=-1), (vectors == selected[..., None]).sum(axis=-1)

        row["type_count"] = len(channels)
        row["ranks"], row["ties"] = ranks(pos)
        positive_vectors = probs[lookup[tuple(pos[:, :2].T)]]
        row["positive_channel_ranks"] = 1 + (positive_vectors[:, :, None] > positive_vectors[:, None, :]).sum(axis=1)
        np.testing.assert_array_equal(row["positive_channel_ranks"][np.arange(len(pos)), pos[:, 2]], row["ranks"])
        for pool, neg in zip(POOLS, (native, fold["test_negs"]), strict=True):
            draws[pool]["ranks"], _ = ranks(neg)
    return row, np.flatnonzero(labels)


def best_choices(options, positives, numerator, denominator):
    # Each fold may select one draw; every type in that fold must use that same draw.
    choices = []
    for fold in options:
        best = None
        for name, groups in fold.items():
            hits = calls = 0
            for tp, called in groups:
                j = np.argmax(2 * denominator * tp - numerator * called)
                hits += int(tp[j])
                calls += int(called[j])
            surplus = 2 * denominator * hits - numerator * calls
            if best is None or surplus > best[0]:
                best = (surplus, dict(draw=name, tp=hits, calls=calls))
        choices.append(best[1])
    hits = sum(c["tp"] for c in choices)
    denom = positives + sum(c["calls"] for c in choices)
    return 2 * hits, denom, choices


def exact_bound(options, positives, paper_f1):
    num, den = 0, 1
    while True:
        new_num, new_den, choices = best_choices(options, positives, num, den)
        gap = new_num * den - num * new_den
        assert gap >= 0
        if gap == 0:
            break
        num, den = new_num, new_den
    # Check the paper's lower rounding edge separately with integer arithmetic.
    lower = round(10000 * paper_f1) * 2 - 1
    lhs, rhs, _ = best_choices(options, positives, lower, 20000)
    margin = 20000 * lhs - lower * rhs
    assert (margin >= 0) == (20000 * new_num >= lower * new_den)
    return dict(f1=new_num / new_den, numerator=new_num, denominator=new_den, folds=choices,
                paper_f1=paper_f1, rounding_edge_surplus=margin, reaches_rounding_edge=margin >= 0)


def audit(version, paper_f1):
    folds = []
    for i in range(5):
        fold, expected = load_fold(version, i)
        folds.append(fold)
    ids = np.concatenate([f["ids"] for f in folds])
    np.testing.assert_array_equal(np.sort(ids), expected)
    n = len(ids)
    results = {}
    choices = {mode: [{} for _ in folds] for mode in ("fold", "fold_and_type")}
    for pool in POOLS:
        per_fold = [[] for _ in folds]
        pooled_rows = []
        for draw in range(10):
            pos, neg, neg_ids = [], [], []
            tp = calls = 0
            for i, f in enumerate(folds):
                negatives = f["draws"][pool]
                p, q, t = f["pos"], negatives["scores"][draw], f["threshold"]
                pos.append(p)
                neg.append(q)
                neg_ids.append(negatives["ids"][draw])
                tp += int((p >= t).sum())
                calls += int((p >= t).sum() + (q >= t).sum())
                per_fold[i].append(rank_metrics(p, q, t))
                y = np.arange(len(p) + len(q)) < len(p)
                s, k = np.r_[p, q], np.r_[f["types"], negatives["types"][draw]]
                key = f"{pool}/{draw}"
                choices["fold"][i][key] = [cut_counts(y, s)]
                choices["fold_and_type"][i][key] = [cut_counts(y[k == j], s[k == j]) for j in np.unique(k)]
            p, q = np.concatenate(pos), np.concatenate(neg)
            # Calls have already been made at each fold's own validation cutoff.
            raw = binary(np.arange(n + len(q)) < n, np.r_[p, q])
            pooled_rows.append(dict(auc=raw["auc"], aupr=raw["aupr"], f1_validation=2 * tp / (n + calls),
                                    f1_test_ceiling=max_test_f1(p, q),
                                    distinct_negative_ids=len(np.unique(np.concatenate(neg_ids)))))
        folded = [mean(rows) for rows in per_fold]
        for f, stats in zip(folds, folded, strict=True):
            for k, v in f["reference"][pool].items():
                np.testing.assert_allclose(stats[k], v, atol=1e-12, rtol=0)
        results[pool] = dict(fold_mean=mean(folded), pooled_mean=mean(pooled_rows), pooled_draws=pooled_rows)
    bounds = {k: exact_bound(options, n, paper_f1) for k, options in choices.items()}
    assert max(r["f1_test_ceiling"] for pool in results.values() for r in pool["pooled_draws"]) <= bounds["fold"]["f1"] + 1e-12
    assert bounds["fold"]["f1"] <= bounds["fold_and_type"]["f1"] + 1e-12
    return dict(test_positives=n, sources=[dict(scores=f["source"], split=f["split"], threshold=f["threshold"]) for f in folds],
                pools=results, pooled_f1_ceiling=bounds)


if __name__ == "__main__":
    write_json(HERE / "evidence/table4-pooled-folds.json", {v: audit(v, f1) for v, f1 in (("v20", .9278), ("v32", .8674))})
