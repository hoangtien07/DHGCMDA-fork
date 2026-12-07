"""Audit candidate and draw choices on fixed Table 4 triplet predictions."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_table4_pair_visibility import unseen_metrics, wins
from r4_score_audit import verify_replay
from research_score import HERE, digest, mean, read_json, write_json


def checked_auc(pos, neg):
    value = wins(pos, neg) / (len(pos) * len(neg))
    truth = np.repeat([True, False], [len(pos), len(neg)])
    np.testing.assert_allclose(roc_auc_score(truth, np.r_[pos, neg]), value, atol=1e-12, rtol=0)
    return float(value)


def audit(version, dataset):
    data = HERE.parent / "faithful_repro/data" / f"{dataset}.npz"
    input_hash = digest(data)
    with np.load(data) as source:
        labels = source["Y"].astype(bool)
    known_pairs = labels.any(axis=2)
    coverage = np.zeros(labels.shape, dtype=int)
    folds, unrecorded, full = [], [], []
    for fold in range(5):
        bundle = HERE / f"evidence/table4-{version}/r4-fold{fold}-seed1234.npz"
        meta = read_json(bundle.with_suffix(".json"))
        assert input_hash == meta["input_sha256"] and digest(bundle) == meta["scores_sha256"]
        with np.load(bundle) as a:
            reference = verify_replay(fold, a, meta, labels)
            full.append({k: reference[k] for k in ("auc", "aupr", "f1_val_threshold")})
            n = len(a["test"])
            np.add.at(coverage, tuple(a["test"].T), 1)
            scores = a["test_scores"]
            assert scores.shape == (11, 2 * n) and (scores[:, :n] == scores[0, :n]).all()
            pos = scores[0, :n]
            draws = []
            for i, ids in enumerate([a["test_neg"], *a["test_negs"]]):
                neg = scores[i, n:]
                known = known_pairs[tuple(ids[:, :2].T)]
                row = dict(draw=i, n_known_pair=int(known.sum()), auc=checked_auc(pos, neg))
                weighted_auc = 0.
                for name, mask in (("unknown_pair", ~known), ("known_pair", known)):
                    if mask.any():
                        row[name] = checked_auc(pos, neg[mask])
                        weighted_auc += mask.mean() * row[name]
                np.testing.assert_allclose([weighted_auc, row["auc"]], meta["test_draws"][i]["auc"],
                                           atol=1e-12, rtol=0)
                if i:
                    unrecorded.append(unseen_metrics(pos, neg[~known], meta["val_threshold"]))
                draws.append(row)
            best_draw = max(draws, key=lambda row: row["auc"])
            best_mix = max(((row[group], row["draw"], group) for row in draws
                            for group in ("unknown_pair", "known_pair") if group in row),
                           key=lambda item: item[0])
            folds.append(dict(fold=fold, n_pos=n, scores_sha256=meta["scores_sha256"], draws=draws,
                              best_draw=best_draw["draw"], max_draw_auc=best_draw["auc"],
                              best_mix_draw=best_mix[1], best_mix_group=best_mix[2],
                              max_mix_auc=best_mix[0]))
    np.testing.assert_array_equal(coverage, labels)
    return dict(input_sha256=input_hash, folds=folds, full_ten=mean(full),
                unknown_pair_ten=mean(unrecorded),
                max_draw_auc=float(np.mean([f["max_draw_auc"] for f in folds])),
                max_mix_auc=float(np.mean([f["max_mix_auc"] for f in folds])))


if __name__ == "__main__":
    results = {v: audit(v, d) for v, d in (("v20", "v2.0"), ("v32", "v3.2_ref_MDAv3.2-3"))}
    write_json(HERE / "evidence/table4-negative-candidates.json", results)
