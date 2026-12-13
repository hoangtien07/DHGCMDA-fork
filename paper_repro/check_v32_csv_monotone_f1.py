"""F1 ceiling after refitting with CSV label order and independently selecting epochs."""
from fractions import Fraction
from statistics import mean

import numpy as np

import check_v32_native_triplet as port
from check_r4_score_heads import max_test_f1
from check_table4_monotone_heads import ceiling, verify_ratio
from check_v32_csv_epoch_selection import selected_path
from check_v32_split42_order_refit import data
from research_score import digest, read_json, write_json
from summarize_v32_native_triplet import POOLS


def evaluate():
    prior = read_json(port.OUT / "split42-local-csv-selected-cv.json")
    channels = 1 + np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])
    folds, ids = [], []
    for index, ref in enumerate(prior["folds"]):
        (_, labels, split, _, _, native, pairs, lookup, contract), _, _ = data(index)
        path = selected_path(index)
        assert digest(path) == ref["selected_scores"] and contract["split_sha256"] == ref["split"]
        with np.load(path) as archive:
            np.testing.assert_array_equal(archive["pairs"], pairs)
            scores = archive["heads"]

        def components(triples):
            m, d, k = triples.T
            ix = lookup[m, d]
            assert ix.min() >= 0
            return np.column_stack((scores[ix, 0], scores[ix, channels[k]]))

        pos = split["test"]
        ids.extend(np.ravel_multi_index(pos.T, labels.shape))
        positive = components(pos)
        row = dict(fold=index, epoch=ref["selected_epoch"], scores_sha256=ref["selected_scores"],
                   split_sha256=ref["split"], pools={})
        for pool, draws in zip(POOLS, (native, split["test_negs"]), strict=True):
            assert draws.shape == (10, len(pos), 3)
            product_scores, ceilings = [], []
            for neg in draws:
                assert not labels[tuple(neg.T)].any()
                negative = components(neg)
                h = np.vstack((positive, negative))
                truth = np.arange(len(h)) < len(pos)
                types = np.r_[pos[:, 2], neg[:, 2]]
                ratio = ceiling(h, truth, types)
                verify_ratio(h, truth, types, ratio)
                simple = max_test_f1(positive.prod(1), negative.prod(1))
                assert simple <= float(ratio) + 1e-12
                product_scores.append(simple)
                ceilings.append(str(ratio))
            np.testing.assert_allclose(mean(product_scores), ref["pools"][pool]["selected_csv_test_ceiling"],
                                       rtol=0, atol=1e-12)
            row["pools"][pool] = ceilings
        folds.append(row)
        print("fold", index, flush=True)
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    assert len(folds) == 5 and len(ids) == prior["positives"]
    means = {p: float(mean(Fraction(v) for f in folds for v in f["pools"][p])) for p in POOLS}
    best = mean(max(Fraction(v) for p in POOLS for v in f["pools"][p]) for f in folds)
    return dict(positives=len(ids), means=means, best_draw_per_fold=float(best), folds=folds)


if __name__ == "__main__":
    result = evaluate()
    write_json(port.OUT / "split42-local-csv-selected-monotone-f1.json", result)
    print(result["means"], result["best_draw_per_fold"])
