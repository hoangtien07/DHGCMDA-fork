"""Compare each held-out type to unrecorded types of the very same pair."""
import numpy as np
from scipy.stats import rankdata

from check_r4_negative_population import DATASETS, ROOT, check_scores
from research_score import HERE, digest, read_json, write_json


def concordance(values, target, unknown):
    positive = values[np.arange(len(target)), target, None]
    wins = ((values < positive) & unknown).sum(axis=1)
    ties = ((values == positive) & unknown).sum(axis=1)
    n = unknown.sum(axis=1)
    keep = n > 0
    credit = wins + ties / 2
    # Ranking one positive among only its admissible competitors gives the same credit.
    ranked = np.where(unknown, values, np.nan)
    ranked[np.arange(len(target)), target] = positive[:, 0]
    ranks = rankdata(ranked, axis=1, method="average", nan_policy="omit")
    np.testing.assert_array_equal(ranks[np.arange(len(target)), target] - 1, credit)
    per_type = []
    for kind in range(values.shape[1]):
        selected = keep & (target == kind)
        per_type.append(dict(eligible=int(selected.sum()), concordance=(
            float(np.mean(credit[selected] / n[selected])) if selected.any() else None)))
    return dict(test=len(target), eligible=int(keep.sum()), comparisons=int(n.sum()),
                wins=int(wins.sum()), ties=int(ties.sum()),
                per_type=per_type, macro_type=float(np.mean([r["concordance"] for r in per_type if r["eligible"]])),
                mean_per_positive=float(np.mean(credit[keep] / n[keep])),
                mean_per_comparison=float(credit.sum() / n.sum()))


def audit(version, dataset):
    out = HERE / "evidence" / ("table4-" + version.replace(".", ""))
    data = ROOT / "data" / f"{dataset}.npz"
    data_hash = digest(data)
    with np.load(data) as source:
        labels = source["Y"].astype(bool)
    coverage = np.zeros_like(labels, dtype=int)
    folds = []
    for fold in range(5):
        path = out / f"r4-fold{fold}-population.npy"
        meta = read_json(path.with_suffix(".json"))
        archive = out / f"r4-fold{fold}-seed1234.npz"
        assert meta["dataset_sha256"] == data_hash and meta["fold"] == fold
        assert digest(path) == meta["tensor_sha256"] and digest(archive) == meta["archived_sha256"]
        scores = np.load(path)
        with np.load(archive) as a:
            check_scores(scores, a)
            train, test = a["train"], a["test"]
        m, d, target = test.T
        np.add.at(coverage, (m, d, target), 1)
        assert labels[m, d, target].all()
        unknown = ~labels[m, d]
        values = scores[m, d]
        frequencies = np.bincount(train[:, 2], minlength=labels.shape[2])
        prior = np.broadcast_to(frequencies, values.shape)
        in_fit = np.zeros(labels.shape[:2], dtype=bool)
        in_fit[tuple(train[:, :2].T)] = True
        seen = in_fit[m, d]
        groups = {}
        for group, mask in (("all", np.ones_like(seen)), ("seen_in_fit", seen), ("unseen_in_fit", ~seen)):
            groups[group] = {name: concordance(v[mask], target[mask], unknown[mask])
                             for name, v in (("r4", values), ("fit_type_frequency", prior))}
        folds.append(dict(fold=fold, type_counts_fit=frequencies.tolist(), groups=groups))
    np.testing.assert_array_equal(coverage, labels)
    summary = {}
    for group in folds[0]["groups"]:
        summary[group] = {}
        for model in folds[0]["groups"][group]:
            rows = [f["groups"][group][model] for f in folds]
            summary[group][model] = dict(
                test=sum(r["test"] for r in rows), eligible=sum(r["eligible"] for r in rows),
                comparisons=sum(r["comparisons"] for r in rows),
                fold_mean=float(np.mean([r["mean_per_positive"] for r in rows])),
                fold_mean_macro_type=float(np.mean([r["macro_type"] for r in rows])))
    return dict(summary=summary, folds=folds)


if __name__ == "__main__":
    results = {version: audit(version, dataset) for version, (dataset, _) in DATASETS.items()}
    write_json(HERE / "evidence/table4-within-pair.json", results)
