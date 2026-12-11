"""Predict TDRC v2.0 similarities for multi-branch MeSH headings from their 2017 tree codes."""
import argparse
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from check_tdrc_v20_semantic_sources import ancestor_paths, disease_key, historical_trees
from research_score import HERE, digest, write_json


def profile(paths, labels, rule):
    weights = {}
    for path in paths:
        if path.startswith("C") or rule == "all_headings":
            nodes = [labels[p][0] for p in [path, *ancestor_paths(path)]]
        elif rule == "characters":
            nodes = reversed(path)
        elif rule == "c_only":
            continue
        else:
            raise ValueError(rule)
        for depth, node in enumerate(nodes):
            weights[node] = max(weights.get(node, 0), 2.0 ** -depth)
    return weights


def total_shared(a, b):
    return sum(a[k] + b[k] for k in a.keys() & b.keys())


def predict(weights, pairs):
    return np.array([total_shared(weights[i], weights[j]) / (sum(weights[i].values()) + sum(weights[j].values()))
                     for i, j in pairs])


def stats(predicted, observed):
    error = np.abs(predicted - observed)
    return dict(pairs=len(error), exact=int(np.count_nonzero(error == 0)),
                above_1e9=int(np.count_nonzero(error > 1e-9)), max_abs=float(error.max()))


def run(cache):
    path = HERE.parent / "faithful_repro/lit/TDRC/datav2.zip"
    with ZipFile(path) as z:
        prefix = "datav2.0/datav2.0/"
        names = z.read(prefix + "disease_name_of_type_data.txt").decode().splitlines()
        target = np.loadtxt(z.open(prefix + "semantic_similarity_matrix.txt"))
    pos, labels = next(t for version, t in historical_trees(cache) if version == "2017")
    headings = {disease_key(n): n for n, paths in pos.items() if any(p.startswith("C") for p in paths)}
    known = [i for i, n in enumerate(names) if disease_key(n) in headings]
    assert len(known) == 158 and len(names) == 169
    key = lambda i: headings[disease_key(names[i])]
    dual = [i for i in known if any(not p.startswith("C") for p in pos[key(i)])]
    single = [i for i in known if i not in dual]
    assert len(dual) == 6 and len(single) == 152
    panels = dict(single=list(combinations(single, 2)), cross=[(i,j) for i in dual for j in single],
                  dual=list(combinations(dual, 2)))
    models = {}
    for rule in ("c_only", "all_headings", "characters"):
        model = {i: profile(pos[key(i)], labels, rule) for i in known}
        models[rule] = model
    pairs = panels["dual"]
    predictions = {r: predict(model, pairs) for r, model in models.items()}
    # Derive each dual heading's extra semantic mass using only positive cross-panel entries.
    c_only = models["c_only"]
    inferred = {}
    for i in dual:
        others = [j for j in single if target[i,j] > 0]
        extra = [total_shared(c_only[i], c_only[j]) / target[i,j] -
                 sum(c_only[j].values()) - sum(c_only[i].values()) for j in others]
        predicted = sum(models["characters"][i].values()) - sum(c_only[i].values())
        inferred[names[i]] = dict(positive_cross_pairs=len(others), inferred_range=[min(extra), max(extra)],
                                  predicted_extra=predicted,
                                  outside_codes=[p for p in pos[key(i)] if not p.startswith("C")])
    results = {}
    for r, model in models.items():
        results[r] = {panel: stats(predict(model, subset), target[tuple(np.asarray(subset).T)])
                      for panel, subset in panels.items()}
    # Independently assemble the numerator by matrix multiplication; cover the diagonal too.
    model = models["characters"]
    vocab = sorted(set().union(*(w.keys() for w in model.values())))
    w = np.array([[model[i].get(k, 0) for k in vocab] for i in known])
    overlap = w @ (w > 0).T
    full = np.full(target.shape, np.nan)
    mass = w.sum(1)
    full[np.ix_(known, known)] = (overlap + overlap.T) / (mass[:, None] + mass)
    for subset in panels.values():
        ij = tuple(np.asarray(subset).T)
        np.testing.assert_array_equal(full[ij], predict(model, subset))
    mask = np.isfinite(full)
    np.testing.assert_array_equal(mask, np.isfinite(target))
    detail = [dict(diseases=[names[i], names[j]], observed=target[i,j],
                   predicted={r: s[k] for r, s in predictions.items()}) for k, (i,j) in enumerate(pairs)]
    return dict(source_sha256=digest(path), mesh_source="ilios/ilios@cf0b53c559da6326bef20fe83b8dc61eb6d9d856",
                rule="Only headings with a C path enter the matrix. C paths use ancestor headings. For other paths "
                     "read literal characters, including punctuation, from the right; keep the maximum weight "
                     "2^-depth per distinct key. Normalize shared weight by total weight.",
                unknown_pairs=int((~mask).sum()), finite_cells=stats(full[mask], target[mask]), panels=results,
                extra_mass=inferred, dual_pairs=detail)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    write_json(HERE / "evidence/table4-v20/tdrc-multibranch.json", run(args.cache))
