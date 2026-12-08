"""Match target rankings on disease and miRNA target prevalence in each outer training fold."""
import json

import numpy as np

from check_v32_prediction_mix import OUT, R4


def fold_scores(ids, truth, probabilities, counts, totals):
    # numerator and denominator refer to training pairs for each held-out ID's miRNA.
    a, n = counts[ids[:, 0]], totals[ids[:, 0]]
    rows = {k: [] for k in ("same_disease", "known_mirnas", "within_0.05", "exact_rate",
                              "exact_counts", "exact_rate_interior")}
    for i in np.flatnonzero(truth):
        negative = np.flatnonzero((ids[:, 1] == ids[i, 1]) & ~truth)
        if not len(negative):
            continue
        known = (n[i] > 0) & (n[negative] > 0)
        cross = a[i]*n[negative] - a[negative]*n[i]
        equal = known & (cross == 0)
        masks = (np.ones(len(negative), bool), known,
                 known & (20*np.abs(cross) <= n[i]*n[negative]), equal,
                 equal & (n[negative] == n[i]), equal & (0 < a[i]) & (a[i] < n[i]))
        diff = probabilities[:, i, None] - probabilities[:, negative]
        win = (diff > 0) + .5*(diff == 0)
        for (name, result), mask in zip(rows.items(), masks, strict=True):
            if mask.any():
                # On identical focal IDs, compare against all same-disease alternatives.
                result.append((int(mask.sum()), win[:, mask].mean(1), win.mean(1),
                               int(n[i] > 0 and (a[i] == 0 or a[i] == n[i])), int(ids[i,1])))
    report, disease_sums = {}, {}
    for name, values in rows.items():
        if not values:
            report[name] = {"ids":0, "comparisons":0, "boundary_ids":0}
            continue
        numbers, rates, reference, boundary, diseases = zip(*values)
        differences = np.asarray(rates)[:,0]-np.asarray(rates)[:,1]
        disease_sums[name] = (np.bincount(diseases, weights=differences), np.bincount(diseases))
        report[name] = {"ids":len(values), "comparisons":sum(numbers), "boundary_ids":sum(boundary),
                        "positive_mean":np.mean(rates, axis=0).tolist(),
                        "comparison_mean":np.average(rates, axis=0, weights=numbers).tolist(),
                        "same_ids_unrestricted":np.mean(reference, axis=0).tolist()}
    return report, disease_sums


def main():
    dest = OUT/"four-type-fit"
    reference = json.loads((dest/"within-disease-ranks.json").read_bytes())
    with np.load(R4/"data/v3.2_ref_MDAv3.2-3.npz") as data:
        assert data["type_names"].tolist() == ["genetics", "epigenetics", "circulation", "target", "tissue"]
        y = data["Y"][:, :, :4] > 0
    folds, parts, clusters = [], [], []
    for f in range(5):
        with np.load(dest/f"fold{f}-none.npz") as full, np.load(dest/f"fold{f}-no_dv.npz") as single:
            for key in ("train", "val", "test", "truth"):
                np.testing.assert_array_equal(full[key], single[key])
            tr, ids = full["train"], full["test"]
            parts.append(ids)
            np.testing.assert_array_equal(full["truth"], y[tuple(ids.T)])
            totals = np.bincount(tr[:, 0], minlength=len(y)).astype(np.int64)
            counts = np.bincount(tr[y[tr[:,0],tr[:,1],3], 0], minlength=len(y)).astype(np.int64)
            probabilities = np.stack([z["probabilities"][:,3] for z in (full, single)])
            result, totals_by_disease = fold_scores(ids, full["truth"][:,3], probabilities, counts, totals)
        orig = [reference["folds"][f][arm]["target"] for arm in ("full","no_dv")]
        assert result["same_disease"]["comparisons"] == orig[0]["comparisons"]
        np.testing.assert_allclose(result["same_disease"]["positive_mean"],
                                   [r["positive_mean"] for r in orig], rtol=0, atol=1e-14)
        folds.append(result)
        clusters.append(totals_by_disease)
    assert sum(map(len, parts)) == 6342
    np.testing.assert_array_equal(np.unique(np.concatenate(parts), axis=0), np.argwhere(y.any(2)))
    summary = {}
    for key in folds[0]:
        cells = [fold[key] for fold in folds]
        row = {k:sum(c[k] for c in cells) for k in ("ids","comparisons","boundary_ids")}
        row["nonempty_folds"] = sum(c["ids"] > 0 for c in cells)
        if row["nonempty_folds"] == len(folds):
            for metric in ("positive_mean","comparison_mean","same_ids_unrestricted"):
                row[metric] = np.mean([c[metric] for c in cells], axis=0).tolist()
            row["positive_delta_by_fold"] = [c["positive_mean"][0]-c["positive_mean"][1] for c in cells]
            # Resample diseases once per draw across both arms and all folds. Fixed predictions.
            num = np.zeros((len(folds), y.shape[1]))
            den = np.zeros_like(num)
            for f, cluster in enumerate(clusters):
                wins, sizes = cluster[key]
                num[f,:len(wins)], den[f,:len(sizes)] = wins, sizes
            np.testing.assert_allclose(num.sum(1)/den.sum(1), row["positive_delta_by_fold"], atol=1e-14)
            active = den.any(0)
            nd = int(active.sum())
            draws = np.random.default_rng(1234).multinomial(nd, np.full(nd,1/nd), size=5000)
            sampled_den = draws @ den[:,active].T
            valid = (sampled_den>0).all(1)
            deltas = ((draws[valid] @ num[:,active].T) / sampled_den[valid]).mean(1)
            row["disease_bootstrap"] = {"diseases":nd, "valid_draws":int(valid.sum()),
                                        "percentile_95":np.quantile(deltas,[.025,.975]).tolist()}
        summary[key] = row
    report = {"arm_order":["full","no_dv"], "summary":summary, "folds":folds}
    (dest/"within-disease-target-history.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
