"""Decompose threshold crossings for tissue calls on previously unrecorded pairs."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import SCALAR_FULL_COUNTS
from check_v32_native_triplet import OUT, inputs, prep
from research_score import digest, mean, read_json, write_json
from summarize_v32_native_triplet import POOLS


TISSUE = prep.SOURCE_TYPES.index("tissue")
CHANNEL = 1 + prep.RELEASE_TYPES.index("tissue")


def comparison_masks(left, right):
    shape = (len(left), len(right))
    return dict(all=np.ones(shape, dtype=bool), same_disease=left[:, None, 1] == right[:, 1],
                same_mirna=left[:, None, 0] == right[:, 0])


def average_within_anchor(values, mask):
    # Give each eligible anchor equal weight, then each of its comparators equal weight.
    counts = mask.sum(axis=1)
    keep = counts > 0
    assert keep.any()
    return float(np.mean(np.sum(values * mask, axis=1)[keep] / counts[keep]))


def crossings(fp, tn, left, right, threshold):
    assert np.all(left[:, 0] * left[:, 1] >= threshold)
    assert np.all(right[:, 0] * right[:, 1] < threshold)
    e = left[:, None, 0] * right[:, 1] >= threshold
    t = right[:, 0] * left[:, None, 1] >= threshold
    patterns = dict(only_existence=e & ~t, only_type=t & ~e, either=e & t, both_needed=~e & ~t)
    output = {}
    for group, mask in comparison_masks(fp, tn).items():
        data = {k: average_within_anchor(v, mask) for k, v in patterns.items()}
        np.testing.assert_allclose(sum(data.values()), 1, atol=1e-12, rtol=0)
        output[group] = dict(**data, anchor_coverage=float(mask.any(1).mean()), comparisons=int(mask.sum()))
    return output


def ranks(pos, neg, left, right):
    scores = dict(existence=(left[:, 0], right[:, 0]), tissue=(left[:, 1], right[:, 1]),
                  joint=(left.prod(1), right.prod(1)))
    output = {}
    for group, mask in comparison_masks(pos, neg).items():
        data = {}
        for head, (p, n) in scores.items():
            credit = (p[:, None] > n) + 0.5 * (p[:, None] == n)
            data[head] = average_within_anchor(credit, mask)
            if group == "all":
                y = np.arange(len(p) + len(n)) < len(p)
                np.testing.assert_allclose(data[head], roc_auc_score(y, np.r_[p, n]), atol=1e-12, rtol=0)
        output[group] = dict(**data, anchor_coverage=float(mask.any(1).mean()), comparisons=int(mask.sum()))
    return output


def summarize_rows(rows):
    return {section: {group: mean([r[section][group] for r in rows]) for group in rows[0][section]}
            for section in rows[0]}


def validation_budget(heads, threshold):
    joint = heads.prod(1)
    calls = joint >= threshold
    budget = int(calls.sum())
    assert 0 < budget < len(heads)
    thresholds = {}
    for idx, name in enumerate(("existence", "tissue")):
        values = heads[:, idx]
        cutoff = float(np.sort(values)[-budget])
        assert int((values >= cutoff).sum()) == budget
        thresholds[name] = cutoff
    return dict(queries=len(heads), calls=budget, thresholds=thresholds)


def budget_calls(p, n, tp, fp, thresholds):
    result = dict(joint=dict(recall=float(tp.mean()), unrecorded_call_rate=float(fp.mean())))
    for idx, name in enumerate(("existence", "tissue")):
        pos = p[:, idx] >= thresholds[name]
        neg = n[:, idx] >= thresholds[name]
        result[name] = dict(recall=float(pos.mean()), unrecorded_call_rate=float(neg.mean()),
                            fp_kept=int((fp & neg).sum()), fp_removed=int((fp & ~neg).sum()),
                            fp_added=int((~fp & neg).sum()), tp_removed=int((tp & ~pos).sum()),
                            tp_added=int((~tp & pos).sum()))
    return result


def fold_result(index, seed, suffix, reference, alternate_budget=None):
    _, labels, fold, _, target, native, pairs, lookup, contract = inputs(index, seed)
    stem = f"{SCALAR_FULL_COUNTS}-fold{index}{suffix}"
    meta, archive = load_run(stem)
    assert meta["scores_sha256"] == reference["scores_sha256"]
    assert meta["split_sha256"] == contract["split_sha256"] == reference["split_sha256"]
    assert meta["release_channels"] == list(prep.RELEASE_TYPES) and meta["source_channels"] == list(prep.SOURCE_TYPES)
    np.testing.assert_array_equal(archive["pairs"], pairs)
    heads = archive["selected"][:, [0, CHANNEL]]
    assert np.all(np.isfinite(heads) & (heads > 0) & (heads <= 1))
    threshold = reference["pooled_thresholds"][TISSUE]

    def gather(ids):
        rows = lookup[tuple(ids[:, :2].T)]
        assert np.all(rows >= 0)
        return heads[rows]

    val = np.vstack((fold["val"], fold["val_neg"]))
    val_heads = gather(val[val[:, 2] == TISSUE])
    budget = validation_budget(val_heads, threshold)
    cross_threshold = None
    if alternate_budget is not None:
        val_scores = val_heads.prod(1)
        ordered = np.sort(val_scores)
        assert ordered[-budget["calls"]] == threshold
        cross_threshold = float(ordered[-alternate_budget])
        assert int((val_scores >= cross_threshold).sum()) == alternate_budget
    test = fold["test"]
    pos = test[(test[:, 2] == TISSUE) & (target.numpy()[tuple(test[:, :2].T)] == 0)]
    assert labels[tuple(pos.T)].all()
    p = gather(pos)
    tp = p.prod(1) >= threshold
    observed = labels.any(2)
    pools = {}
    for pool, draws in (("native_draws", native), ("r4_draws", fold["test_negs"])):
        rows = []
        for ids in draws:
            neg = ids[(ids[:, 2] == TISSUE) & ~observed[tuple(ids[:, :2].T)]]
            n = gather(neg)
            fp = n.prod(1) >= threshold
            groups = {}
            for name, arr in (("fp", n[fp]), ("tn", n[~fp]), ("tp", p[tp]), ("fn", p[~tp])):
                assert len(arr) > 0
                groups[name] = dict(count=len(arr), existence=float(arr[:, 0].mean(dtype=float)),
                                    tissue=float(arr[:, 1].mean(dtype=float)), joint=float(arr.prod(1).mean(dtype=float)))
            calls = budget_calls(p, n, tp, fp, budget["thresholds"])
            if cross_threshold is not None:
                calls["joint_other_budget"] = dict(recall=float((p.prod(1) >= cross_threshold).mean()),
                                                   unrecorded_call_rate=float((n.prod(1) >= cross_threshold).mean()))
            rows.append(dict(groups=groups, swaps=crossings(neg[fp], neg[~fp], n[fp], n[~fp], threshold),
                             ranked=ranks(pos, neg, p, n), called_ranks=ranks(pos[tp], neg[fp], p[tp], n[fp]),
                             budget_calls=calls))
        avg = summarize_rows(rows)
        ref = reference["pools"][pool]["types"]["tissue"]
        assert avg["groups"]["fp"]["count"] == ref["unrecorded_pair_fp"]
        np.testing.assert_allclose(avg["groups"]["fp"]["count"] + avg["groups"]["tn"]["count"],
                                   ref["unrecorded_pair_negative_queries"], atol=1e-12, rtol=0)
        pools[pool] = dict(mean=avg, draws=rows)
    return dict(fold=index, epoch=reference["epoch"], threshold=threshold, validation_budget=budget,
                alternate_budget=alternate_budget, alternate_threshold=cross_threshold, scores_sha256=meta["scores_sha256"],
                split_sha256=meta["split_sha256"], pools=pools)


def main():
    path = OUT / "native-type-threshold-bounds.json"
    ref = read_json(path)
    assert ref["types"] == list(prep.SOURCE_TYPES)
    runs = {}
    for name, seed, suffix in (("fit_only_42", 42, "-split42-selected-fit-only-negatives"),
                               ("masked_42", 42, "-split42-selected"), ("masked_1234", None, "-selected")):
        # Transfer the primary arm's validation call count to the masked arm on identical IDs.
        folds = []
        for i, f in enumerate(ref["runs"][name]["folds"]):
            primary = runs["fit_only_42"]["folds"][i] if name == "masked_42" else None
            if primary:
                assert f["split_sha256"] == primary["split_sha256"]
            other = primary["validation_budget"]["calls"] if primary else None
            folds.append(fold_result(i, seed, suffix, f, other))
        assert len(folds) == 5
        runs[name] = dict(folds=folds, summary={pool: summarize_rows([f["pools"][pool]["mean"] for f in folds])
                                                for pool in POOLS})
    write_json(OUT / "native-tissue-call-components.json", dict(reference_sha256=digest(path), runs=runs))


if __name__ == "__main__":
    main()
