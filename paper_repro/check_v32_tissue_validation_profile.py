"""Profile pooled validation F1 at every feasible tissue call count on split 42."""

import numpy as np
from scipy.stats import kendalltau, spearmanr

from check_v20_triplet_type_thresholds import cut_counts, pooled_oracle
from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import SCALAR_FULL_COUNTS, checked_selection
from check_v32_native_triplet import OUT, array_hash, inputs, prep
from research_score import digest, read_json, write_json


ARMS = ("masked", "fit_only")
TISSUE = prep.SOURCE_TYPES.index("tissue")


def profile(groups, positives):
    # At any given number of true positives in the four other types, only the
    # smallest attainable number of calls can maximize pooled F1.
    other = [g for k, g in enumerate(groups) if k != TISSUE]
    fewest = np.array([0])
    impossible = sum(int(c[-1]) for _, c in groups) + 1
    for hits, calls in other:
        next_row = np.full(len(fewest) + hits[-1], impossible)
        for h, c in zip(hits, calls, strict=True):
            dest = next_row[h:h + len(fewest)]
            np.minimum(dest, fewest + c, out=dest)
        fewest = next_row
    reachable = np.flatnonzero(fewest < impossible)
    tissue_hits, tissue_calls = groups[TISSUE]
    numer, denom = [], []
    for hits, calls in zip(tissue_hits, tissue_calls, strict=True):
        n = 2 * (reachable + hits)
        d = positives + fewest[reachable] + calls
        best = np.argmax(n / d)
        a, b = int(n[best]), int(d[best])
        # No combination of other cutoffs gives a positive gain over a/b.
        gain = sum(int(np.max(2 * b * tp - a * c)) for tp, c in other)
        assert gain + 2 * b * hits - a * (positives + calls) == 0
        numer.append(a)
        denom.append(b)
    return np.array(numer), np.array(denom)


def optimal(groups, positives):
    hits, calls, cuts = pooled_oracle(groups, positives)
    return dict(f1=2 * hits / (positives + calls),
                calls_by_type=[int(g[1][i]) for g, i in zip(groups, cuts, strict=True)])


def compare(truth, codes, scores):
    groups = {a: [cut_counts(truth[codes == k], s[codes == k]) for k in range(len(prep.SOURCE_TYPES))]
              for a, s in scores.items()}
    positives = int(truth.sum())
    opt = {a: optimal(groups[a], positives) for a in ARMS}
    budgets = {a: opt[a]["calls_by_type"][TISSUE] for a in ARMS}
    low, high = sorted(budgets.values())
    keep = codes == TISSUE
    tissue_truth = truth[keep]
    s0, s1 = (scores[a][keep] for a in ARMS)
    overlap = {}
    for budget in (low, high):
        called = [s >= np.sort(s)[-budget] for s in (s0, s1)]
        assert budget and all(c.sum() == budget for c in called)
        shared = int((called[0] & called[1]).sum())
        overlap[str(budget)] = dict(shared=shared, exchanged_per_arm=budget - shared,
                                    masked_tp=int(tissue_truth[called[0]].sum()), fit_only_tp=int(tissue_truth[called[1]].sum()))
    ranks = dict(spearman=float(spearmanr(s0, s1).statistic), kendall_tau_b=float(kendalltau(s0, s1).statistic),
                 same_budget=overlap)
    curves = {}
    for a, other_arm in (("masked", "fit_only"), ("fit_only", "masked")):
        hits, calls = groups[a][TISSUE]
        n, d = profile(groups[a], positives)
        best = np.flatnonzero(calls == budgets[a]).item()
        transferred = np.flatnonzero(calls == budgets[other_arm]).item()
        f1 = n / d
        exact = n * d[best] == n[best] * d
        assert f1.max() == opt[a]["f1"] == f1[best]
        band = (calls >= low) & (calls <= high)
        cross_groups = [groups[a][k] if k == TISSUE else groups[other_arm][k] for k in range(len(groups[a]))]
        curves[a] = dict(**opt[a], exact_best_calls=calls[exact].tolist(), calls_within_0_001=calls[f1[best] - f1 <= .001].tolist(),
                         transferred_calls=int(calls[transferred]), transferred_f1=float(f1[transferred]),
                         transfer_loss=float(f1[best] - f1[transferred]), max_loss_between=float(f1[best] - f1[band].min()),
                         extra_tp_in_band=int(hits[band][-1] - hits[band][0]), tissue_with_other_types=optimal(cross_groups, positives),
                         curve=dict(tissue_calls=calls.tolist(), tissue_tp=hits.tolist(), f1_numerator=n.tolist(), f1_denominator=d.tolist()))
    return dict(tissue_queries=len(tissue_truth), tissue_positives=int(tissue_truth.sum()), arms=curves, rank_agreement=ranks)


def main():
    ref_path = OUT / "native-tissue-call-components.json"
    previous = read_json(ref_path)["runs"]
    folds = []
    for i in range(5):
        _, labels, fold, _, _, _, pairs, lookup, contract = inputs(i, 42)
        ids = np.vstack((fold["val"], fold["val_neg"]))
        rows = lookup[tuple(ids[:, :2].T)]
        codes = ids[:, 2]
        truth = np.arange(len(ids)) < len(fold["val"])
        assert np.all(rows >= 0) and np.array_equal(labels[tuple(ids.T)], truth)
        assert len(np.unique(ids, axis=0)) == len(ids)
        channels = np.array([1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES])
        scores = {s: {} for s in ("selected", "epoch30")}
        epochs, hashes = {}, {}
        for a, suffix in zip(ARMS, ("", "-fit-only-negatives"), strict=True):
            meta, archive = load_run(f"{SCALAR_FULL_COUNTS}-fold{i}-split42-selected{suffix}")
            ref = previous[a + "_42"]["folds"][i]
            assert meta["split_sha256"] == contract["split_sha256"] == ref["split_sha256"]
            assert meta["scores_sha256"] == ref["scores_sha256"]
            assert meta["release_channels"] == list(prep.RELEASE_TYPES) and meta["source_channels"] == list(prep.SOURCE_TYPES)
            np.testing.assert_array_equal(archive["pairs"], pairs)
            epochs[a] = checked_selection(meta)[0]
            assert epochs[a] == ref["epoch"]
            hashes[a] = meta["scores_sha256"]
            for s, by_arm in scores.items():
                heads = archive[s]
                by_arm[a] = heads[rows, 0] * heads[rows, channels[codes]]
        result = {s: compare(truth, codes, by_arm) for s, by_arm in scores.items()}
        for a in ARMS:
            assert result["selected"]["arms"][a]["calls_by_type"][TISSUE] == previous[a + "_42"]["folds"][i]["validation_budget"]["calls"]
        folds.append(dict(fold=i, validation_ids_sha256=array_hash(ids), scores_sha256=hashes, selected_epochs=epochs, **result))
    write_json(OUT / "native-tissue-validation-profile.json", dict(split_seed=42, types=prep.SOURCE_TYPES,
               reference_sha256=digest(ref_path), profile_tolerance=.001, folds=folds))


if __name__ == "__main__":
    main()
