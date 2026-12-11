"""Audit changes from the fit-frequency order on fixed v3.2 test pairs."""
import csv
from itertools import combinations

import numpy as np

from check_r4_tdrc_v32_axes import DATA, OUT, SOURCE_TYPES
from research_score import digest, read_json, write_json


def fold_cells(fold, split_ref, prev, channels, labels):
    path = OUT / f"r4-fold{fold}-population.npy"
    split = OUT / f"r4-fold{fold}-seed1234.npz"
    assert digest(path) == read_json(path.with_suffix(".json"))["tensor_sha256"]
    assert digest(split) == split_ref["split_archive_sha256"]
    with np.load(split) as z:
        train, test = z["train"], z["test"]
    m, d, kind = test.T
    fit = np.zeros_like(labels)
    fit[tuple(train.T)] = True
    assert labels[m,d,kind].all() and not fit[m,d,kind].any()
    counts = fit.sum((0,1))
    np.testing.assert_array_equal(counts, prev["fit_type_counts"])
    assert len(set(counts)) == len(counts)
    seen = fit[m,d].any(1)
    missing = ~labels[m,d]
    test_row, alt = np.nonzero(missing)
    pos = kind[test_row]
    eligible = missing.any(1)
    n = eligible.sum()
    assert n == prev["groups"]["all/all"]["positives"]
    weights = 1 / (n * missing.sum(1)[test_row])
    assert channels.shape == missing.shape
    predictions = {}
    for model, scores in (("r4", np.load(path)[m,d]), ("tdrc", channels)):
        assert np.isfinite(scores).all()
        a, b = scores[test_row,pos], scores[test_row,alt]
        predictions[model] = (a>b).astype(float) + 0.5*(a==b)
    prior = (counts[pos] > counts[alt]).astype(float)
    rows = []
    for k, name in enumerate(SOURCE_TYPES):
        for j, other in enumerate(SOURCE_TYPES):
            if k == j:
                continue
            for status in (False, True):
                cell = (pos == k) & (alt == j) & (seen[test_row] == status)
                w = weights[cell]
                freq = int(counts[k] > counts[j])
                record = dict(fold=fold, positive=name, alternative=other, seen=int(status),
                              comparisons=int(cell.sum()), prior_win=freq, weight=float(w.sum()))
                for model, vector in predictions.items():
                    credit = vector[cell]
                    change = credit - freq
                    record.update({f"{model}_wins": int((credit == 1).sum()), f"{model}_ties": int((credit == 0.5).sum()),
                                   f"{model}_gain": float(w @ np.maximum(change, 0)),
                                   f"{model}_loss": float(w @ np.maximum(-change, 0))})
                rows.append(record)
    # Reconstruct each previous type/status result, including its eligibility and weighting.
    for group, expected in prev["groups"].items():
        name, status = group.split("/")
        selected = np.ones(len(pos), dtype=bool)
        if name != "all":
            selected &= pos == SOURCE_TYPES.index(name)
        if status != "all":
            selected &= seen[test_row] == (status == "seen")
        assert selected.sum() == expected["comparisons"]
        for model, vec in dict(**predictions, fit_type_frequency=prior).items():
            np.testing.assert_allclose(np.average(vec[selected], weights=weights[selected]),
                                       expected[model], atol=1e-12, rtol=0)
    return rows


def balanced_scores(rows):
    # Give each direction of a fixed pair of types equal weight, then average folds.
    output = []
    for a,b in combinations(SOURCE_TYPES, 2):
        per_fold = []
        for fold in range(5):
            directions = []
            for pos, alt in ((a,b),(b,a)):
                cells = [r for r in rows if (r["fold"],r["positive"],r["alternative"]) == (fold,pos,alt)]
                support = sum(r["comparisons"] for r in cells)
                assert support > 0
                directions.append({model: sum(r[f"{model}_wins"] + 0.5*r[f"{model}_ties"] for r in cells)/support
                                   for model in ("r4","tdrc")})
            per_fold.append({model: (directions[0][model] + directions[1][model])/2 for model in ("r4","tdrc")})
        output.append(dict(types=[a,b], folds=per_fold,
                           **{model: float(np.mean([x[model] for x in per_fold])) for model in ("r4","tdrc")}))
    return output


def run():
    prev = read_json(OUT / "matched-within-pair.json")
    ref = read_json(OUT / "tdrc-r4-fit.json")
    channels = OUT / "tdrc-r4-fit-test-channels.npz"
    assert digest(DATA) == ref["input_sha256"] and digest(channels) == prev["tdrc_test_channels_sha256"]
    with np.load(DATA) as data:
        labels = data["Y"].astype(bool)
    rows = []
    with np.load(channels) as saved:
        for fold, (split, group) in enumerate(zip(ref["folds"], prev["folds"], strict=True)):
            assert fold == split["fold"] == group["fold"]
            rows.extend(fold_cells(fold, split, group, saved[f"fold{fold}"], labels))
    summary = {}
    for model in ("r4","tdrc"):
        flips_up = sum(r[f"{model}_wins"] for r in rows if not r["prior_win"])
        flips_down = sum(r["comparisons"]-r[f"{model}_wins"]-r[f"{model}_ties"] for r in rows if r["prior_win"])
        gain, loss = (sum(r[f"{model}_{key}"] for r in rows)/5 for key in ("gain","loss"))
        expected = prev["results"]["all/all"]
        np.testing.assert_allclose(gain-loss, expected[model]-expected["fit_type_frequency"], atol=1e-12, rtol=0)
        summary[model] = dict(corrected=flips_up, spoiled=flips_down, model_ties=sum(r[f"{model}_ties"] for r in rows),
                              weighted_gain=gain, weighted_loss=loss, net=gain-loss)
    path = OUT / "matched-type-order-cells.csv"
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return dict(comparisons=sum(r["comparisons"] for r in rows), cells_sha256=digest(path), models=summary,
                balanced_direction_scores=balanced_scores(rows),
                scoring="CSV weights sum to one per fold. Gains and losses use half credit for model ties. "
                        "Balanced scores weight the two directions equally within each fold; frequency scores 0.5.")


if __name__ == "__main__":
    write_json(OUT / "matched-type-order.json", run())
