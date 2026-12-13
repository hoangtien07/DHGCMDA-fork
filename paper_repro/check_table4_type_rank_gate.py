"""Check whether triplet F1 is attainable when its queried type must rank in the top k."""
from fractions import Fraction
from itertools import permutations

import numpy as np

from check_table4_pooled_folds import POOLS, load_fold
from research_score import HERE, read_json, write_json


def best_gated_f1(pos, neg, positive_count):
    if not len(pos):
        return 0.
    # All held-out positives remain in the denominator, including rejected ones.
    cut = np.unique(pos)
    tp = len(pos) - np.searchsorted(np.sort(pos), cut)
    fp = len(neg) - np.searchsorted(np.sort(neg), cut)
    return float(np.max(2 * tp / (positive_count + tp + fp)))


def evaluate(version):
    prior = read_json(HERE / f"evidence/table4-{version}/monotone-head-f1.json")
    folds, ids = [], []
    for i, source in enumerate(prior["sources"]):
        f, expected_ids = load_fold(version, i, include_type_ranks=True)
        assert source == dict(scores=f["source"], split=f["split"], threshold=f["threshold"])
        ids.extend(f["ids"])
        total = len(f["ids"])
        rows = []
        for k in range(1, f["type_count"] + 1):
            positive = f["pos"][f["ranks"] <= k]
            hits = len(positive)
            tp = int((positive >= f["threshold"]).sum())
            upper = Fraction(2 * hits, total + hits)
            pools = {}
            for pool in POOLS:
                fixed, best = [], []
                group = f["draws"][pool]
                for j, (scores, rank) in enumerate(zip(group["scores"], group["ranks"], strict=True)):
                    neg = scores[rank <= k]
                    fp = int((neg >= f["threshold"]).sum())
                    fixed.append(2 * tp / (total + tp + fp))
                    best.append(best_gated_f1(positive, neg, total))
                    assert fixed[-1] <= best[-1] + 1e-14 <= float(upper) + 2e-14
                    if k == f["type_count"]:
                        np.testing.assert_allclose(best[-1], prior["folds"][i][pool][j]["product"], rtol=0, atol=1e-12)
                if k == f["type_count"]:
                    np.testing.assert_allclose(np.mean(fixed), f["reference"][pool]["f1_validation"], rtol=0, atol=1e-8)
                pools[pool] = dict(fixed_threshold=fixed, test_threshold=best)
            ties = (f["ranks"] <= k) & (f["ranks"] + f["ties"] - 1 > k)
            # Row = queried dataset type, column = candidate prediction channel.
            matrix = np.stack([(f["positive_channel_ranks"][f["types"] == t] <= k).sum(axis=0)
                               for t in range(f["type_count"])])
            assert np.trace(matrix) == hits
            rows.append(dict(k=k, eligible=hits, ties_at_boundary=int(ties.sum()),
                             zero_fp_upper=str(upper), true_type_by_channel=matrix.tolist(), pools=pools))
        assert rows[-1]["eligible"] == total
        folds.append(dict(positive_count=total, by_k=rows))
    np.testing.assert_array_equal(np.sort(ids), expected_ids)
    summary = []
    for i in range(len(folds[0]["by_k"])):
        rows = [f["by_k"][i] for f in folds]
        hits = sum(r["eligible"] for r in rows)
        macro = sum(Fraction(r["zero_fp_upper"]) for r in rows) / len(rows)
        pooled = Fraction(2 * hits, len(ids) + hits)
        # Evaluate even incorrect bijections, both shared across folds and chosen per fold.
        sizes = [f["positive_count"] for f in folds]
        type_ids = np.arange(len(rows[0]["true_type_by_channel"]))
        mappings = list(permutations(type_ids.tolist()))
        caps = []
        for mapping in mappings:
            eligible = [int(np.asarray(r["true_type_by_channel"])[type_ids, mapping].sum()) for r in rows]
            caps.append([Fraction(2 * h, p + h) for h, p in zip(eligible, sizes, strict=True)])
        best_map = max(range(len(caps)), key=lambda m: sum(caps[m]))
        common = sum(caps[best_map]) / len(rows)
        per_fold = sum(map(max, zip(*caps))) / len(rows)
        assert macro <= common <= per_fold <= 1
        methods = {}
        for method in ("fixed_threshold", "test_threshold"):
            means = {p: float(np.mean([r["pools"][p][method] for r in rows])) for p in POOLS}
            means["best_draw_per_fold"] = float(np.mean([
                max(max(r["pools"][p][method]) for p in POOLS) for r in rows
            ]))
            methods[method] = means
        summary.append(dict(k=i + 1, eligible=hits, ties_at_boundary=sum(r["ties_at_boundary"] for r in rows),
                            fold_mean_zero_fp_upper=str(macro), pooled_zero_fp_upper=str(pooled),
                            best_common_permutation=list(mappings[best_map]), common_permutation_upper=str(common),
                            fold_specific_permutation_upper=str(per_fold), **methods))
    return dict(positive_count=len(ids), sources=prior["sources"], summary=summary, folds=folds)


if __name__ == "__main__":
    for version in ("v20", "v32"):
        write_json(HERE / f"evidence/table4-{version}/type-rank-gate.json", evaluate(version))
