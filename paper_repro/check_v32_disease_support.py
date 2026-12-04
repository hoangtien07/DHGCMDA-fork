"""Bound SPLD disease-matrix reconstruction by ancestor support on fixed names."""
import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np

from check_case_universes import spld
from check_s5_semantic import PACKAGE, TREE_2019, TREE_2020, checked, independent, trees
from check_v20_view_lineage import RAW, SDSP, read_source
from check_v32_view_lineage import similarity_csv


def run(cache):
    editions = {
        2017: read_source(cache, RAW + "ivismesh/ivismesh.github.io/41aac8e2533cb9d0423c0f7da7233ad091562a73/"
                          "individual/MeSHTree/data/mtrees2017.bin",
                          "91564ef4dbd061b7efed04c8f9da696972322f3aad4abb3cb5608514fff3252e"),
        2018: read_source(cache, RAW + "santanche/case-notebook/7a61524339d5722af50d17995ae56aa7a3ba4d58/"
                          "data/mesh/2018/mtrees2018.bin",
                          "c5a6779c4b2d65e8d88974f714484a001e821f8bd2214fb87b7c534f2c00f0d6"),
        2019: checked(PACKAGE / "inputs/mtrees2019.bin", TREE_2019),
        2020: read_source(cache, SDSP, TREE_2020),
        2022: read_source(cache, RAW + "xieguigang/mzkit/80458b39cab8d99de5b10beae509991b9dc3cbdc/"
                          "Rscript/Library/mzkit_app/data/mtrees2022.bin",
                          "0aff04c3b4ebcd9a3be64a90103a4e824bd2251a247f1e70cf1e91776fdfdffc"),
    }
    catalogs = {y: trees(b.removeprefix(b"desc;tnode\n"), "\t" if y == 2020 else ";")
                for y, b in editions.items()}
    base = RAW + "ilios/ilios/4bf4087097bb14b75688da403869a775e91e2070/config/dataimport/"
    def rows(name, digest):
        return csv.DictReader(io.StringIO(read_source(cache, base + name, digest).decode()))
    desc = {r["mesh_descriptor_uid"]: r["name"] for r in rows("mesh_descriptor.csv",
            "d1043736f93e8f572556d51228a6d59600f0d701cfe8c47676ec862618e3f717") if r["deleted"] == "0"}
    lines = [f"{desc[r['mesh_descriptor_uid']]}\t{r['tree_number']}" for r in rows("mesh_tree.csv",
             "cd20987d8f89de867e85ce097a80a7f5186e63e2c99bea57b739eee5fd15dd78") if r["mesh_descriptor_uid"] in desc]
    catalogs[2021] = trees("\n".join(lines).encode(), "\t")
    _, names, _ = spld()
    ref = similarity_csv("DSSM3.2_3.csv", len(names))
    ids = [i for i, name in enumerate(names) if all(name.lower() in pos for pos, _ in catalogs.values())]
    left, right = np.triu_indices(len(ids), 1)
    values = ref[np.ix_(ids, ids)][left, right]
    by_heading = {}
    variants = {}
    for year, (positions, labels) in sorted(catalogs.items()):
        code_sets = []
        for i in ids:
            paths = [pos.split(".") for pos in positions[names[i].lower()]]
            code_sets.append({".".join(path[:j]) for path in paths for j in range(1, len(path) + 1)})
        name_sets = [{labels[c][0] for c in codes} for codes in code_sets]
        for label, sets in [("position", code_sets), ("heading", name_sets)]:
            support = np.array([bool(sets[i] & sets[j]) for i, j in zip(left, right)])
            if label == "heading":
                by_heading[year] = support
            variants[f"{year}_{label}"] = dict(positive_without_shared=int(((values > 0) & ~support).sum()),
                                              zero_with_shared=int(((values == 0) & support).sum()))
    # Inspect a pair that separates the last two years while holding the mapping fixed.
    added = np.flatnonzero((values > 0) & ~by_heading[2021] & by_heading[2022])
    k = added[np.argmax(values[added])]
    i, j = ids[left[k]], ids[right[k]]
    witness = dict(ids_1based=[i+1, j+1], names=[names[i], names[j]], target=float(values[k]))
    pos, labels = catalogs[2022]
    direct = [i for i,n in enumerate(names) if n.lower() in pos]
    direct_names = [names[i].lower() for i in direct]
    upper = np.triu_indices(len(direct), 1)
    target = ref[np.ix_(direct, direct)][upper]
    x = independent(direct_names, pos, labels)[upper]
    np.testing.assert_array_equal(x > 0, target > 0)
    positive = target > 0
    scores = dict(ids=len(direct), distinct_pairs=len(target), positives=int(positive.sum()),
                  support_mismatches=int(((x>0)!=(target>0)).sum()),
                  positive_score_errors_above_1e_9=int((abs(x[positive]-target[positive])>1e-9).sum()),
                  positive_mean_abs=float(abs(x[positive]-target[positive]).mean()))
    syndrome = names.index("Metabolic Syndrome")
    assert ref[syndrome, syndrome] == 25 / 21
    return dict(exact_names_in_all_years=len(ids), pairs=len(values), tested=variants,
                example_gained_in_2022=witness, mesh2022_prefix_weights=scores,
                target_diagonal_max=float(ref.diagonal().max()), diagonal_id_1based=syndrome+1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    print(json.dumps(run(args.cache), indent=2))
