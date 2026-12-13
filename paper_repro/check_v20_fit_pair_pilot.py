"""Matched fold-0 negative-pair replacement, using only the v2 binary association list."""
import argparse
from functools import partial

import numpy as np
import torch

from check_case_rank_bounds import binary_pairs
from check_v20_release_triplet import CV, archive_path, array_hash, inputs, native_draws, run, sample_pairs
from research_score import binary, digest, mean, read_json, write_json
from summarize_v32_native_triplet import rank_metrics


def intervention(author, model, batch, optimizer, cfg, fold, info, *, arm, available):
    path = archive_path("bundled", 0)
    ref = read_json(path.with_suffix(".json"))
    assert digest(path) == ref["scores_sha256"] and info == ref["fit"]
    pos, original = batch[2]
    neg = original.numpy().copy()
    assert array_hash(neg) == ref["negative_ids"] and len(neg) == 10 * len(pos)
    known = binary_pairs()
    hit = known[tuple(neg.T)]
    pool = available & ~known
    pool[tuple(neg.T)] = False
    rng = np.random.default_rng(1234)
    add = rng.choice(np.argwhere(pool), size=int(hit.sum()), replace=False)
    control = rng.choice(np.flatnonzero(~hit), size=len(add), replace=False)
    removed = np.flatnonzero(hit) if arm == "known" else control
    if arm == "baseline":
        removed = removed[:0]
    changed = neg[removed].copy()
    neg[removed] = add[:len(removed)]
    assert len(np.unique(neg, axis=0)) == len(neg) and available[tuple(neg.T)].all()
    batch[2] = (pos, torch.from_numpy(neg))
    cfg.epoch = ref["selected_epoch"]
    _, _, predictions, _ = author.train_epoch_optimized(model, batch, optimizer, cfg)
    heads = predictions.numpy()
    pairs = batch[3][0].numpy()
    with np.load(path) as archive:
        np.testing.assert_array_equal(archive["pairs"], pairs)
        if arm == "baseline":
            np.testing.assert_array_equal(archive["selected"], heads)
    lookup = np.full(known.shape, -1)
    lookup[tuple(pairs.T)] = np.arange(len(pairs))

    def points(ids):
        m, d, k = np.moveaxis(ids, -1, 0)
        j = lookup[m, d]
        assert np.all(j >= 0)
        return heads[j, 0] * heads[j, k + 1]

    val = np.vstack((fold["val"], fold["val_neg"]))
    valid = binary(np.arange(len(val)) < len(fold["val"]), points(val), drop_intermediate=False)
    tp = points(fold["test"])
    draws = dict(r4_draws=fold["test_negs"], native_draws=native_draws(0, fold["test"], known.shape + (4,)))
    metrics = {}
    for pool_name, rows in draws.items():
        scores = points(rows)
        metrics[pool_name] = {}
        for name, threshold in (("own", valid["threshold"]), ("baseline", ref["metrics"]["selected"]["validation"]["threshold"])):
            metrics[pool_name][name] = mean([rank_metrics(tp, n, threshold) for n in scores])
        if arm == "baseline":
            for k, v in ref["metrics"]["selected"][pool_name].items():
                np.testing.assert_allclose(metrics[pool_name]["own"][k], v, rtol=0, atol=1e-12)
    if arm != "baseline":
        np.savez_compressed(CV / f"fit-negative-pilot-{arm}.npz", pairs=pairs, selected=heads,
                            added=add, removed=changed)
    return dict(arm=arm, epoch=cfg.epoch, init_seed=cfg.seed, draw_seed=1234, fold=0,
                replacement_count=len(removed), common_new_ids=array_hash(add), removed_ids=array_hash(changed),
                negative_ids=array_hash(neg), original_negative_ids=ref["negative_ids"], scores_sha256=array_hash(heads),
                validation=valid, metrics=metrics)


def compare():
    data, _, fold, _ = inputs(0)
    shape = data["Y"].shape
    path = archive_path("bundled", 0)
    changed = set()
    output = {}
    for arm in ("known", "control"):
        with np.load(CV / f"fit-negative-pilot-{arm}.npz") as z:
            if arm == "known":
                added = z["added"].copy()
            else:
                np.testing.assert_array_equal(added, z["added"])
            status = binary_pairs()[tuple(z["removed"].T)]
            assert np.all(status == (arm == "known"))
            changed.update(map(tuple, z["removed"]))
    assert len(changed) == 2 * len(added) and changed.isdisjoint(map(tuple, added))
    changed.update(map(tuple, added))
    omit = np.zeros(shape[:2], dtype=bool)
    omit[tuple(np.array(sorted(changed)).T)] = True
    for field in ("test", "test_negs", "val", "val_neg"):
        m, d, _ = np.moveaxis(fold[field], -1, 0)
        assert not omit[m, d].any()
    native = native_draws(0, fold["test"], shape)
    m, d, k = np.moveaxis(native, -1, 0)
    skip = omit[m, d]
    for arm in ("baseline", "known", "control"):
        report = read_json(CV / f"fit-negative-pilot-{arm}.json")
        archive = path if arm == "baseline" else CV / f"fit-negative-pilot-{arm}.npz"
        with np.load(archive) as z:
            heads = z["selected"]
            assert array_hash(heads) == report["scores_sha256"]
            idx = np.full(shape[:2], -1)
            idx[tuple(z["pairs"].T)] = np.arange(len(heads))
        def points(m, d, k):
            j = idx[m, d]
            assert (j >= 0).all()
            return heads[j, 0] * heads[j, k + 1]
        pos = points(*fold["test"].T)
        balanced = report["metrics"]["r4_draws"]["own"]
        threshold = report["validation"]["threshold"]
        native_clean = mean([rank_metrics(pos, neg[~s], threshold)
                             for neg, s in zip(points(m, d, k), skip, strict=True)])
        output[arm] = dict(r4=balanced, native_common=native_clean)
    return dict(removed_native_occurrences=int(skip.sum()), removed_native_pairs=len(set(zip(m[skip], d[skip]))),
                changed_pair_union=len(changed), runs=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("baseline", "known", "control", "compare"))
    arm = parser.parse_args().arm
    if arm == "compare":
        write_json(CV / "fit-negative-pilot-comparison.json", compare())
        raise SystemExit
    data, args, fold, _ = inputs(0)
    available, _ = sample_pairs(fold, data["Y"].shape[:2], args)
    result = run("bundled", fold_index=0, trace_training=partial(intervention, arm=arm, available=available))
    write_json(CV / f"fit-negative-pilot-{arm}.json", result)
