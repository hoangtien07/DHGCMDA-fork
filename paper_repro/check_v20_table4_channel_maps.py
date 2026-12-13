"""Score all four-type channel permutations with and without the Top-3 filter."""
from fractions import Fraction
from itertools import permutations

import numpy as np

from check_table4_monotone_auc import optimum
from check_table4_pooled_folds import POOLS, load_fold
from check_table4_type_rank_gate import best_gated_f1
from research_score import HERE, read_json, write_json


DIRECTORY = HERE / "evidence/table4-v20"
MAPS = list(permutations(range(4)))


def type_curve(heads, truth):
    p = int(truth.sum())
    n = len(truth) - p
    if not p or not n:
        return np.array([[0, 0], [n, p]])
    _, _, hull = optimum(heads, truth, np.zeros(len(truth), int))
    return np.asarray(hull)


def highest_f1(curves, positives):
    # The four independent decisions share the denominator of triplet F1.
    ratio = Fraction(0)
    while True:
        a, b = ratio.numerator, ratio.denominator
        fp = tp = 0
        for curve in curves:
            false, true = curve.T
            j = np.argmax(2 * b * true - a * (false + true))
            fp += int(false[j])
            tp += int(true[j])
        attained = Fraction(2 * tp, positives + tp + fp)
        if attained == ratio:
            return ratio, [tp, fp, positives - tp]
        assert attained > ratio
        ratio = attained


def score_draw(fold, pool, j, k):
    neg = fold["draws"][pool]
    vectors = np.vstack((fold["channels"], neg["channels"][j]))
    types = np.r_[fold["types"], neg["types"][j]]
    p = len(fold["pos"])
    truth = np.arange(len(types)) < p
    prob = vectors[:, 1:]
    ranks = 1 + (prob[:, :, None] > prob[:, None, :]).sum(axis=1)
    joint = vectors[:, :1] * prob
    ids = np.arange(len(types))
    np.testing.assert_array_equal(joint[ids, types], np.r_[fold["pos"], neg["scores"][j]])
    curves = {}
    for t in range(4):
        for c in range(4):
            mask = (types == t) & (ranks[:, c] <= k)
            curves[t, c] = type_curve(vectors[mask][:, [0, c + 1]], truth[mask])
    rows = []
    for mapping in MAPS:
        c = np.asarray(mapping)[types]
        eligible = ranks[ids, c] <= k
        scores = joint[ids, c]
        product = best_gated_f1(scores[eligible & truth], scores[eligible & ~truth], p)
        ratio, counts = highest_f1([curves[t, c] for t, c in enumerate(mapping)], p)
        hits = int((eligible & truth).sum())
        assert product <= float(ratio) + 1e-14 and ratio <= Fraction(2 * hits, p + hits)
        rows.append(dict(product=product, monotone=str(ratio), tp_fp_fn=counts))
    return rows, curves


def pooled_optimum(all_folds, sizes, mode):
    channel_maps = np.asarray(MAPS)
    ratio = Fraction(0)
    while True:
        a, b = ratio.numerator, ratio.denominator
        fold_counts, fold_draws = [], []
        for fold in all_folds:
            # Compute each type/channel decision only once per draw and objective.
            candidates = []
            for curves in fold:
                cells = np.empty((4, 4, 2), dtype=np.int64)
                for key, curve in curves.items():
                    fp, tp = curve.T
                    cells[key] = curve[np.argmax(2 * b * tp - a * (tp + fp))]
                candidates.append(cells[np.arange(4), channel_maps].sum(axis=1))
            candidates = np.asarray(candidates)
            fp, tp = np.moveaxis(candidates, -1, 0)
            draws = np.argmax(2 * b * tp - a * (tp + fp), axis=0)
            fold_counts.append(candidates[draws, np.arange(len(MAPS))])
            fold_draws.append(draws)
        fp, tp = np.moveaxis(np.asarray(fold_counts), -1, 0)
        objective = 2 * b * tp - a * (tp + fp)
        if mode == "fold_specific":
            chosen = objective.argmax(axis=1)
        else:
            index = 0 if mode == "identity" else int(objective.sum(axis=0).argmax())
            chosen = np.full(len(sizes), index)
        selected = []
        for i, m in enumerate(chosen):
            draw = int(fold_draws[i][m])
            hits, false = int(tp[i, m]), int(fp[i, m])
            selected.append(dict(mapping=MAPS[m], pool=POOLS[draw // 10], draw=draw % 10,
                                 tp=hits, fp=false, fn=sizes[i] - hits))
        hits, false, missed = (sum(r[key] for r in selected) for key in ("tp", "fp", "fn"))
        attained = Fraction(2 * hits, 2 * hits + false + missed)
        if attained == ratio:
            assert int(objective[np.arange(len(sizes)), chosen].sum()) == a * sum(sizes)
            return dict(fraction=str(ratio), f1=float(ratio), tp=hits, fp=false, fn=missed, selected=selected)
        assert attained > ratio
        ratio = attained


def summarize(folds):
    result = {}
    for metric in ("product", "monotone"):
        by_pool = {}
        for pool in (*POOLS, "best_of_twenty"):
            values = []
            for fold in folds:
                draws = [row for name in POOLS for row in fold[name]] if pool == "best_of_twenty" else fold[pool]
                arr = [[Fraction(row[metric]) for row in draw] for draw in draws]
                values.append([max(items) if pool == "best_of_twenty" else sum(items) / len(items)
                               for items in zip(*arr)])
            common = [sum(items) / len(folds) for items in zip(*values)]
            best = max(range(len(MAPS)), key=common.__getitem__)
            by_pool[pool] = dict(identity=float(common[0]), best_common=float(common[best]),
                                 mapping=MAPS[best], fold_specific=float(sum(map(max, values)) / len(folds)))
        result[metric] = by_pool
    return result


def main():
    old = read_json(DIRECTORY / "monotone-head-f1.json")
    gates = read_json(DIRECTORY / "type-rank-gate.json")
    ids, results = [], {k: [] for k in (3, 4)}
    curves = {k: [] for k in results}
    sizes = []
    for i, source in enumerate(old["sources"]):
        fold, expected = load_fold("v20", i, include_channels=True)
        assert source == gates["sources"][i] == dict(scores=fold["source"], split=fold["split"], threshold=fold["threshold"])
        ids.extend(fold["ids"])
        sizes.append(len(fold["ids"]))
        for k in results:
            pools = {}
            choices = []
            for pool in POOLS:
                rows = []
                for j in range(10):
                    row, cells = score_draw(fold, pool, j, k)
                    choices.append(cells)
                    reference = gates["folds"][i]["by_k"][k - 1]["pools"][pool]["test_threshold"][j]
                    np.testing.assert_allclose(row[0]["product"], reference, rtol=0, atol=1e-12)
                    if k == 4:
                        assert row[0]["monotone"] == old["folds"][i][pool][j]["by_type"]
                    rows.append(row)
                pools[pool] = rows
            results[k].append(pools)
            curves[k].append(choices)
        print(f"fold {i} complete", flush=True)
    np.testing.assert_array_equal(np.sort(ids), expected)
    # The compact rows preserve exact upper bounds and a witness for every mapping.
    output = {}
    for k, folds in results.items():
        pooled = {mode: pooled_optimum(curves[k], sizes, mode) for mode in ("identity", "common", "fold_specific")}
        assert pooled["identity"]["f1"] <= pooled["common"]["f1"] <= pooled["fold_specific"]["f1"]
        output[k] = dict(summary=summarize(folds), pooled=pooled, folds=[
            {pool: [[f"{r['product']:.17g} {r['monotone']} " + ",".join(map(str, r["tp_fp_fn"])) for r in row]
                    for row in fold[pool]] for pool in POOLS} for fold in folds])
    previous = read_json(DIRECTORY / "pooled-monotone-head-f1.json")
    assert output[4]["pooled"]["identity"]["fraction"] == previous["pooled"]["by_type"]["fraction"]
    write_json(DIRECTORY / "permuted-top3-f1.json",
               dict(positives=len(ids), sources=old["sources"], mappings=MAPS,
                    row_format="product_f1 monotone_f1_fraction TP,FP,FN", by_k=output))


if __name__ == "__main__":
    main()
