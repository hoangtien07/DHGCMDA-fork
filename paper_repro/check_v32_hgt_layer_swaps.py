"""Vary association neighbors independently in the two frozen K* HGT layers."""
from contextlib import ExitStack
import json
import sys

from check_hgt_neighbors import FORWARD, REVERSE, SEEDS, swap_neighbors
from check_v20_view_routing import HERE, KEYS, digest, write_json
from check_v32_target_neighbors import TARGET, matched_scores
from prepare_v32 import DATASET, RELEASE_TYPES, SOURCE_TYPES, sha
from score_type_graph import metrics
from score_v32_head_optimizer import score_paths
import numpy as np
import torch

OUT = HERE / "evidence/type-graph"


def reroute(edges, relations=(FORWARD, REVERSE)):
    def hook(layer, args):
        features, original = args
        target = dict(original)
        for relation in relations:
            target[relation] = edges[relation].edge_index
        return features, target
    return hook


def run():
    import main_experiments_hetero1 as author
    from torch_geometric.nn import HGTConv

    path = HERE.parent / DATASET / "Y_multilabel.npy"
    assert sha(path) == json.loads((HERE / "data/manifest.json").read_bytes())["data"]["source_sha256"][path.name]
    labels = np.load(path)[..., [SOURCE_TYPES.index(t) for t in RELEASE_TYPES]]
    controls = json.loads((OUT / "v32-degree-swaps.json").read_bytes())["folds"]
    old_matched = json.loads((HERE / "evidence/v32-optimizer/target-neighbors.json").read_bytes())["folds"]
    rows, arrays = [], {}
    seen = set()
    for number, ref in enumerate(controls, 1):
        model, fold, inputs, graph = torch.load(HERE / f"runs/type-graph/fold{number}-A.pt",
                                                weights_only=False, map_location="cpu")
        layers = [layer.hgt for layer in model.hgt_layers]
        assert len(layers) == 2 and all(isinstance(layer, HGTConv) and layer.heads == 8 for layer in layers)
        def infer(g):
            return tuple(x.numpy() for x in author.test_optimized(model, fold, *inputs, g))

        vectors = []
        def capture_vectors(module, args):
            vectors.append(tuple(v.detach().clone() for v in args))

        with model.association_predictor.register_forward_pre_hook(capture_vectors):
            truth, negative, original, original_neg = infer(graph)
        base_vectors, = vectors
        ids = fold[3][0].numpy()
        pairs = set(map(tuple, ids.tolist()))
        assert len(pairs) == len(ids) == 1571 and seen.isdisjoint(pairs)
        seen.update(pairs)
        with np.load(score_paths(number)["8-AdamW"][0]) as archived:
            for key, value in zip(KEYS, (*fold[3], truth, negative, original, original_neg), strict=True):
                np.testing.assert_array_equal(value, archived[key])
        known = labels[tuple(ids.T)]
        np.testing.assert_array_equal((known * np.arange(1, 6)).max(1), truth)
        single = known.sum(1) == 1
        target = truth == TARGET + 1
        base_top = original[:, 1:].argmax(1) + 1
        arrays[f"fold{number}_ids"] = ids
        arrays[f"fold{number}_truth"] = truth

        def summarize(pos, key):
            top = 1 + pos[:, 1:].argmax(1)
            stat = metrics(truth, pos)
            match = matched_scores(single & target, single & ~target, ids, pos[:, TARGET+1], truth)
            arrays[key+"_top"] = top.astype(np.int8)
            arrays[key+"_target"] = pos[:, TARGET+1]
            return dict(macro_recall=stat["recall"], target_hits=stat["tp"][TARGET], tp=stat["tp"],
                        support=stat["support"], changed_top1=int((top != base_top).sum()),
                        within_disease=match["mean_win_probability"][2], eligible=match["eligible"],
                        comparisons=match["comparison_counts"][2], pos_sha256=digest(pos))

        base = summarize(original, f"fold{number}_original")
        assert base["macro_recall"] == ref["original"]["recall"]
        assert base["within_disease"] == old_matched[number-1]["arms"]["8-AdamW"]["matched"]["mean_win_probability"][2]
        runs = []
        for seed, old in zip(SEEDS, ref["swaps"], strict=True):
            changed, _, swap = swap_neighbors(graph, fold[4], seed)
            assert all(old[k] == v for k, v in swap.items())
            row = dict(seed=seed)
            for name, mask in (("first", (True, False)), ("second", (False, True)), ("both", (True, True))):
                with ExitStack() as context:
                    for layer, replace in zip(layers, mask, strict=True):
                        if replace:
                            context.enter_context(layer.register_forward_pre_hook(reroute(changed)))
                    y, n, pos, neg = infer(graph)
                np.testing.assert_array_equal(y, truth)
                np.testing.assert_array_equal(n, negative)
                if name == "both":
                    assert digest(pos) == old["score_pos_sha256"] and digest(neg) == old["score_neg_sha256"]
                else:
                    # Reverse construction: start from the swapped graph, restore the other layer.
                    with layers[mask.index(False)].register_forward_pre_hook(reroute(graph)):
                        _, _, check_pos, check_neg = infer(changed)
                    np.testing.assert_array_equal(pos, check_pos)
                    np.testing.assert_array_equal(neg, check_neg)
                row[name] = summarize(pos, f"fold{number}_{seed}_{name}")
            # The final HGT layer has separate destinations; changing one incoming relation
            # must keep the opposite endpoint's decoder input identical.
            branch_vectors = []
            for relation, name, fixed in ((FORWARD, "to_disease", 0), (REVERSE, "to_mirna", 1)):
                vectors.clear()
                with layers[1].register_forward_pre_hook(reroute(changed, (relation,))), model.association_predictor.register_forward_pre_hook(capture_vectors):
                    _, _, pos, _ = infer(graph)
                endpoints, = vectors
                assert torch.equal(endpoints[fixed], base_vectors[fixed])
                assert not torch.equal(endpoints[1-fixed], base_vectors[1-fixed])
                branch_vectors.append(endpoints[1-fixed])
                row[name] = summarize(pos, f"fold{number}_{seed}_{name}")
            with torch.no_grad():
                # Recombine the two independently perturbed endpoints and reproduce the
                # entire positive score tensor obtained by changing both directions.
                combined = model.association_predictor(branch_vectors[1], branch_vectors[0])
                assert digest(combined[tuple(fold[3][0].T)]) == row["second"]["pos_sha256"]
            runs.append(row)
        rows.append(dict(fold=number, original=base, swaps=runs))
    assert len(rows) == 5 and len(seen) == 7855
    np.savez_compressed(OUT / "v32-layer-swaps.npz", **arrays)
    write_json(OUT / "v32-layer-swaps.json", dict(training_seed=1234, folds=rows))


if __name__ == "__main__":
    sys.path.insert(0, str(HERE / "v32_release"))
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    run()
