"""Check SPLD equations 1–7 on direct 2022 headings and audit additional name mappings."""
import argparse
import itertools
import json
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

from check_case_universes import spld
from check_s5_semantic import PACKAGE, independent, trees
from check_v20_view_lineage import RAW, read_source
from check_v32_view_lineage import similarity_csv
from semantic import load_mesh_source


def mesh2022(cache):
    catalog = read_source(cache, RAW + "xieguigang/mzkit/80458b39cab8d99de5b10beae509991b9dc3cbdc/"
                          "Rscript/Library/mzkit_app/data/mtrees2022.bin",
                          "0aff04c3b4ebcd9a3be64a90103a4e824bd2251a247f1e70cf1e91776fdfdffc")
    return trees(catalog, ";")


def run(cache):
    positions, labels = mesh2022(cache)
    _, names, _ = spld()
    target = similarity_csv("DSSM3.2_3.csv", len(names))
    ids = [i for i, n in enumerate(names) if n.lower() in positions]
    direct = [names[i].lower() for i in ids]
    paths = {n: [[labels[".".join(code.split(".")[:j])][0] for j in range(1, code.count(".")+2)]
                 for code in codes] for n, codes in positions.items()}
    ancestors = {n: set(itertools.chain.from_iterable(p)) for n, p in paths.items()}
    s1 = independent(direct, positions, labels, use_max=True)
    target_sub = target[np.ix_(ids, ids)]
    left, right = np.triu_indices(len(ids), 1)
    positive = target_sub[left, right] > 0
    references = {"direct_206": direct, "category_C": [n for n, codes in positions.items()
                  if any(c.startswith("C") for c in codes)], "all_headings": list(positions)}
    models = {}
    for key, corpus in references.items():
        counts = Counter(a for n in corpus for a in ancestors[n])
        axis = sorted(set.union(*(ancestors[n] for n in direct)))
        if any(counts[a] == 0 for a in axis):
            # This corpus cannot define information content for every ancestor.
            models[key] = {"corpus_size": len(corpus), "missing_ancestor_counts": sum(counts[a]==0 for a in axis)}
            continue
        incidence = np.array([[a in ancestors[n] for a in axis] for n in direct], dtype=float)
        ic = np.log(len(corpus) / np.array([counts[a] for a in axis]))
        mass = incidence @ ic
        s2 = 2 * ((incidence * ic) @ incidence.T) / (mass[:, None] + mass)
        assert np.isfinite(s2).all() and np.max(s2) <= 1 + 1e-12
        err = abs(((s1+s2)/2-target_sub)[left, right][positive])
        models[key] = dict(corpus_size=len(corpus), positive_mean_abs=float(err.mean()),
                           positive_max_abs=float(err.max()), positive_mismatch_1e_9=int((err>1e-9).sum()))

    # Single-position ancestors eliminate ambiguities about shortest paths or name deduplication.
    clean = [i for i, n in enumerate(direct) if all(len(positions[a])==1 for a in ancestors[n])]
    witnesses = []
    shape_groups = defaultdict(list)
    def weights(path):
        return {node: Fraction(1, 2**depth) for depth, node in enumerate(reversed(path))}
    for i, j in itertools.combinations(clean, 2):
        x, y = paths[direct[i]][0], paths[direct[j]][0]
        a, b = weights(x), weights(y)
        common = a.keys() & b.keys()
        if common:
            shape = (*sorted((len(x), len(y))), len(common))
            shape_groups[shape].append((float(target_sub[i,j]), x[0]))
        dss1 = sum(a[k]+b[k] for k in common) / (sum(a.values())+sum(b.values()))
        assert abs(float(dss1) - s1[i,j]) < 1e-14
        ceiling = (1+dss1)/2
        if target_sub[i,j] > float(ceiling) + 1e-9:
            witnesses.append(dict(ids_1based=[ids[i]+1,ids[j]+1], names=[names[ids[i]],names[ids[j]]],
                                  paths=[positions[direct[i]][0],positions[direct[j]][0]], dss1=str(dss1),
                                  ceiling=str(ceiling), target=float(target_sub[i,j]),
                                  required_dss2=float(2*target_sub[i,j]-dss1),
                                  excess=float(target_sub[i,j]-ceiling)))
    inputs = PACKAGE / "inputs"
    src = load_mesh_source(inputs/"HMDDv3.xlsx",inputs/"meshToID.csv",inputs/"mtrees2019.bin")
    mappings = []
    compatible = {}
    for i, name in enumerate(names):
        if i in ids:
            continue
        atoms = {src["ui2name"][ui].lower() for ui in src["term2uis"].get(name, ()) if ui in src["ui2name"]}
        row = dict(id_1based=i+1, name=name, candidates=sorted(atoms), status="unresolved")
        if len(atoms)==1 and next(iter(atoms)) in ancestors:
            n = next(iter(atoms))
            observed = target[i,ids] > 0
            predicted = np.array([bool(ancestors[n] & ancestors[k]) for k in direct])
            row["anchor_disagreements"] = int((observed != predicted).sum())
            row["status"] = "consistent" if np.array_equal(observed,predicted) else "contradicted"
            if row["status"] == "consistent":
                compatible[i] = n
        mappings.append(row)
    cross_errors = sum(bool(ancestors[a]&ancestors[b]) != bool(target[i,j]>0)
                       for (i,a),(j,b) in itertools.combinations(compatible.items(),2))
    return dict(direct_headings=len(ids), positive_pairs=int(positive.sum()), information_content_controls=models,
                single_path_headings=len(clean), single_path_pairs=len(clean)*(len(clean)-1)//2,
                single_path_positive_pairs=sum(map(len, shape_groups.values())), shape_groups=len(shape_groups),
                max_within_shape_range=max(max(s for s,_ in rows)-min(s for s,_ in rows)
                                           for rows in shape_groups.values()),
                shapes_with_multiple_roots=sum(len({root for _,root in rows})>1 for rows in shape_groups.values()),
                ceiling_violations=sorted(witnesses,key=lambda v:-v["excess"]), mapping_status=dict(
                    Counter(r["status"] for r in mappings)), candidate_pair_support_errors=cross_errors, mappings=mappings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    print(json.dumps(run(args.cache), indent=2))
