"""Score the graph interventions by ID, retaining the original scalar targets."""
import argparse
import json
import sys

from probe_type_graph import CACHE, HERE, OUT, edit_matrix, recode
from check_v20_view_routing import archive_fold, digest, write_json
from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES
import numpy as np
import torch


def metrics(y, scores):
    y = np.asarray(y, dtype=int)
    scores = np.asarray(scores)
    assert np.isfinite(scores).all()
    n = scores.shape[1] - 1
    pred = scores[:, 1:].argmax(1) + 1
    cm = np.zeros((n, n), dtype=int)
    np.add.at(cm, (y - 1, pred - 1), 1)
    hit, support = cm.diagonal(), cm.sum(1)
    present = support > 0
    p, r = hit.sum() / len(y), (hit[present] / support[present]).mean()
    return dict(n=len(y), support=support.tolist(), tp=hit.tolist(), confusion=cm.tolist(),
                recall_by_class=[a/b if b else None for a,b in zip(hit,support)],
                precision=p, recall=r, f1=2*p*r/(p+r) if p+r else 0.)


def inference(version, number):
    v20 = version == "v20"
    sys.path.insert(0, str(HERE / ("release" if v20 else "v32_release")))
    import main_experiments_hetero1 as author
    from check_c1_pair_mask import verify_graph

    path = HERE / f"runs/cpu/c1-cpu/fold{number}-final-eval.pt" if v20 else CACHE / f"fold{number}-A.pt"
    model, fold, native, graph = torch.load(path, weights_only=False, map_location="cpu")
    model.eval()
    ids = fold[3][0]
    matrix = fold[4]
    def compute(mat):
        features = [torch.cat((mat, fold[9]),1), torch.cat((mat, fold[1]),1),
                    torch.cat((mat.T, fold[8]),1), torch.cat((mat.T, fold[0]),1)]
        incidence = [author.hypergraph_construct_KNN.construct_H_with_KNN(v.numpy(), [13], False) for v in features]
        prop = [author.constructHW_knn(v.numpy(), [13], False) for v in features]
        inputs = [features[0], features[2], *prop]
        modified = graph.clone()
        for src, dst in (("miRNA","disease"), ("disease","miRNA")):
            edge = modified[src, "associates", dst]
            i, j = edge.edge_index if src == "miRNA" else edge.edge_index.flip(0)
            keep = mat[i,j] > 0
            edge.edge_attr = mat[i[keep], j[keep]][:, None]
            edge.edge_index = edge.edge_index[:, keep]
        verify_graph(modified, mat)
        y, _, pos, neg = author.test_optimized(model, fold, *inputs, modified)
        return inputs, [np.asarray(h) for h in incidence], y.numpy(), pos.numpy(), neg.numpy()

    inputs, h0, y, orig, neg = compute(matrix)
    assert all(torch.equal(x, z) for x,z in zip(inputs, native, strict=True))
    src = archive_fold(number) if v20 else np.load(HERE / f"evidence/cpu-plan/v32-K_star-1234-cpu/fold_{number}.npz")
    with src as ref:
        for a, k in zip((ids, y, orig, neg), ("test_pos","truth_pos","score_pos","score_neg"), strict=True):
            np.testing.assert_array_equal(a, ref[k])
    variants = [("recode", 0)]
    if not v20:
        variants += [("C", 0)] + [("B", s) for s in range(1234, 1254)]
    result = {"A": metrics(y, orig)}
    if v20 and number == 1 and (OUT / "v20-fold1-recode.npz").exists():
        fit = fold[2][0]
        fit_fold = (*fold[:3], (fit, fold[3][1][:0]), *fold[4:])
        fit_y, _, fit_scores, _ = author.test_optimized(model, fit_fold, *native, graph)
        result["A_fit"] = metrics(fit_y, fit_scores)
        with np.load(OUT / "v20-fold1-recode.npz") as trained:
            for key, expected in (("test_ids", ids), ("test_y", y), ("fit_ids", fit), ("fit_y", fit_y)):
                np.testing.assert_array_equal(trained[key], expected)
            result["recode_trained"] = {"fit":metrics(fit_y,trained["fit_scores"]), "test":metrics(y,trained["test_scores"]),
                "changed":int(np.sum(orig[:,1:].argmax(1) != trained["test_scores"][:,1:].argmax(1)))}
    for variant, seed in variants:
        mat = recode(matrix) if variant == "recode" else edit_matrix(matrix, ids, variant, seed)
        if variant == "recode":
            assert torch.equal(matrix > 0, mat > 0)
        _, hs, alt_y, scores, _ = compute(mat)
        np.testing.assert_array_equal(alt_y, y)
        result[f"{variant}-{seed}"] = dict(metrics=metrics(y, scores), changed=int(np.sum(orig[:,1:].argmax(1) != scores[:,1:].argmax(1))),
             changed_matrix_cells=int((mat != matrix).sum()),
             changed_hyperedges=[int(np.any(a != b, axis=0).sum()) for a,b in zip(h0, hs)],
             changed_memberships=[int(np.sum(a != b)) for a,b in zip(h0, hs)])
    # A display-only renaming keeps the archived source codes, graph and scores.
    np.testing.assert_array_equal(compute(matrix)[3], orig)
    write_json(OUT / f"{version}-inference-{number}.json", result)


def summarize(number):
    from v32_runs import top1_five_types
    tensor = np.load(HERE.parent / "v3.2_spld_paper/Y_multilabel.npy")
    labels = tensor[..., [SOURCE_TYPES.index(kind) for kind in RELEASE_TYPES]]
    result = {}
    baseline = json.loads((OUT / f"fold{number}-A.json").read_bytes())
    with np.load(OUT / f"fold{number}-A.npz") as ref:
        for arm in ("A", "B", "C", "recode"):
            path = OUT / f"fold{number}-{arm}.npz"
            if not path.exists():
                continue
            meta = json.loads(path.with_suffix(".json").read_bytes())
            for key in ("initial_state", "torch_rng", "fold_inputs", "input_manifest", "optimizer_steps"):
                assert meta[key] == baseline[key]
            assert meta["optimizer_steps"] == 650
            with np.load(path) as data:
                for key, source in (("test_ids","test_pos"), ("test_scores","score_pos"), ("test_y","truth_pos")):
                    assert digest(data[key]) == meta["arrays"][source]["sha256"]
                assert digest(data["fit_ids"]) == meta["fold_inputs"][2][0]
                row = {}
                for subset in ("fit", "test"):
                    ids, y, scores = (data[f"{subset}_{k}"] for k in ("ids", "y", "scores"))
                    for k in ("ids", "y"):
                        np.testing.assert_array_equal(data[f"{subset}_{k}"], ref[f"{subset}_{k}"])
                    yy = labels[tuple(ids.T)]
                    target = (yy * np.arange(1,6)).max(axis=1)
                    np.testing.assert_array_equal(target, y)
                    for name, mask in (("all", y > 0), ("single", yy.sum(1) == 1), ("multi", yy.sum(1) > 1)):
                        m = metrics(y[mask], scores[mask])
                        expected = top1_five_types(y[mask], scores[mask])
                        np.testing.assert_allclose([m[k] for k in ("precision","recall","f1")], list(expected.values()), atol=1e-14, rtol=0)
                        row[f"{subset}_{name}"] = m
                    shared = (np.array(row[f"{subset}_single"]["support"]) > 0) & (np.array(row[f"{subset}_multi"]["support"]) > 0)
                    row[f"{subset}_shared_classes"] = (np.flatnonzero(shared) + 1).tolist()
                    for name in ("single", "multi"):
                        m = row[f"{subset}_{name}"]
                        m["recall_shared_classes"] = float(np.mean(np.array(m["tp"])[shared] / np.array(m["support"])[shared]))
                    old = ref[f"{subset}_scores"][:,1:].argmax(1)+1
                    new = scores[:,1:].argmax(1)+1
                    row[f"{subset}_vs_A"] = dict(changed=int((old!=new).sum()),
                        gained=int(((old!=y)&(new==y)).sum()), lost=int(((old==y)&(new!=y)).sum()))
                result[arm] = row
    write_json(OUT / f"v32-fit-test-{number}.json", result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("v20", "v32", "summary"))
    p.add_argument("--fold", type=int, default=1)
    args = p.parse_args()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    if args.action == "summary":
        summarize(args.fold)
    else:
        inference(args.action, args.fold)
