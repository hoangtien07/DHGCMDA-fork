"""Compare shared versus view-specific HGCN features on the locked split-42 triplet folds."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import torch

import check_v32_native_triplet as port
from check_v32_knn_training import AugmentedKNN
from check_v32_matched_within_pair import win_rate
from check_v32_negative_population import paths
from check_v32_paired_fit_exposure import credit
from research_score import digest, mean, read_json, write_json
from summarize_v32_native_triplet import POOLS, score_checkpoint


STEM = "native-triplet-view-routing"


def train_arm(index, mode):
    base = port.inputs(index, 42)
    reference, _ = paths(index)
    control = read_json(reference.with_suffix(".json"))
    assert control["scores_sha256"] == digest(reference)
    inputs_seen, calls = {}, {}
    native_train = port.train

    def instrument(author, cfg, batch, *args, **kwargs):
        cfg.epoch = 30
        constructor = author.HeterogenousGraphCLAMIR

        def model_with_hooks(*params):
            model = constructor(*params)

            def route(layer, axis, association, v1, v2):
                first = torch.cat((association, v1), dim=1)
                second = torch.cat((association, v2), dim=1)
                assert not torch.equal(first, second)
                inputs_seen[axis] = [port.array_hash(t) for t in (first, second)]
                counts = calls[axis] = dict(train=0, eval=0)

                def observe(module, xs):
                    shared, g1, repeated, g2 = xs
                    assert shared is repeated and torch.equal(shared, first)
                    counts["train" if module.training else "eval"] += 1
                    if mode == "own":
                        return shared, g1, second, g2

                layer.register_forward_pre_hook(observe)

            route(model.CL_HGCN_mi, "mirna", batch[4], batch[9], batch[1])
            route(model.CL_HGCN_dis, "disease", batch[4].T, batch[8], batch[0])
            return model

        with patch.object(author, "HeterogenousGraphCLAMIR", model_with_hooks):
            return native_train(author, cfg, batch, *args, **kwargs)

    with TemporaryDirectory(dir=port.OUT) as tmp:
        scratch = Path(tmp)
        with patch.multiple(port, OUT=scratch, inputs=lambda *_: base, train=instrument):
            port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                     without_type_smoothing=True, direct_log=True, recount_type_weights=True,
                     select_knn=True, split_seed=42, fit_only_negatives=True)
        meta = read_json(scratch / reference.with_suffix(".json").name)
        assert meta["stop_epoch"] == 30 and all(v == dict(train=30, eval=5) for v in calls.values())
        for field in ("seed", "code_sha256", "knn_input_sha256", "fit_negative_ids", "fit_target_sha256",
                      "view_sha256", "split_sha256", "parameters", "type_loss_weights", "config_sha256",
                      "release_channels", "source_channels", "native_sha256"):
            assert meta[field] == control[field], field
        assert meta["knn_refresh"]["initial_graphs"] == control["knn_refresh"]["initial_graphs"]
        path = scratch / reference.name
        assert meta["scores_sha256"] == digest(path)
        with np.load(path) as archive, np.load(reference) as saved:
            np.testing.assert_array_equal(archive["pairs"], saved["pairs"])
            if mode == "shared":
                np.testing.assert_array_equal(archive["epoch30"], saved["epoch30"])
                assert meta["metrics"]["epoch30"] == control["metrics"]["epoch30"]
            else:
                assert np.any(archive["epoch30"] != saved["epoch30"])
                dest = port.OUT / f"{STEM}-fold{index}.npz"
                np.savez_compressed(scratch / dest.name, pairs=archive["pairs"], epoch30=archive["epoch30"])
                (scratch / dest.name).replace(dest)
        report = dict(fold=index, reference_sha256=digest(reference), feature_sha256=inputs_seen, calls=calls,
                      metrics=meta["metrics"]["epoch30"], split_sha256=meta["split_sha256"])
        if mode == "own":
            report["archive_sha256"] = digest(dest)
        write_json(port.OUT / f"{STEM}-fold{index}-{mode}.json", report)


def compare():
    folds, ids, rank_changes = [], [], []
    for i in range(5):
        _, labels, fold, _, _, native, pairs, lookup, contract = port.inputs(i, 42)
        ids.extend(np.ravel_multi_index(fold["test"].T, labels.shape))
        reference, _ = paths(i)
        alt = port.OUT / f"{STEM}-fold{i}.npz"
        trial = read_json(port.OUT / f"{STEM}-fold{i}-own.json")
        assert digest(alt) == trial["archive_sha256"] and trial["split_sha256"] == contract["split_sha256"]
        assert digest(reference) == trial["reference_sha256"]
        ref_meta = read_json(reference.with_suffix(".json"))
        stats, ranks = {}, {}
        for name, path, ref in (("shared", reference, ref_meta["metrics"]["epoch30"]), ("own", alt, trial["metrics"])):
            with np.load(path) as z:
                np.testing.assert_array_equal(z["pairs"], pairs)
                heads = z["epoch30"]
                val, pools = score_checkpoint(heads, pairs, lookup, fold, native)
            channels = np.array([1 + port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])

            def points(queries):
                m, d, k = np.moveaxis(queries, -1, 0)
                rows = lookup[m, d]
                assert np.all(rows >= 0)
                return heads[rows, 0] * heads[rows, channels[k]]

            positive = points(fold["test"])
            ranks[name] = np.mean([credit(positive, neg) for neg in points(native)], axis=0)
            np.testing.assert_allclose(ranks[name].mean(), pools["native_draws"]["auc"], atol=1e-12, rtol=0)
            m, d, k = fold["test"].T
            alternatives = ~labels[m, d]
            conditional = heads[lookup[m, d]][:, channels]
            rates = win_rate(conditional, k, alternatives)
            within_pair = float(rates[alternatives.any(1)].mean())
            np.testing.assert_allclose(within_pair, ref["within_pair"], atol=1e-12, rtol=0)
            assert val == ref["validation"]
            for pool in POOLS:
                np.testing.assert_allclose([pools[pool][k] for k in ref[pool]], list(ref[pool].values()), rtol=0, atol=1e-12)
            stats[name] = dict(validation_aupr=val["aupr"], within_pair=within_pair,
                               **{p + "_" + k: v for p in POOLS for k, v in ref[p].items()})
        stats["difference"] = {k: v - stats["shared"][k] for k, v in stats["own"].items()}
        rank_changes.append(ranks["own"] - ranks["shared"])
        folds.append(stats)
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    replay = read_json(port.OUT / f"{STEM}-fold0-shared.json")
    first = read_json(port.OUT / f"{STEM}-fold0-own.json")
    for field in ("reference_sha256", "feature_sha256", "calls", "split_sha256"):
        assert replay[field] == first[field]
    change = np.concatenate(rank_changes)
    kinds = np.asarray(ids) % len(port.prep.SOURCE_TYPES)
    by_type = {t: dict(triplets=int((kinds == k).sum()), mean_change=float(change[kinds == k].mean()))
               for k, t in enumerate(port.prep.SOURCE_TYPES)}
    write_json(port.OUT / f"{STEM}-cv.json", dict(split_seed=42, epoch=30, positives=len(ids), folds=folds,
               fold_mean={arm: mean([row[arm] for row in folds]) for arm in folds[0]},
               tdrc_per_positive=dict(by_type=by_type, fraction_improved=float((change > 0).mean()),
                                      mean_change=float(change.mean()))))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fold", type=int, choices=range(5))
    cli.add_argument("--mode", choices=("shared", "own"), default="own")
    options = cli.parse_args()
    if options.fold is None:
        compare()
    else:
        train_arm(options.fold, options.mode)
