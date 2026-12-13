"""Score frozen checkpoint readouts with similarity edges from three graph epochs."""
import argparse
from unittest.mock import patch

import numpy as np
import torch

import check_v32_native_triplet as port
from check_v32_hgt_edge_weights import AXES
from check_v32_knn_training import AugmentedKNN
from check_v32_negative_population import paths
from research_score import digest, mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS, rank_metrics


def measure(index):
    archive, population = paths(index)
    control = read_json(archive.with_suffix(".json"))
    ref = read_json(port.OUT / f"native-hgt-edge-weights-fold{index}.json")
    epoch = control["best_epoch"]
    assert epoch == ref["epoch"] and digest(population) == ref["population_file_sha256"]
    baseline = np.load(population, mmap_mode="r")
    _, _, fold, _, _, native, _, _, contract = port.inputs(index, split_seed=42)
    assert contract["split_sha256"] == ref["split_sha256"]
    stored = control["metrics"]["selected"]
    threshold = stored["validation"]["threshold"]
    channels = np.array([1 + port.prep.RELEASE_TYPES.index(t) for t in port.prep.SOURCE_TYPES])
    snapshots, results = {}, {}
    native_train = port.train

    def instrument(author, cfg, batch, *args, **kwargs):
        build, test = author.create_hetero_data_optimized, author.test_optimized
        current = -5

        def snapshot(*items):
            nonlocal current
            graph = build(*items)
            current += 5
            if current in (0, 5, epoch):
                edges = {}
                for axis in AXES:
                    key = (axis, "similar", axis)
                    edges[key] = graph[key].edge_index.detach().clone()
                    assert port.array_hash(edges[key]) == ref["graph_builds"][current // 5][axis]["edge_index_sha256"]
                snapshots[current] = edges
            return graph

        def swap(model, data, *xs):
            if current != epoch or results:
                return test(model, data, *xs)
            features, relations = {}, {}

            def observe(_, args):
                nodes, indices = args
                features.update({k: v.detach().clone() for k, v in nodes.items()})
                relations.update(indices)

            with model.hgt_layers[0].register_forward_pre_hook(observe):
                original = test(model, data, *xs)
            assert not model.training and len(model.hgt_layers) == 2 and set(features) == set(AXES)
            with torch.no_grad():
                for when, edges in snapshots.items():
                    x = features
                    for layer in model.hgt_layers:
                        x = layer(x, relations | edges)
                    heads = model.association_predictor(x["miRNA"], x["disease"]).numpy()
                    assert heads.shape == baseline.shape and np.isfinite(heads).all()
                    if when == epoch:
                        np.testing.assert_array_equal(heads, baseline)

                    def points(triples):
                        m, d, t = np.moveaxis(triples, -1, 0)
                        return heads[m, d, 0] * heads[m, d, channels[t]]

                    pos = points(fold["test"])
                    metrics = {}
                    for pool, draws in zip(POOLS, (native, fold["test_negs"]), strict=True):
                        assert draws.shape == (10, len(pos), 3)
                        rows = []
                        for neg in points(draws):
                            row = rank_metrics(pos, neg, threshold)
                            rows.append({k: row[k] for k in PAPER})
                        metrics[pool] = dict(mean=mean(rows), draws=rows)
                        if when == epoch:
                            for k, v in metrics[pool]["mean"].items():
                                np.testing.assert_allclose(v, stored[pool][k], rtol=0, atol=1e-12)
                    results[when] = dict(heads_sha256=port.array_hash(heads), metrics=metrics)
            return original

        with patch.object(author, "create_hetero_data_optimized", snapshot), patch.object(author, "test_optimized", swap):
            return native_train(author, cfg, batch, *args, **kwargs)

    with patch.object(port, "train", instrument):
        replay = port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                          without_type_smoothing=True, direct_log=True, recount_type_weights=True, select_knn=True,
                          split_seed=42, fit_only_negatives=True, capture_population=True)
    np.testing.assert_array_equal(replay, baseline)
    assert set(results) == {0, 5, epoch}
    write_json(port.OUT / f"native-hgt-graph-swap-fold{index}.json", dict(
        fold=index, checkpoint=epoch, threshold=threshold, split_sha256=contract["split_sha256"],
        positives=len(fold["test"]), native_draw_ids_sha256=port.array_hash(native),
        r4_draw_ids_sha256=port.array_hash(fold["test_negs"]), graph_epochs=results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=(0, 3), required=True)
    measure(parser.parse_args().fold)
