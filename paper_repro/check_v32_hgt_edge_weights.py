"""Separate stored similarity edge attributes from HGT topology on the locked v3.2 run."""
import argparse
from unittest.mock import patch

import numpy as np
import torch
from torch_geometric.nn import HGTConv

import check_v32_native_triplet as port
from check_v32_knn_training import AugmentedKNN
from check_v32_negative_population import paths
from research_score import digest, read_json, write_json


AXES = ("miRNA", "disease")


def probe(index):
    archive, population_path = paths(index)
    control = read_json(archive.with_suffix(".json"))
    ref = read_json(port.OUT / "native-fit-only-negative-population.json")["folds"][index]
    assert digest(archive) == control["scores_sha256"] == ref["source_sha256"]
    assert digest(population_path) == ref["population_sha256"]
    epoch = control["best_epoch"]
    baseline = np.load(population_path, mmap_mode="r")
    builds, frozen = [], {}
    native_train = port.train

    def instrument(author, cfg, batch, *args, **kwargs):
        builder, test = author.create_hetero_data_optimized, author.test_optimized

        def zero_attributes(items, *reconstructed):
            graph = builder(items, *reconstructed)
            matrices = reconstructed if reconstructed else (items[1], items[0])
            record = {}
            for axis, matrix in zip(AXES, matrices, strict=True):
                edges = graph[axis, "similar", axis]
                mask = matrix > .5
                mask.fill_diagonal_(False)
                torch.testing.assert_close(edges.edge_index.T, mask.nonzero(), rtol=0, atol=0)
                original = edges.edge_attr.flatten().detach()
                assert torch.equal(original, matrix[mask])
                record[axis] = dict(edges=len(original), possible=matrix.numel() - len(matrix),
                                    edge_index_sha256=port.array_hash(edges.edge_index),
                                    original_attribute_sha256=port.array_hash(original))
                edges.edge_attr = torch.zeros_like(edges.edge_attr)
                assert torch.count_nonzero(edges.edge_attr) == 0
            builds.append(record)
            return graph

        def frozen_test(model, data, *xs):
            if 5 * (len(builds) - 1) != epoch or frozen:
                return test(model, data, *xs)
            features = {}

            def observe(_, args):
                x, indices = args
                assert set(indices) == set(xs[-1].edge_types)
                features.update({k: v.detach().clone() for k, v in x.items()})

            with model.hgt_layers[0].register_forward_pre_hook(observe):
                result = test(model, data, *xs)
            assert len(model.hgt_layers) == 2 and all(isinstance(layer.hgt, HGTConv) for layer in model.hgt_layers)
            assert set(features) == set(AXES) and not model.training
            graph = xs[-1]
            edges = model._get_edge_index_dict_device_safe(graph, torch.device("cpu"))
            with torch.no_grad():
                for label, removed in (("unchanged", ()), ("remove_mirna", AXES[:1]),
                                       ("remove_disease", AXES[1:]), ("remove_both", AXES)):
                    indices = dict(edges)
                    for axis in removed:
                        key = (axis, "similar", axis)
                        indices[key] = edges[key][:, :0]
                    x = features
                    layers = []
                    for layer in model.hgt_layers:
                        x = layer(x, indices)
                        layers.append({k: port.array_hash(v) for k, v in x.items()})
                    heads = model.association_predictor(x["miRNA"], x["disease"]).numpy()
                    assert heads.shape == baseline.shape and np.isfinite(heads).all()
                    delta = np.abs(heads - baseline)
                    if not removed:
                        np.testing.assert_array_equal(heads, baseline)
                    frozen[label] = dict(layer_output_sha256=layers, changed_scores=int(np.count_nonzero(delta)),
                                         max_abs_change=float(delta.max()), mean_abs_change=float(delta.mean()))
            return result

        with patch.object(author, "create_hetero_data_optimized", zero_attributes), patch.object(author, "test_optimized", frozen_test):
            captures, audit = native_train(author, cfg, batch, *args, **kwargs)
        assert audit["graph_epochs"] == list(range(0, epoch + 1, 5))
        for e, value in audit["validation_aupr"].items():
            assert control["validation_aupr"][str(e)] == value
        return captures, audit

    with patch.object(port, "train", instrument):
        replay = port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                          without_type_smoothing=True, direct_log=True, recount_type_weights=True,
                          select_knn=True, split_seed=42, fit_only_negatives=True, capture_population=True)
    np.testing.assert_array_equal(replay, baseline)
    assert port.array_hash(replay) == port.array_hash(baseline)
    assert len(builds) == epoch // 5 + 1 and frozen["remove_both"]["changed_scores"] > 0
    write_json(port.OUT / f"native-hgt-edge-weights-fold{index}.json",
               dict(fold=index, epoch=epoch, split_sha256=ref["split_sha256"], archive_sha256=digest(archive),
                    source_code_sha256=control["code_sha256"], population_file_sha256=ref["population_sha256"],
                    replay_tensor_sha256=port.array_hash(replay), shape=list(replay.shape),
                    graph_builds=[dict(epoch=5*i, **r) for i, r in enumerate(builds)], frozen_topology=frozen))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fold", choices=range(5), type=int, required=True)
    probe(cli.parse_args().fold)
