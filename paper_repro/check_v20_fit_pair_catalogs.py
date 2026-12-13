"""Trace the archived v2.0 triplet-CV fit negatives to pair annotations and focal loss."""
from collections import defaultdict

import numpy as np
import torch

from check_case_rank_bounds import binary_pairs
from check_case_universes import SNAPSHOT, disease_key, raw_records
from check_release_anchors import names_by_id
from check_v20_release_loss import supervision
from check_v20_release_triplet import CV, archive_path, array_hash, inputs, sample_pairs
from research_score import digest, read_json, write_json


def catalogs():
    known = binary_pairs()
    mir = {n: i - 1 for i, n in names_by_id("miRNA name.xls").items()}
    diseases = defaultdict(list)
    for i, n in names_by_id("disease name.xls").items():
        diseases[disease_key(n)].append(i - 1)
    clean, ambiguous = np.zeros_like(known), np.zeros_like(known)
    for m, d, _ in raw_records("HMDD_data/MDAv3.2/v3_", "alldata"):
        if m in mir and d in diseases:
            ids = diseases[d]
            (clean if len(ids) == 1 else ambiguous)[mir[m], ids] = True
    assert not (clean & ambiguous).any()
    return {"v20_known": known, "v32_only": clean & ~known, "ambiguous_v32_only": ambiguous & ~known,
            "no_match": ~(known | clean | ambiguous)}


def audit():
    masks = catalogs()
    assert np.all(sum(mask.astype(int) for mask in masks.values()) == 1)
    folds = []
    all_ids = defaultdict(set)
    for i in range(5):
        data, args, fold, _ = inputs(i)
        target, loss, _ = supervision(data["Y"], fold["train"])
        pos = torch.nonzero(target)
        available, neg = sample_pairs(fold, target.shape, args)
        assert not data["Y"].any(2)[tuple(neg.T)].any()
        meta = read_json(archive_path("bundled", i).with_suffix(".json"))
        assert array_hash(neg) == meta["negative_ids"] and len(neg) == meta["fit_negatives"]
        path = CV / f"bundled-fold{i}-population.npy"
        pm = read_json(path.with_suffix(".json"))
        assert digest(path) == pm["tensor_sha256"] and pm["source_sha256"] == meta["scores_sha256"]
        heads = torch.from_numpy(np.load(path)).requires_grad_()
        negative = torch.from_numpy(neg)
        full_loss = loss(pos, negative, heads, target)
        g, = torch.autograd.grad(full_loss, heads)
        scores = heads.detach()[neg[:, 0], neg[:, 1], 0]
        grads = g[neg[:, 0], neg[:, 1]]
        assert (grads[:, 0] > 0).all() and grads[:, 1:].count_nonzero() == 0
        terms = -loss.alpha * scores.pow(loss.focal_gamma) * torch.log(1 - scores + 1e-7)
        expected = loss.exist_weight * terms.sum() / (len(pos) + len(neg) + 1e-7)
        positive_only = loss(pos, negative[:0], heads, target)
        positive_existence = loss._compute_existence_loss(pos, negative[:0], heads[:, :, 0], target)
        expected_full = positive_only - loss.exist_weight * positive_existence * len(neg) / (len(pos)+len(neg)) + expected
        torch.testing.assert_close(full_loss, expected_full)
        groups = {}
        for name, grid in masks.items():
            hit = grid[tuple(neg.T)]
            ids = np.ravel_multi_index(neg[hit].T, target.shape)
            all_ids[name].update(ids.tolist())
            groups[name] = dict(pairs=int(hit.sum()), eligible=int((available & grid).sum()),
                                focal=float(terms[hit].double().sum()), existence_gradient=float(grads[hit, 0].double().sum()))
        folds.append(dict(fold=i, epoch=pm["epoch"], negative_ids=meta["negative_ids"], tensor=pm["tensor_sha256"],
                          count=len(neg), groups=groups))
    summary = {}
    for name in masks:
        rows = [f["groups"][name] for f in folds]
        summary[name] = dict(unique_pairs=len(all_ids[name]), occurrences=sum(r["pairs"] for r in rows),
                             focal_share=sum(r["focal"] for r in rows) / sum(g["focal"] for f in folds for g in f["groups"].values()))
    return dict(catalog_revision=SNAPSHOT, folds=folds, summary=summary)


if __name__ == "__main__":
    write_json(CV / "fit-negative-catalogs.json", audit())
