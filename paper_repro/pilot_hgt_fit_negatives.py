"""Paired intervention on fold 0's contradictory R4 existence negatives."""
import argparse
from types import SimpleNamespace

import numpy as np

from check_case_rank_bounds import binary_pairs
from check_r4_negative_population import replay
from check_table4_test_draw_mask import sample_pairs
from figure4b_v20_population import DATA, HISTORY, OUT
from research_score import digest, read_json, write_json
from score_figure4b_v20_binary_links import auc


PILOT = OUT / "hgt-fit-negatives-fold0"
LOCK = PILOT / "ids.npz"
CONDITIONS = ("original", "remove_linked", "control")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("lock", "run", "score"))
    parser.add_argument("--condition", choices=CONDITIONS[1:])
    parser.add_argument("--arm", choices=("full", "direct"))
    options = parser.parse_args()
    if options.action == "run" and not (options.arm and options.condition):
        parser.error("run needs --arm and --condition")
    row = read_json(OUT / "fig4b-hgt-common-negative-populations.json")["seeds"]["1234"]["folds"][0]
    assert row["fold"] == 0 and row["common_epoch"] == 130
    sources = row["sources"]
    with np.load(OUT / sources["full"]["archive"]) as z:
        fold = {k: z[k] for k in ("train", "val", "test", "val_neg", "test_neg", "test_negs")}
    linked = binary_pairs()
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    available, original = sample_pairs(fold, linked.shape, args)
    assert args.seed == 1234 and len(original) == 11080
    bad = linked[tuple(original.T)]
    assert bad.sum() == 235
    pool = available & ~linked
    pool[tuple(original.T)] = False
    rng = np.random.default_rng(1234)
    candidates = np.argwhere(pool)
    added = candidates[rng.choice(len(candidates), bad.sum(), replace=False)]
    controls = np.sort(rng.choice(np.flatnonzero(~bad), bad.sum(), replace=False))
    common = ~linked
    common[tuple(original.T)] = False
    common[tuple(added.T)] = False
    ids = dict(original=original, remove_linked=np.flatnonzero(bad), control=controls,
               added=added, test=fold["test"], common_negative_pairs=common)
    assert int(common.sum()) == 173310 - 235
    if options.action == "lock":
        PILOT.mkdir(exist_ok=True)
        if not LOCK.exists():
            np.savez_compressed(LOCK, **ids)
    with np.load(LOCK) as stored:
        for k, value in ids.items():
            np.testing.assert_array_equal(stored[k], value)
    if options.action == "lock":
        print(f"ID lock {digest(LOCK)}")
        return
    if options.action == "run":
        variant = original.copy()
        variant[ids[options.condition]] = added
        assert len(np.unique(variant, axis=0)) == len(original)
        assert np.count_nonzero(np.any(variant != original, axis=1)) == len(added)
        assert linked[tuple(variant.T)].sum() == (0 if options.condition == "remove_linked" else 235)
        assert not common[tuple(variant.T)].any()
        archive = OUT / sources[options.arm]["archive"]
        assert digest(archive) == sources[options.arm]["archive_sha256"]
        replay(0, archive.with_suffix(""), PILOT / f"{options.condition}-{options.arm}.npy",
               DATA, HISTORY, common_arm=options.arm, train_seed=1234, fit_samples=(original, variant))
        return
    results = {}
    for condition in CONDITIONS:
        result = {}
        for arm, source in sources.items():
            path = OUT / source["tensor"] if condition == "original" else PILOT / f"{condition}-{arm}.npy"
            sha = digest(path)
            if condition == "original":
                assert sha == source["tensor_sha256"]
            tensor = np.load(path)
            pos = tensor[tuple(fold["test"].T)]
            mass = tensor.sum(axis=2, dtype=np.float64)
            pairs = np.unique(fold["test"][:, :2], axis=0)
            result[arm] = dict(tensor_sha256=sha, triplet_auc=auc(pos, tensor[common]),
                               pair_auc=auc(mass[tuple(pairs.T)], mass[common]),
                               archive_draw_auc=float(np.mean([auc(pos, tensor[tuple(neg.T)]) for neg in fold["test_negs"]])))
            if condition == "original":
                old_pool = common.copy()
                old_pool[tuple(added.T)] = True
                prior = read_json(OUT / "fig4b-hgt-binary-links.json")["seeds"]["1234"]["folds"][0]
                expected = prior["groups"]["unrecorded"]["crossed_auc"][arm + "_" + arm]
                np.testing.assert_allclose(auc(pos, tensor[old_pool]), expected, rtol=0, atol=1e-12)
        result["direct_minus_full"] = {k: result["direct"][k] - result["full"][k]
                                       for k in ("triplet_auc", "pair_auc", "archive_draw_auc")}
        results[condition] = result
    contrast = {k: v - results["control"]["direct_minus_full"][k]
                for k, v in results["remove_linked"]["direct_minus_full"].items()}
    write_json(PILOT / "results.json", dict(fold=0, training_seed=1234, epoch=130, id_lock_sha256=digest(LOCK),
               positives=len(fold["test"]), negative_pairs=int(common.sum()), replacement_count=len(added),
               fit_negative_pairs=len(original), id_sampling_seed=1234,
               primary="triplet_auc over release-unrecorded pairs excluding the union of fit negatives",
               results=results, removal_minus_control=contrast))


if __name__ == "__main__":
    main()
