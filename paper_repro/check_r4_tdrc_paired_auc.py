"""Compare frozen R4 and TDRC ranks within intersections of their held-out triplet folds."""
from types import SimpleNamespace

import numpy as np
from sklearn.metrics import roc_auc_score

from check_r4_negative_population import auc_credit, check_scores
from check_r4_tdrc_candidate_axes import load_tdrc_axes
from check_table4_test_draw_mask import sample_pairs
from figure4b_v20_population import DATA, HISTORY, OUT
from research_score import digest, read_json, write_json


def auc(pos, neg):
    concordance = auc_credit(pos, neg).mean()
    truth = np.repeat([1, 0], [len(pos), len(neg)])
    np.testing.assert_allclose(concordance, roc_auc_score(truth, np.r_[pos, neg]), atol=1e-14, rtol=0)
    return float(concordance)


def summary(rows):
    # Each positive has the same weight, with equal weight for each of its ten negative draws.
    weights = [r["positives"] for r in rows]
    result = {}
    for policy in ("all", "exclude_r4_fit_neg"):
        values = {model: float(np.average([r[policy][model] for r in rows], weights=weights))
                  for model in ("r4", "tdrc")}
        result[policy] = dict(**values, r4_minus_tdrc=values["r4"] - values["tdrc"])
    return result


def run():
    previous = read_json(OUT / "r4-tdrc-candidate-axes.json")
    tdrc_meta = read_json(OUT / "tdrc-datav2-zero.json")
    tdrc_scores = OUT / "tdrc-datav2-zero-scores.npz"
    assert digest(DATA) == previous["dataset_sha256"] and digest(tdrc_scores) == tdrc_meta["scores_sha256"]
    with np.load(DATA) as z:
        labels = z["Y"].astype(bool)
    archive, (m, tm), (d, td), types, native, _, _ = load_tdrc_axes()
    assert digest(archive) == tdrc_meta["archive_sha256"]
    # Both lookup arrays use flattened C-order triplets, in their own native channel order.
    crosswalk = np.full(native.shape, -1)
    release_ids = np.arange(labels.size).reshape(labels.shape)
    crosswalk[np.ix_(tm, td)] = release_ids[np.ix_(m, d, np.array(types)-1)]
    crosswalk = crosswalk.ravel()
    mapped = crosswalk >= 0
    assert np.unique(crosswalk[mapped]).size == mapped.sum()
    native = native.ravel().astype(bool)
    shared = np.flatnonzero(native & mapped)
    shared = shared[labels.ravel()[crosswalk[shared]]]
    assert len(shared) == previous["mapping"]["shared_positives"]

    args = SimpleNamespace(**read_json(HISTORY)["args"])
    r4_fold = np.full(labels.size, -1)
    blocks = []
    for r, meta in enumerate(previous["folds"]):
        tensor = OUT / f"r4-fold{r}-population.npy"
        splits = OUT / f"r4-fold{r}-seed1234.npz"
        assert digest(tensor) == meta["tensor_sha256"] and digest(splits) == meta["archive_sha256"]
        scores = np.load(tensor)
        with np.load(splits) as z:
            check_scores(scores, z)
            train, val, test = (release_ids[tuple(z[k].T)] for k in ("train", "val", "test"))
            np.testing.assert_array_equal(np.sort(np.r_[train, val, test]), np.flatnonzero(labels))
            assert (r4_fold[test] == -1).all()
            r4_fold[test] = r
            _, fit_neg = sample_pairs(z, labels.shape[:2], args)
        mask = np.zeros(labels.shape[:2], dtype=bool)
        mask[tuple(fit_neg.T)] = True
        blocks.append((scores.ravel(), mask.ravel()))
    assert np.array_equal(r4_fold >= 0, labels.ravel())
    cells, positive_ids, negative_draws = [], [], []
    with np.load(tdrc_scores) as saved:
        for t in range(1, 6):
            heldout = saved[f"fold{t}_pos"]
            positive_ids.extend(heldout)
            for draw in range(10):
                stem = f"fold{t}_draw{draw}"
                ids, scores = saved[stem+"_ids"], saved[stem+"_scores"]
                assert np.isfinite(scores).all() and np.unique(ids).size == len(ids) == 2*len(heldout)
                pos, neg = ids[native[ids]], ids[~native[ids]]
                np.testing.assert_array_equal(np.sort(pos), heldout)
                use_pos = np.isin(pos, shared)
                use_neg = mapped[neg].copy()
                use_neg[use_neg] &= ~labels.ravel()[crosswalk[neg[use_neg]]]
                neg = neg[use_neg]
                if t == 1:
                    negative_draws.append(neg)
                else:
                    np.testing.assert_array_equal(neg, negative_draws[draw])
                pos_release, neg_release = crosswalk[pos[use_pos]], crosswalk[neg]
                tp, tn = scores[native[ids]][use_pos], scores[~native[ids]][use_neg]
                for r, (pred, fit_mask) in enumerate(blocks):
                    pick = r4_fold[pos_release] == r
                    assert pick.any()
                    rp, rn = pred[pos_release[pick]], pred[neg_release]
                    protected = ~fit_mask[neg_release // labels.shape[2]]
                    assert protected.any()
                    row = dict(r4_fold=r, tdrc_fold=t, draw=draw, positives=int(pick.sum()), negatives=len(neg),
                               negatives_used_in_r4_fit=int((~protected).sum()))
                    for name, subset in (("all", slice(None)), ("exclude_r4_fit_neg", protected)):
                        row[name] = dict(r4=auc(rp, rn[subset]), tdrc=auc(tp[pick], tn[subset]))
                    cells.append(row)
    np.testing.assert_array_equal(np.sort(positive_ids), np.flatnonzero(native))
    assert len(cells) == 250 and sum(r["positives"] for r in cells) == 10*len(shared)
    by_fold = {key: [summary([r for r in cells if r[key] == i]) for i in sorted({r[key] for r in cells})]
               for key in ("tdrc_fold", "r4_fold")}
    return dict(shared_positives=len(shared), negatives_per_draw=list(map(len, negative_draws)),
                distinct_negatives=len(np.unique(np.concatenate(negative_draws))), training="different original splits",
                score_sources=dict(tdrc_sha256=tdrc_meta["scores_sha256"], r4_axes_sha256=digest(OUT / "r4-tdrc-candidate-axes.json")),
                mean=summary(cells), by_fold=by_fold, cells=cells)


if __name__ == "__main__":
    write_json(OUT / "r4-tdrc-paired-auc.json", run())
