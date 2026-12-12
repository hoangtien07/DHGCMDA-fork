"""Probe alternative KNN readings on a frozen epoch-10 validation checkpoint."""
from copy import deepcopy

import numpy as np
import torch

from check_v32_native_triplet import array_hash, run
from research_score import binary


def incidence(similarity, k=13):
    # One column per center; choose k other nodes, then add the center (paper Eq. 3).
    values = np.array(similarity, dtype=float, copy=True)
    assert np.isfinite(values).all()
    np.fill_diagonal(values, -np.inf)
    order = np.argsort(-values, axis=1, kind="stable")
    centers = np.arange(len(values))
    h = np.eye(len(values), dtype=np.float32)
    h[order[:, :k], centers[:, None]] = 1
    assert np.all(h.sum(0) == k + 1)
    boundary_ties = int((values[centers, order[:, k - 1]] == values[centers, order[:, k]]).sum())
    return h, boundary_ties


def row_cosine(x):
    x = x.astype(float)
    norm = np.linalg.norm(x, axis=1)
    if not np.isfinite(norm).all():
        raise ValueError("Non-finite input in row cosine")
    # Leave an exactly zero row at zero; all of its candidate neighbors tie.
    norm[norm == 0] = 1
    x /= norm[:, None]
    return x @ x.T


def probe(author, model, batch, prefix, graph, reconstructed, rows, kinds, truth, heads):
    kernel = author.hypergraph_construct_KNN
    old_graphs = prefix[2:]
    assert len(old_graphs) == 4
    common = {}
    sources = {}
    for axis, matrix, association, indices, views in (
        ("mirna", reconstructed[0], batch[4], (0, 1), (9, 1)),
        ("disease", reconstructed[1], batch[4].T, (2, 3), (8, 0)),
    ):
        s = matrix.cpu().numpy()
        assert s.shape == (len(association), len(association))
        np.testing.assert_allclose(s, s.T, atol=1e-6, rtol=0)
        old_h = []
        for idx, view in zip(indices, views, strict=True):
            x = torch.cat((association, batch[view]), dim=1).numpy()
            h = kernel.construct_H_with_KNN(x, [13], False)
            assert np.all(h.sum(0) == 13)
            torch.testing.assert_close(kernel._generate_G_from_H(h), old_graphs[idx], rtol=0, atol=0)
            old_h.append(h)
        modes = {"direct_similarity": s, "cosine_of_rows": row_cosine(s),
                 "cosine_augmented": row_cosine(np.column_stack((association.numpy(), s)))}
        members, ties = {}, {}
        for mode, sim in modes.items():
            members[mode], ties[mode] = incidence(sim)
            common.setdefault(mode, []).append(kernel._generate_G_from_H(members[mode]))
        overlap = {}
        for a, h in members.items():
            overlap[a] = {}
            for b, other in members.items():
                # Exclude self in both sets. Report shared neighbors per center out of 13.
                shared = (h * other).sum(0) - 1
                overlap[a][b] = dict(mean_shared=float(shared.mean()), identical_centers=int((shared == 13).sum()))
        sources[axis] = dict(nodes=len(s), reconstructed_sha256=array_hash(s), cutoff_ties=ties,
                             old_incidence_sha256=list(map(array_hash, old_h)),
                             new_incidence_sha256={m: array_hash(h) for m, h in members.items()}, overlap=overlap)

    ref = heads[rows, 0] * heads[rows, 1 + kinds]
    def evaluate(graphs):
        with torch.random.fork_rng(devices=[]):
            result = author.test_optimized(deepcopy(model), batch, *prefix[:2], *graphs, graph.clone().detach())
        values = result[2].numpy()[rows]
        joint = values[:, 0] * values[np.arange(len(rows)), 1 + kinds]
        return joint

    np.testing.assert_array_equal(evaluate(old_graphs), ref)
    controls = {"unchanged": binary(truth, ref)}
    for mode, (m, d) in common.items():
        for name, graphs in (("both_views", (m, m, d, d)),
                             ("second_view_only", (old_graphs[0], m, old_graphs[2], d))):
            joint = evaluate(graphs)
            assert np.isfinite(joint).all()
            controls[mode + "_" + name] = dict(**binary(truth, joint), score_sha256=array_hash(joint),
                                               mean_abs_score_change=float(abs(joint - ref).mean()))
    np.testing.assert_array_equal(evaluate(old_graphs), ref)
    return dict(sources=sources, validation=controls, validation_positive=int(truth.sum()),
                validation_negative=int((~truth).sum()), tied_cutoff_rule="stable ascending node ID",
                intervention="Frozen weights, inputs and HGT graph. Only four KNN graph arguments may change.")


if __name__ == "__main__":
    run(False, fixed_hgt=True, knn_probe=probe)
