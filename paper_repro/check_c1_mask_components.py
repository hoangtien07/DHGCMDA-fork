"""Cross test-pair masking of node features, hypergraphs and HGT edges at fixed C1 weights."""
from itertools import product
import sys

from check_c1_pair_mask import HERE, KEYS, OUT, RUN, archive_fold, masked_inputs, write_json
import numpy as np
import torch


def run():
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    sys.path.insert(0, str(HERE / "release"))
    from main_experiments_hetero1 import test_optimized

    rows, arrays, unique_ids = [], {}, set()
    for number in range(1, 6):
        path = RUN / f"fold{number}-final-eval.pt"
        model, fold, original, graph = torch.load(path, map_location="cpu", weights_only=False)
        masked, rebuilt, trimmed = masked_inputs(fold, original, graph)
        ids = fold[3][0].numpy()
        pairs = set(map(tuple, ids))
        assert len(pairs) == 268 and pairs.isdisjoint(unique_ids)
        unique_ids.update(pairs)
        arrays[f"fold{number}_ids"] = ids
        row = {}
        with archive_fold(number) as ref, np.load(OUT / f"fold-{number}-B.npz") as previous:
            for key, value in zip(KEYS[:2], fold[3], strict=True):
                np.testing.assert_array_equal(ref[key], value)
                np.testing.assert_array_equal(previous[key], value)
            truth = ref["truth_pos"].astype(int)
            for features, hypergraphs, edges in product(range(2), repeat=3):
                key = f"{features}{hypergraphs}{edges}"
                node = rebuilt[:2] if features else original[:2]
                hyper = rebuilt[2:] if hypergraphs else original[2:]
                hgt = trimmed if edges else graph
                outputs = test_optimized(model, masked, *node, *hyper, hgt)
                for name, value in zip(KEYS[2:], outputs, strict=True):
                    assert torch.isfinite(value).all()
                    if key == "000" or name.startswith("truth"):
                        np.testing.assert_array_equal(ref[name], value)
                    if key == "111" or name.startswith("truth"):
                        np.testing.assert_array_equal(previous[name], value)
                scores = outputs[2].numpy()
                pred = scores[:, 1:].argmax(1) + 1
                base = ref["score_pos"][:, 1:].argmax(1) + 1
                cm = np.zeros((4, 4), dtype=int)
                np.add.at(cm, (truth - 1, pred - 1), 1)
                assert cm.sum() == len(ids) and min(cm.sum(1)) > 0
                p, r = np.mean(truth == pred), np.mean(cm.diagonal() / cm.sum(1))
                row[key] = dict(precision=p, recall=r, f1=2*p*r/(p+r), confusion=cm.tolist(),
                                changed=int((base != pred).sum()),
                                gained=int(((base != truth) & (pred == truth)).sum()),
                                lost=int(((base == truth) & (pred != truth)).sum()))
                arrays[f"fold{number}_{key}"] = scores
            replay = test_optimized(model, fold, *original, graph)
            for name, value in zip(KEYS[2:], replay, strict=True):
                np.testing.assert_array_equal(ref[name], value)
        rows.append(row)

    means = {arm: {metric: np.mean([row[arm][metric] for row in rows])
                   for metric in ("precision", "recall", "f1")} for arm in rows[0]}
    contrasts = []
    for row in rows:
        a, h, g, b = (row[arm]["recall"] for arm in ("000", "110", "001", "111"))
        contrasts.append(dict(hgcn_only=h-a, hgt_only=g-a, hgt_after_hgcn=b-h,
                              hgcn_after_hgt=b-g, interaction=b-h-g+a, total=b-a))
    np.savez_compressed(OUT / "component-scores.npz", **arrays)
    write_json(OUT / "components.json", dict(mask_bits=["node_features", "four_hypergraphs", "HGT_pair_edges"],
               unique_ids=len(unique_ids), mean=means, folds=rows, recall_contrasts=contrasts))


if __name__ == "__main__":
    run()
