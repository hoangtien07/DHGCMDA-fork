"""Test association-neighbor identities at fixed per-type degrees in frozen C1/K*."""
import argparse
import sys

from check_v20_view_routing import HERE, KEYS, archive_fold, digest, write_json
from score_type_graph import metrics
import numpy as np
import torch

FORWARD = ("miRNA", "associates", "disease")
REVERSE = ("disease", "associates", "miRNA")
SEEDS = (1234, 1235, 1236)


def swap_neighbors(graph, matrix, seed):
    src, dst = graph[FORWARD].edge_index.numpy().copy()
    labels = graph[FORWARD].edge_attr[:, 0].numpy()
    np.testing.assert_array_equal(matrix[src, dst], labels)
    np.testing.assert_array_equal(graph[REVERSE].edge_index.flip(0), [src, dst])
    np.testing.assert_array_equal(graph[REVERSE].edge_attr[:, 0], labels)
    original = set(zip(src.tolist(), dst.tolist()))
    edges = original.copy()
    assert len(edges) == len(src) == matrix.count_nonzero().item()
    rng = np.random.default_rng(seed)
    accepted = 0
    for label in np.unique(labels):
        group = np.flatnonzero(labels == label)
        before = dst[group].copy()
        for a, b in rng.choice(group, size=(10 * len(group), 2)):
            left, right = (src[a], dst[b]), (src[b], dst[a])
            if left in edges or right in edges:
                continue
            edges.remove((src[a], dst[a]))
            edges.remove((src[b], dst[b]))
            edges.update((left, right))
            dst[a], dst[b] = dst[b], dst[a]
            accepted += 1
        np.testing.assert_array_equal(np.sort(before), np.sort(dst[group]))
    changed = graph.clone()
    index = torch.from_numpy(np.stack((src, dst)))
    changed[FORWARD].edge_index = index
    changed[REVERSE].edge_index = index.flip(0)
    assert len(edges) == len(original) and edges == set(zip(src, dst)) and edges != original
    return changed, edges, dict(seed=seed, accepted=accepted, edges=len(edges),
                                replaced=len(original - edges), index_sha256=digest(index))


def evaluate(version):
    v20 = version == "v20"
    sys.path.insert(0, str(HERE / ("release" if v20 else "v32_release")))
    import main_experiments_hetero1 as author
    from torch_geometric.nn import HGTConv

    rows = []
    seen = set()
    for number in range(1, 6):
        path = (HERE / f"runs/cpu/c1-cpu/fold{number}-final-eval.pt" if v20 else
                HERE / f"runs/type-graph/fold{number}-A.pt")
        model, fold, inputs, graph = torch.load(path, weights_only=False, map_location="cpu")
        layers = [layer.hgt for layer in model.hgt_layers]
        assert layers and all(isinstance(layer, HGTConv) for layer in layers)
        def score(g):
            return tuple(t.numpy() for t in author.test_optimized(model, fold, *inputs, g))

        truth, negative, base, base_neg = score(graph)
        saved = archive_fold(number) if v20 else np.load(
            HERE / f"evidence/cpu-plan/v32-K_star-1234-cpu/fold_{number}.npz")
        with saved as ref:
            for key, actual in zip(KEYS, (*fold[3], truth, negative, base, base_neg), strict=True):
                np.testing.assert_array_equal(ref[key], actual)
        ids = list(map(tuple, fold[3][0].tolist()))
        assert not seen.intersection(ids) and len(set(ids)) == len(ids)
        seen.update(ids)
        row = dict(fold=number, heads=[layer.heads for layer in layers],
                   original=metrics(truth, base), swaps=[])
        base_top = base[:, 1:].argmax(1)
        reordered = graph.clone()
        for relation in (FORWARD, REVERSE):
            edge = reordered[relation]
            edge.edge_index = edge.edge_index.flip(1)
            edge.edge_attr = edge.edge_attr.flip(0)
        _, _, reordered_pos, reordered_neg = score(reordered)
        row["order_control"] = dict(
            changed_top1=int((reordered_pos[:, 1:].argmax(1) != base_top).sum()),
            max_score_delta=float(max(np.abs(base - reordered_pos).max(),
                                      np.abs(base_neg - reordered_neg).max())))
        for seed in SEEDS:
            changed, edges, result = swap_neighbors(graph, fold[4], seed)
            y, n, pos, neg = score(changed)
            np.testing.assert_array_equal(y, truth)
            np.testing.assert_array_equal(n, negative)
            assert np.isfinite(neg).all()
            flips = pos[:, 1:].argmax(1) != base_top
            removed = np.array([pair not in edges for pair in ids])
            result.update(metrics=metrics(truth, pos), changed_top1=int(flips.sum()),
                          removed_test_edges=int(removed.sum()),
                          changed_top1_removed=int(flips[removed].sum()),
                          score_pos_sha256=digest(pos), score_neg_sha256=digest(neg))
            row["swaps"].append(result)
        rows.append(row)
    assert len(seen) == (1340 if v20 else 7855)
    out = HERE / f"evidence/type-graph/{version}-degree-swaps.json"
    write_json(out, dict(profile="C1" if v20 else "K*", training_seed=1234,
                         attempts_per_edge=10, unique_test_pairs=len(seen), folds=rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=("v20", "v32"))
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    evaluate(parser.parse_args().version)
