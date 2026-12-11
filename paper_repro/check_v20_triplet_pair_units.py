"""Count each test pair once within the frozen v2.0 triplet folds."""

import numpy as np
from check_case_rank_bounds import binary_pairs
from check_v20_release_triplet import CV, inputs
from research_score import binary, digest, mean, read_json, write_json
from score_v20_release_population import evaluate


METRICS = ("expected_auc", "expected_draw_aupr", "expected_draw_f1")


def threshold_on_validation(scores, positives, negatives):
    ids = np.r_[positives, negatives]
    truth = np.arange(len(ids)) < len(positives)
    return binary(truth, scores[ids], drop_intermediate=False)["threshold"]


def summarize():
    baseline_path = CV / "population-existence-vs-joint.json"
    baseline = read_json(baseline_path)
    known = binary_pairs()
    folds, test_units, unseen_units, triples = [], [], [], []
    for index, previous in enumerate(baseline["folds"]):
        data, _, fold, split = inputs(index)
        labels = data["Y"].astype(bool)
        typed = labels.any(axis=2)
        assert not (typed & ~known).any()
        path = CV / f"bundled-fold{index}-population.npy"
        meta = read_json(path.with_suffix(".json"))
        assert previous["fold"] == meta["fold"] == index and previous["epoch"] == meta["epoch"]
        assert digest(path) == previous["tensor_sha256"] == meta["tensor_sha256"]
        assert split["scores_sha256"] == meta["split_sha256"]
        scores = np.load(path, mmap_mode="r")[:, :, 0].ravel()
        pair_ids = {k: np.ravel_multi_index(fold[k][:, :2].T, known.shape)
                    for k in ("train", "test", "val", "val_neg")}
        test = pair_ids["test"]
        unique_test, multiplicity = np.unique(test, return_counts=True)
        fit = np.unique(pair_ids["train"])
        val = np.unique(pair_ids["val"])
        val_neg = np.unique(pair_ids["val_neg"])
        new_test = np.setdiff1d(unique_test, np.union1d(fit, val))
        assert typed.ravel()[unique_test].all()
        triples.extend(np.ravel_multi_index(fold["test"].T, labels.shape))
        test_units.extend(unique_test)
        unseen_units.extend(new_test)
        threshold = threshold_on_validation(scores, pair_ids["val"], pair_ids["val_neg"])
        assert threshold == previous["threshold"]
        pools = {}
        for name, eligible in (("untyped_pair", ~typed.ravel()), ("no_binary_link", ~known.ravel())):
            negatives = scores[eligible]
            negative_triples = np.repeat(negatives, labels.shape[2])
            assert not eligible[unique_test].any() and not eligible[val].any()
            retained_val_neg = val_neg[eligible[val_neg]]
            pair_threshold = threshold_on_validation(scores, val, retained_val_neg)
            ref = previous["pools"][name]
            baseline_replay = evaluate(scores[test], negative_triples, threshold)
            for key in METRICS:
                np.testing.assert_allclose(baseline_replay[key], ref[key], rtol=0, atol=1e-12)
            positive_only = evaluate(scores[unique_test], negative_triples, threshold)
            distinct = evaluate(scores[unique_test], negatives, threshold)
            recalibrated = evaluate(scores[unique_test], negatives, pair_threshold)
            novel = evaluate(scores[new_test], negatives, pair_threshold)
            # Every eligible negative pair has the same four unrecorded codes.
            np.testing.assert_allclose(positive_only["expected_auc"], distinct["expected_auc"], rtol=0, atol=1e-12)
            np.testing.assert_allclose(distinct["expected_draw_aupr"], recalibrated["expected_draw_aupr"],
                                       rtol=0, atol=1e-12)
            pools[name] = dict(negative_pairs=int(eligible.sum()), val_negatives=len(retained_val_neg),
                               pair_threshold=pair_threshold, triple=baseline_replay,
                               distinct_positives=positive_only, distinct_pairs=distinct,
                               pair_validation=recalibrated, unseen_positive_pairs=novel)
        folds.append(dict(fold=index, epoch=meta["epoch"], tensor_sha256=meta["tensor_sha256"],
                          split_sha256=meta["split_sha256"], triplet_threshold=threshold,
                          test_triples=len(test), test_pairs=len(unique_test),
                          repeated_in_fold=int((multiplicity > 1).sum()), seen_in_fit=int(np.isin(unique_test, fit).sum()),
                          seen_in_validation=int(np.isin(unique_test, val).sum()), unseen_pairs=len(new_test),
                          validation_pairs=len(val), pools=pools))

    np.testing.assert_array_equal(np.sort(triples), np.flatnonzero(labels))
    ids, uses = np.unique(test_units, return_counts=True)
    np.testing.assert_array_equal(ids, np.flatnonzero(typed))
    np.testing.assert_array_equal(np.sort(unseen_units), ids[uses == 1])
    assert len(folds) == 5
    summaries = {}
    for pool in folds[0]["pools"]:
        summaries[pool] = {
            condition: mean([{key: f["pools"][pool][condition][key] for key in METRICS} for f in folds])
            for condition in ("triple", "distinct_positives", "distinct_pairs", "pair_validation", "unseen_positive_pairs")
        }
    write_json(CV / "pair-unit-comparison.json", dict(
        reference_sha256=digest(baseline_path), score="existence; same triplet-selected epochs",
        test_triples=len(triples), test_pair_fold_observations=len(test_units), unique_test_pairs=len(ids),
        pairs_appearing_in_multiple_test_folds=int((uses > 1).sum()), unique_unseen_pairs=len(unseen_units),
        pools=summaries, folds=folds))


if __name__ == "__main__":
    summarize()
