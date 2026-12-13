"""Bound type-averaged triplet F1 on frozen heads, keeping one negative draw per fold."""
from fractions import Fraction

import numpy as np

from check_table4_monotone_auc import best_upper_set
from check_table4_monotone_heads import events, min_error_cost
from check_table4_pooled_folds import POOLS, load_fold
from check_v20_triplet_type_thresholds import cut_counts
from prepare_v32 import SOURCE_TYPES
from research_score import HERE, read_json, write_json


def type_optimum(heads, truth):
    positives = int(truth.sum())
    tp, called = cut_counts(truth, heads.prod(1))
    product = max(Fraction(2 * int(hit), positives + int(size)) for hit, size in zip(tp, called))
    ratio, counts = pooled_type_optimum([(heads, truth)], product)
    return product, ratio, counts


def averages(values, support):
    return {
        "macro": sum(values) / len(values),
        "weighted": sum(n * value for n, value in zip(support, values)) / sum(support),
    }


def pooled_type_optimum(samples, ratio=Fraction(0)):
    # Each draw retains its own monotone decision rule at the pooled objective.
    positives = sum(int(y.sum()) for _, y in samples)
    while True:
        a, b = ratio.numerator, ratio.denominator
        tp = called = 0
        for heads, truth in samples:
            selected = best_upper_set(heads, np.where(truth, 2 * b - a, -a))
            tp += int(truth[selected].sum())
            called += int(selected.sum())
        attained = Fraction(2 * tp, positives + called)
        if attained == ratio:
            break
        assert attained > ratio
        ratio = attained
    cost = min_error_cost([events(x, y) for x, y in samples], 2 * b - a, a)
    assert cost == 2 * (b - a) * positives
    return ratio, [tp, called - tp, positives - tp]


def evaluate(version):
    directory = HERE / f"evidence/table4-{version}"
    micro = read_json(directory / "monotone-head-f1.json")
    if version == "v20":
        types = ["circulation", "epigenetics", "target", "genetics"]
        baseline = read_json(directory / "release-triplet-cv/type-threshold-bounds.json")["folds"]
    else:
        types = list(SOURCE_TYPES)
        baseline = read_json(directory / "native-type-threshold-bounds.json")["runs"]["fit_only_42"]["folds"]
    folds, ids = [], []
    samples = {pool: [[] for _ in types] for pool in POOLS}
    for index in range(5):
        fold, expected_ids = load_fold(version, index, include_heads=True)
        assert fold["source"] == baseline[index]["scores_sha256"] == micro["sources"][index]["scores"]
        assert fold["split"] == baseline[index]["split_sha256"] == micro["sources"][index]["split"]
        ids.extend(fold["ids"])
        support = np.bincount(fold["types"], minlength=len(types)).tolist()
        assert len(support) == len(types) and min(support) > 0
        pools = {}
        for pool in POOLS:
            rows = []
            for j, neg in enumerate(fold["draws"][pool]["heads"]):
                heads = np.vstack((fold["heads"], neg))
                truth = np.arange(len(heads)) < len(fold["ids"])
                codes = np.r_[fold["types"], fold["draws"][pool]["types"][j]]
                assert np.all((codes >= 0) & (codes < len(types)))
                product, ceilings, counts = [], [], []
                for k in range(len(types)):
                    mask = codes == k
                    sample = heads[mask], truth[mask]
                    samples[pool][k].append(sample)
                    base, upper, numbers = type_optimum(*sample)
                    product.append(base)
                    ceilings.append(upper)
                    counts.append(numbers)
                tp, fp, fn = np.sum(counts, axis=0).tolist()
                assert Fraction(2 * tp, 2 * tp + fp + fn) <= Fraction(micro["folds"][index][pool][j]["by_type"])
                base = averages(product, support)
                prior = baseline[index]["pools"][pool]["draws"][j]
                if version == "v20":
                    np.testing.assert_allclose(float(base["macro"]), prior["metrics"]["macro_f1_oracle"], rtol=0, atol=1e-12)
                else:
                    for key in base:
                        np.testing.assert_allclose(float(base[key]), prior[key + "_ceiling"], rtol=0, atol=1e-12)
                rows.append(dict(product={k: str(v) for k, v in base.items()},
                                 optimal={k: str(v) for k, v in averages(ceilings, support).items()},
                                 tp_fp_fn_by_type=counts))
            pools[pool] = rows
        folds.append(dict(support=support, pools=pools))
        print(version, index, flush=True)
    np.testing.assert_array_equal(np.sort(ids), expected_ids)
    summary = {}
    for method in ("product", "optimal"):
        for key in ("macro", "weighted"):
            def scores(fold, pool):
                return [Fraction(r[method][key]) for r in fold["pools"][pool]]

            means = {pool: float(sum(sum(scores(f, pool)) for f in folds) / 50) for pool in POOLS}
            best = [max(v for pool in POOLS for v in scores(f, pool)) for f in folds]
            means["best_of_twenty"] = float(sum(best) / 5)
            summary[method + "_" + key] = means
    pooled = {}
    for pool, groups in samples.items():
        assert all(len(group) == 50 for group in groups)
        fits = [pooled_type_optimum(group) for group in groups]
        ratios, counts = zip(*fits)
        support = [tp + fn for tp, _, fn in counts]
        assert support == [10 * sum(f["support"][k] for f in folds) for k in range(len(types))]
        pooled[pool] = dict(f1={k: str(v) for k, v in averages(ratios, support).items()},
                            tp_fp_fn_by_type=counts)
    return dict(types=types, positives=len(ids), sources=micro["sources"], summary=summary,
                pooled_all_50_draws=pooled, folds=folds)


if __name__ == "__main__":
    for version in ("v20", "v32"):
        write_json(HERE / f"evidence/table4-{version}/type-mean-monotone-f1.json", evaluate(version))
