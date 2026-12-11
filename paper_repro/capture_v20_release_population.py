"""Recover the full validation-selected v2.0 release prediction tensor."""

import argparse
import sys
from functools import partial

import numpy as np
from check_v20_release_triplet import CV, archive_path, array_hash, run
from research_score import digest, read_json, write_json


def capture(author, model, batch, optimizer, cfg, fold, info, index):
    source = archive_path("bundled", index)
    reference = read_json(source.with_suffix(".json"))
    assert reference["scores_sha256"] == digest(source)
    assert reference["fit"] == info and reference["seed"] == cfg.seed
    assert reference["negative_ids"] == array_hash(batch[2][1])
    cfg.epoch = reference["selected_epoch"]
    evaluations = []

    def collect(module, xs, result):
        if not module.training:
            evaluations.append(result[0].detach().cpu().numpy().copy())

    with model.register_forward_hook(collect):
        _, _, predictions, _ = author.train_epoch_optimized(model, batch, optimizer, cfg)
    heads, = evaluations
    assert heads.shape == (*batch[4].shape, 5) and np.isfinite(heads).all()
    assert heads.min() >= 0 and heads.max() <= 1
    np.testing.assert_allclose(heads[:, :, 1:].sum(axis=2), 1, rtol=0, atol=2e-6)
    with np.load(source) as archive:
        pairs = archive["pairs"]
        np.testing.assert_array_equal(batch[3][0].numpy(), pairs)
        np.testing.assert_array_equal(heads[tuple(pairs.T)], archive["selected"])
        np.testing.assert_array_equal(predictions.numpy(), archive["selected"])
    target = CV / f"bundled-fold{index}-population.npy"
    tmp = target.with_suffix(".tmp.npy")
    np.save(tmp, heads)
    tmp.replace(target)
    write_json(target.with_suffix(".json"), dict(
        fold=index, epoch=cfg.epoch, seed=cfg.seed, matched_pairs=len(pairs),
        source_sha256=digest(source), split_sha256=reference["split_sha256"],
        shape=list(heads.shape), tensor_sha256=digest(target),
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fold", type=int, choices=range(5))
    index = parser.parse_args().fold
    sys.argv = sys.argv[:1]
    run("bundled", fold_index=index, trace_training=partial(capture, index=index))
