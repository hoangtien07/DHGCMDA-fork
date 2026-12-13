"""Trace threshold crossings against the initial and previous HGT similarity graphs."""
import argparse
from unittest.mock import patch

import numpy as np

import check_v32_native_triplet as port
from check_v32_hgt_edge_weights import AXES
from check_v32_knn_training import AugmentedKNN
from research_score import read_json, write_json


def compare_edges(current, previous):
    kept = int(np.count_nonzero(current & previous))
    added = int(current.sum()) - kept
    removed = int(previous.sum()) - kept
    return dict(kept=kept, added=added, removed=removed, jaccard=kept / (kept + added + removed))


def trace(index):
    reference = read_json(port.OUT / f"native-hgt-edge-weights-fold{index}.json")
    history, initial, previous = [], {}, {}
    native_train = port.train

    def instrument(author, cfg, batch, *args, **kwargs):
        build = author.create_hetero_data_optimized

        def record(items, *reconstructed):
            graph = build(items, *reconstructed)
            expected = reference["graph_builds"][len(history)]
            row = dict(epoch=expected["epoch"])
            for axis, source in zip(AXES, reconstructed or (items[1], items[0]), strict=True):
                relation = graph[axis, "similar", axis]
                assert port.array_hash(relation.edge_index) == expected[axis]["edge_index_sha256"]
                matrix = source.detach().cpu().numpy()
                off_diagonal = ~np.eye(len(matrix), dtype=bool)
                values = matrix[off_diagonal]
                assert np.isfinite(values).all()
                mask = values > 0.5
                np.testing.assert_array_equal(relation.edge_index.T.cpu().numpy(),
                                              np.argwhere((matrix > 0.5) & off_diagonal))
                if not history:
                    initial[axis] = mask.copy()
                stats = dict(edges=int(mask.sum()), possible=mask.size,
                             q10_median_q90=np.quantile(values, [.1, .5, .9]).tolist(),
                             within_001_of_threshold=int(np.count_nonzero(np.abs(values.astype(float) - .5) <= .01)),
                             vs_initial=compare_edges(mask, initial[axis]))
                if history:
                    stats["vs_previous"] = compare_edges(mask, previous[axis])
                previous[axis] = mask
                row[axis] = stats
            history.append(row)
            return graph

        with patch.object(author, "create_hetero_data_optimized", record):
            return native_train(author, cfg, batch, *args, **kwargs)

    with patch.object(port, "train", instrument):
        scores = port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(),
                          without_type_smoothing=True, direct_log=True, recount_type_weights=True,
                          select_knn=True, split_seed=42, fit_only_negatives=True, capture_population=True)
    assert [r["epoch"] for r in history] == list(range(0, reference["epoch"] + 1, 5))
    assert port.array_hash(scores) == reference["replay_tensor_sha256"]
    write_json(port.OUT / f"native-hgt-edge-turnover-fold{index}.json",
               dict(fold=index, split_sha256=reference["split_sha256"], score_sha256=port.array_hash(scores),
                    unit="Directed off-diagonal node pair", graph_builds=history))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fold", type=int, required=True, choices=(0, 3))
    trace(cli.parse_args().fold)
