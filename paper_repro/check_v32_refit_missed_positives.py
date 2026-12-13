"""Trace positives missed by both locked refits and certify F1 limits on the saved scores."""
from fractions import Fraction

import numpy as np

import check_v32_native_triplet as port
from check_table4_monotone_heads import ceiling, verify_ratio
from check_v32_outer_refit_matched_negatives import stem
from research_score import digest, read_json, write_json
from summarize_v32_native_triplet import POOLS


def threshold_cost(pos, neg, missed, locked):
    # The largest cutoff recovering at least half is the cheapest in added FPs.
    # Keep the whole tie block at the cutoff. Use integer comparisons for F1.
    ordered = np.sort(pos[missed])[::-1]
    half_cut = ordered[(len(ordered) - 1) // 2]
    tp0, fp0 = int((pos >= locked).sum()), int((neg >= locked).sum())
    cuts = np.unique(np.r_[pos[pos <= locked], locked])
    tp = len(pos) - np.searchsorted(np.sort(pos), cuts)
    fp = len(neg) - np.searchsorted(np.sort(neg), cuts)
    ok = tp * (len(pos) + tp0 + fp0) >= tp0 * (len(pos) + tp + fp)
    first = np.flatnonzero(ok)[0]
    half_tp, half_fp = int((pos >= half_cut).sum()), int((neg >= half_cut).sum())
    return dict(recovered_at_preserved_f1=int((ordered >= cuts[first]).sum()),
                recovered_at_half=int((ordered >= half_cut).sum()), extra_fp_at_half=half_fp - fp0,
                f1_at_half=2 * half_tp / (len(pos) + half_tp + half_fp))


def check_ties():
    pos = np.array([.1, .2, .2, .3, .4, .5, .8])
    neg = np.array([.1, .2, .2, .25, .3, .5, .6])
    missed = np.array([True, True, True, True, False, False, False])
    locked = .5
    rows = []
    for cut in np.unique(np.r_[pos, neg, locked]):
        if cut <= locked:
            tp, fp = int((pos >= cut).sum()), int((neg >= cut).sum())
            rows.append((int((pos[missed] >= cut).sum()), fp, Fraction(2 * tp, len(pos) + tp + fp)))
    _, base_fp, base_f1 = rows[-1]
    half = [r for r in reversed(rows) if 2 * r[0] >= missed.sum()]
    res = threshold_cost(pos, neg, missed, locked)
    assert res["recovered_at_preserved_f1"] == max(r[0] for r in rows if r[2] >= base_f1)
    assert res["recovered_at_half"] == half[0][0] and res["extra_fp_at_half"] == min(r[1] for r in half) - base_fp
    assert res["f1_at_half"] == float(half[0][2])


def evaluate():
    previous = read_json(port.OUT / "split42-refit-decision-transitions.json")
    channels = 1 + np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])
    rows, ids = [], []
    for i, ref in enumerate(previous["folds"]):
        _, labels, split, _, _, native, pairs, lookup, contract = port.inputs(i, 42)
        heads = []
        for arm, sha in zip(("inner", "outer"), ref["scores_sha256"], strict=True):
            path = stem(i, arm).with_suffix(".npz")
            meta = read_json(path.with_suffix(".json"))
            assert digest(path) == sha == meta["scores_sha256"] and meta["split_sha256"] == contract["split_sha256"]
            with np.load(path) as src:
                np.testing.assert_array_equal(src["pairs"], pairs)
                heads.append(src["heads"])

        def scores(triples):
            m, d, k = triples.T
            ix = lookup[m, d]
            assert ix.min() >= 0
            return np.column_stack([h[ix, 0] * h[ix, channels[k]] for h in heads])

        test = split["test"]
        pos = scores(test)
        cut = ref["threshold"]
        missed = (pos < cut).all(1)
        assert missed.sum() == np.array(ref["positive_counts"])[:, 0].sum()
        ids.extend(np.ravel_multi_index(test.T, labels.shape))
        counts = np.bincount(test[:, 2], minlength=len(channels))
        misses = np.bincount(test[missed, 2], minlength=len(channels))
        ix = lookup[tuple(test[missed, :2].T)]
        existence = np.stack([h[ix, 0] for h in heads])
        all_types = np.stack([h[ix, 1:] for h in heads])
        assert np.all((existence >= 0) & (existence <= 1)) and np.all((all_types >= 0) & (all_types <= 1))
        np.testing.assert_allclose(all_types.sum(2), 1., rtol=0, atol=2e-6)
        any_type_passes = (existence * all_types.max(2) >= cut).any(0)
        exists_passes = (existence >= cut).any(0)
        assert not (any_type_passes & ~exists_passes).any()
        attribution = {k: np.bincount(test[missed, 2][mask], minlength=len(channels)).tolist()
                       for k, mask in (("both_existence_below", ~exists_passes),
                                       ("existence_passes_no_joint_channel", exists_passes & ~any_type_passes),
                                       ("other_joint_channel_passes", any_type_passes))}
        np.testing.assert_array_equal(np.sum(list(attribution.values()), axis=0), misses)
        other_passes = (existence[:, :, None] * all_types[:, :, channels - 1] >= cut).any(0)
        m, d, k = test[missed].T
        assert not other_passes[np.arange(len(k)), k].any()
        np.testing.assert_array_equal(other_passes.any(1), any_type_passes)
        known = (other_passes & labels[m, d]).any(1)
        unknown = (other_passes & ~labels[m, d]).any(1)
        other_labels = dict(only_recorded=int((known & ~unknown).sum()),
                            only_unrecorded=int((unknown & ~known).sum()), both=int((known & unknown).sum()))
        assert sum(other_labels.values()) == int(any_type_passes.sum())
        groups = {}
        for pool, draws in zip(POOLS, (native, split["test_negs"]), strict=True):
            results = []
            assert draws.shape == (10, len(test), 3)
            for draw in draws:
                assert not labels[tuple(draw.T)].any()
                neg = scores(draw)
                h = np.vstack((pos, neg))
                y = np.arange(len(h)) < len(pos)
                types = np.r_[test[:, 2], draw[:, 2]]
                ratio = ceiling(h, y, types)
                verify_ratio(h, y, types, ratio)
                results.append(dict(monotone_f1=str(ratio), **{
                    arm: threshold_cost(pos[:, j], neg[:, j], missed, cut)
                    for j, arm in enumerate(("inner", "outer"))}))
            groups[pool] = results
        rows.append(dict(fold=i, threshold=cut, sources=ref["scores_sha256"], support=counts.tolist(),
                         common_misses=misses.tolist(), missed_by_head=attribution, other_labels=other_labels,
                         pools=groups))
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    return dict(types=port.prep.SOURCE_TYPES, folds=rows)


if __name__ == "__main__":
    check_ties()
    result = evaluate()
    summary = {}
    for pool in POOLS:
        folds = [f["pools"][pool] for f in result["folds"]]
        summary[pool] = dict(monotone_f1=float(np.mean([float(Fraction(r["monotone_f1"])) for f in folds for r in f])))
        for arm in ("inner", "outer"):
            # For counts, average the ten draws and sum folds; for F1, average folds.
            summary[pool][arm] = {k: float(np.mean([[r[arm][k] for r in f] for f in folds], axis=1).sum())
                                  for k in folds[0][0][arm] if k != "f1_at_half"}
            summary[pool][arm]["f1_at_half"] = float(np.mean([r[arm]["f1_at_half"] for f in folds for r in f]))
    result["summary"] = summary
    result["support"] = np.sum([f["support"] for f in result["folds"]], axis=0).tolist()
    result["common_misses"] = np.sum([f["common_misses"] for f in result["folds"]], axis=0).tolist()
    result["missed_by_head"] = {k: np.sum([f["missed_by_head"][k] for f in result["folds"]], axis=0).tolist()
                                for k in result["folds"][0]["missed_by_head"]}
    result["other_labels"] = {k: sum(f["other_labels"][k] for f in result["folds"])
                              for k in result["folds"][0]["other_labels"]}
    write_json(port.OUT / "split42-refit-common-misses.json", result)
    print(result["support"], result["common_misses"], result["missed_by_head"], result["other_labels"], summary)
