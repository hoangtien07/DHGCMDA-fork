"""Decompose the frozen K* type logits into node main effects and a pair interaction."""
import json
import sys

from check_v20_view_routing import HERE, KEYS, write_json
from check_v32_target_neighbors import TARGET, matched_scores
from prepare_v32 import DATASET, RELEASE_TYPES, SOURCE_TYPES, sha
from score_v32_head_optimizer import OUT, score_paths
import numpy as np
import torch
from scipy.special import softmax


def within_disease_changes(ids, focal, others, additive, full):
    changes = []
    compared = 0
    for i in np.flatnonzero(focal):
        other = others & (ids[:, 1] == ids[i, 1])
        if not other.any() or not np.any(others & (ids[:, 0] == ids[i, 0])):
            continue
        before = np.sign(additive[i] - additive[other])
        after = np.sign(full[i] - full[other])
        change = (after - before) / 2
        changes.append((change.clip(min=0).mean(), (-change).clip(min=0).mean()))
        compared += len(change)
    gain, loss = np.mean(changes, axis=0)
    return dict(focal_ids=len(changes), comparisons=compared, gain=gain, loss=loss)


def read_fold(number):
    import main_experiments_hetero1 as author
    model, fold, inputs, graph = torch.load(HERE / f"runs/type-graph/fold{number}-A.pt",
                                           map_location="cpu", weights_only=False)
    model.eval()
    decoder = model.association_predictor
    projections = {}
    def capture(name):
        def record(module, args, output):
            assert name not in projections
            projections[name] = output.detach()
        return record
    with decoder.mi_projector.register_forward_hook(capture("mi")), decoder.dis_projector.register_forward_hook(capture("dis")):
        outputs = author.test_optimized(model, fold, *inputs, graph)
    with np.load(score_paths(number)["8-AdamW"][0]) as ref:
        for k, value in zip(KEYS, (*fold[3], *outputs), strict=True):
            np.testing.assert_array_equal(ref[k], value)
    mi, dis = projections["mi"], projections["dis"]
    assert (mi.shape, dis.shape) == ((411, 128), (271, 128))
    temp = decoder.temperature.detach().clamp(0.5, 5)
    logits = torch.stack([(mi * r) @ dis.T for r in decoder.type_relations.detach()], dim=2) / temp
    ids = tuple(fold[3][0].T)
    np.testing.assert_array_equal(torch.softmax(logits, 2)[ids], outputs[2][:, 1:])
    return (fold, outputs[0].numpy(), outputs[2][:, 1:].numpy(), mi.double().numpy(), dis.double().numpy(),
            decoder.type_relations.detach().double().numpy() / float(temp))


def analyze():
    file = HERE.parent / DATASET / "Y_multilabel.npy"
    manifest = json.loads((HERE / "data/manifest.json").read_bytes())
    assert sha(file) == manifest["data"]["source_sha256"][file.name]
    tensor = np.load(file)[..., [SOURCE_TYPES.index(t) for t in RELEASE_TYPES]]
    previous = json.loads((OUT / "target-neighbors.json").read_bytes())["folds"]
    rows = []
    for number in range(1, 6):
        fold, y, native, mi, dis, rel = read_fold(number)
        ids, fit = fold[3][0].numpy(), fold[2][0].numpy()
        m, d = ids.T
        labels = tensor[m, d]
        np.testing.assert_array_equal(y, (labels * np.arange(1, 6)).max(1))
        single = labels.sum(1) == 1
        focal, others = single & (y == TARGET+1), single & (y != TARGET+1)
        raw = (mi[m] * dis[d]) @ rel.T
        np.testing.assert_allclose(softmax(raw, axis=1), native, rtol=0, atol=3e-6)
        def summarize(probs):
            pred = probs.argmax(1) + 1
            matched = matched_scores(focal, others, ids, probs[:, TARGET], y)
            return dict(matched=matched, target_hits=int(((pred == TARGET+1) & (y == TARGET+1)).sum()),
                        macro_recall=float(np.mean([(pred[y==c] == c).mean() for c in range(1,6)])),
                        changed_top1=int((pred != native.argmax(1)+1).sum()))
        full = summarize(native)
        assert full["matched"] == previous[number-1]["arms"]["8-AdamW"]["matched"]
        row = dict(fold=number, full=full, target_support=int((y == TARGET+1).sum()))
        for reference in ("uniform_nodes", "fit_endpoint_frequency"):
            wm, wd = np.ones(len(mi)), np.ones(len(dis))
            if reference == "fit_endpoint_frequency":
                wm = np.bincount(fit[:,0], minlength=len(mi))
                wd = np.bincount(fit[:,1], minlength=len(dis))
            wm, wd = wm / wm.sum(), wd / wd.sum()
            mean_m, mean_d = wm @ mi, wd @ dis
            bias = (mean_m * mean_d) @ rel.T
            m_effect = ((mi-mean_m) * mean_d) @ rel.T
            d_effect = ((dis-mean_d) * mean_m) @ rel.T
            additive = bias + m_effect[m] + d_effect[d]
            pair = ((mi[m]-mean_m) * (dis[d]-mean_d)) @ rel.T
            np.testing.assert_allclose(additive + pair, raw, rtol=0, atol=1e-11)
            # Independent check by taking row and column means of the entire logit grid.
            for channel, r in enumerate(rel):
                grid = (mi * r) @ dis.T
                direct = (grid @ wd)[m] + (wm @ grid)[d] - wm @ grid @ wd
                np.testing.assert_allclose(direct, additive[:, channel], rtol=0, atol=1e-11)
            arms = {name:summarize(softmax(logits, axis=1)) for name, logits in (
                ("mirna", bias + m_effect[m]), ("disease", bias + d_effect[d]), ("additive", additive))}
            add_probs = softmax(additive, axis=1)
            add_pred, full_pred = add_probs.argmax(1)+1, native.argmax(1)+1
            arms["gained_by_type"] = np.bincount(y[(full_pred==y) & (add_pred!=y)].astype(int), minlength=6)[1:].tolist()
            arms["lost_by_type"] = np.bincount(y[(full_pred!=y) & (add_pred==y)].astype(int), minlength=6)[1:].tolist()
            changes = within_disease_changes(ids, focal, others, add_probs[:, TARGET], native[:, TARGET])
            delta = full["matched"]["mean_win_probability"][2] - arms["additive"]["matched"]["mean_win_probability"][2]
            np.testing.assert_allclose(changes["gain"]-changes["loss"], delta, rtol=0, atol=1e-14)
            assert changes["focal_ids"] == full["matched"]["eligible"]
            assert changes["comparisons"] == full["matched"]["comparison_counts"][2]
            arms["within_disease_changes"] = changes
            assert arms["mirna"]["matched"]["mean_win_probability"][1] == 0.5
            assert arms["disease"]["matched"]["mean_win_probability"][2] == 0.5
            row[reference] = arms
        rows.append(row)
    return dict(type_order=RELEASE_TYPES, folds=rows)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE / "v32_release"))
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    write_json(OUT / "decoder-terms.json", analyze())
