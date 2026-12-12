"""Attribute the first recall quarter's precision deficit to the sampled negative triplets."""
import csv
from collections import defaultdict

import numpy as np

from check_v32_hgt_cadence import load_run
from check_v32_knn_selection import ARMS, FULL_COUNTS, aupr_quarters
from check_v32_native_triplet import OUT, inputs, prep
from research_score import read_json, write_json


def first_quarter(positive, negative):
    """Return area lost per negative and fractional inclusion per positive at 25% recall."""
    scores = np.r_[positive, negative]
    assert np.isfinite(scores).all()
    # Equal scores enter at the same threshold. Index zero represents an empty list.
    _, inverse, counts = np.unique(-scores, return_inverse=True, return_counts=True)
    blocks = inverse + 1
    n_ranked = np.r_[0, np.cumsum(counts)]
    n_positive = np.bincount(blocks[:len(positive)], minlength=len(n_ranked))
    width = n_positive[1:] / len(positive)
    recall = n_positive.cumsum() / len(positive)
    covered = np.clip(0.25 - recall[:-1], 0, width)
    fraction = np.divide(covered, width, out=np.zeros_like(covered), where=width > 0)

    # Integrate linear interpolation of FP / (TP + FP) over each recall interval.
    # Every included negative supplies 1 / (TP + FP) at the corresponding endpoint.
    right = covered * fraction / 2
    coeff = np.r_[covered - right, 0.] + np.r_[0., right]
    per_endpoint = np.divide(coeff, n_ranked, out=np.zeros_like(coeff), where=n_ranked > 0)
    deficit = np.cumsum(per_endpoint[::-1])[::-1][blocks[len(positive):]]
    inclusion = fraction[inverse[:len(positive)]]
    area = aupr_quarters(positive, negative)[0]
    np.testing.assert_allclose(deficit.sum(), 0.25 - area, rtol=0, atol=1e-12)
    np.testing.assert_allclose(inclusion.sum(), len(positive) * 0.25, rtol=0, atol=1e-10)
    return deficit, inclusion


def by_group(ids, seen, weights):
    group = 2 * ids[:, 2] + seen[ids[:, 0], ids[:, 1]]
    return np.bincount(group, weights=weights, minlength=2 * len(prep.SOURCE_TYPES))


def analyze_fold(index, prior, writer):
    _, labels, fold, _, target, native, pairs, lookup, contract = inputs(index)
    pos = fold["test"]
    seen = target.numpy() > 0
    src = [1 + prep.RELEASE_TYPES.index(t) for t in prep.SOURCE_TYPES]
    heads = []
    for arm, stem in (("scalar", ARMS["direct"]), ("full_counts", FULL_COUNTS)):
        meta, archive = load_run(f"{stem}-fold{index}-selected")
        assert meta["scores_sha256"] == prior[arm]["scores_sha256"] and meta["split_sha256"] == contract["split_sha256"]
        np.testing.assert_array_equal(archive["pairs"], pairs)
        heads.append(archive["selected"])
    # Rows/columns of the 2x2 comparison use scalar or full-label existence/type outputs.
    predictions = [existence[:, [0]] * types[:, src] for existence in heads for types in heads]
    pools = {}
    for pool, draws in (("native_draws", native), ("r4_draws", fold["test_negs"])):
        ledger = defaultdict(lambda: np.zeros(4))
        totals = []
        for neg in draws:
            neg_ids = np.ravel_multi_index(neg.T, labels.shape)
            assert labels[tuple(pos.T)].all() and not labels[tuple(neg.T)].any()
            assert len(neg_ids) == len(np.unique(neg_ids)) == len(pos)
            pos_rows, neg_rows = lookup[tuple(pos[:, :2].T)], lookup[tuple(neg[:, :2].T)]
            assert pos_rows.min() >= 0 and neg_rows.min() >= 0
            (old, old_pos), (type_only, _), (exist_only, _), (new, new_pos) = [
                first_quarter(scores[pos_rows, pos[:, 2]], scores[neg_rows, neg[:, 2]]) for scores in predictions
            ]
            totals.append(dict(negative_candidates=by_group(neg, seen, np.ones(len(neg))),
                               scalar=by_group(neg, seen, old), full_counts=by_group(neg, seen, new),
                               type_first=by_group(neg, seen, type_only - old),
                               type_last=by_group(neg, seen, new - exist_only),
                               existence_first=by_group(neg, seen, exist_only - old),
                               existence_last=by_group(neg, seen, new - type_only),
                               pos_enter=by_group(pos, seen, np.maximum(0, new_pos - old_pos)),
                               pos_exit=by_group(pos, seen, np.maximum(0, old_pos - new_pos)),
                               neg_enter=by_group(neg, seen, ((new > 0) & (old == 0)) * new),
                               neg_exit=by_group(neg, seen, ((old > 0) & (new == 0)) * -old),
                               neg_both=by_group(neg, seen, ((old > 0) & (new > 0)) * (new - old))))
            for j in np.flatnonzero((old > 0) | (new > 0)):
                ledger[neg_ids[j]] += [old[j], new[j], old[j] > 0, new[j] > 0]
        avg = {k: np.mean([row[k] for row in totals], axis=0) for k in totals[0]}
        avg["increase_in_deficit"] = avg["full_counts"] - avg["scalar"]
        for first, last in (("type_first", "existence_last"), ("existence_first", "type_last")):
            np.testing.assert_allclose(avg[first] + avg[last], avg["increase_in_deficit"], atol=1e-12, rtol=0)
        avg["type_component"] = (avg["type_first"] + avg["type_last"]) / 2
        avg["existence_component"] = (avg["existence_first"] + avg["existence_last"]) / 2
        np.testing.assert_allclose(avg["increase_in_deficit"], avg["neg_enter"] + avg["neg_exit"] + avg["neg_both"], atol=1e-12, rtol=0)
        np.testing.assert_allclose(avg["pos_enter"].sum(), avg["pos_exit"].sum(), atol=1e-10, rtol=0)
        for arm in ("scalar", "full_counts"):
            np.testing.assert_allclose(avg[arm].sum(), 0.25 - prior[arm]["aupr_by_recall_quarter"][pool][0], atol=1e-12, rtol=0)
        for flat, (before, after, n_old, n_new) in sorted(ledger.items()):
            m, d, t = np.unravel_index(flat, labels.shape)
            writer.writerow((index, pool, m, d, prep.SOURCE_TYPES[t], int(seen[m, d]), int(n_old), int(n_new),
                             before / len(draws), after / len(draws)))
        pools[pool] = {k: v.tolist() for k, v in avg.items()}
    return pools


if __name__ == "__main__":
    prior = read_json(OUT / "native-fit-weight-recount-selected-cv.json")
    with (OUT / "native-first-quarter-negative-ids.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("fold", "pool", "mirna_index", "disease_index", "type", "pair_seen_in_fit",
                         "scalar_draws_contributing", "full_draws_contributing", "scalar_mean_deficit", "full_mean_deficit"))
        folds = [analyze_fold(i, row, writer) for i, row in enumerate(prior["folds"])]
    means = {pool: {k: np.mean([fold[pool][k] for fold in folds], axis=0).tolist() for k in folds[0][pool]}
             for pool in folds[0]}
    groups = [f"{t}/{state}" for t in prep.SOURCE_TYPES for state in ("unseen", "seen")]
    write_json(OUT / "native-first-quarter-attribution.json", dict(groups=groups, folds=folds, mean=means))
