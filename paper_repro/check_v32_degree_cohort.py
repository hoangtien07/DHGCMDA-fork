"""Measure dataset-stage and degree-count effects on archived HMDD v3.2 predictions."""
import csv
from collections import defaultdict

import numpy as np

from research_score import HERE, mean, read_json, write_json
from v32_runs import top1_five_types

ROOT = HERE.parent


def prune(triples, count_types, iterative, minimum=2):
    current = triples
    while True:
        edges = current if count_types else {(m, d) for m, d, _ in current}
        mir, dis = defaultdict(int), defaultdict(int)
        for edge in edges:
            mir[edge[0]] += 1
            dis[edge[1]] += 1
        kept = {t for t in current if mir[t[0]] >= minimum and dis[t[1]] >= minimum}
        if not iterative or kept == current:
            return kept
        current = kept


def size(triples):
    return dict(mir=len({m for m, _, _ in triples}), disease=len({d for _, d, _ in triples}),
                pairs=len({(m, d) for m, d, _ in triples}), triplets=len(triples))


def audit(folder, prefix):
    dataset = "v3.2_ref_MDAv3.2-3"
    with np.load(ROOT / "faithful_repro/data" / f"{dataset}.npz") as z:
        y = z["Y"].astype(bool)
        mir = [str(s).strip().casefold() for s in z["mir_names"]]
        dis = [str(s).strip().casefold() for s in z["dis_names"]]
        types = z["type_names"].tolist()
    assert len(set(mir)) == len(mir) and len(set(dis)) == len(dis)
    ref = {(mir[m], dis[d], types[k]) for m, d, k in np.argwhere(y)}
    raw = set()
    tissue_other_categories = set()
    for kind in types:
        with (folder / f"{prefix}{kind}.txt").open(encoding="latin-1", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                t = (row["mir"].strip().casefold(), row["disease"].strip().casefold(), kind)
                raw.add(t)
                if kind == "tissue" and row["category"] != "tissue_expression_ns":
                    tissue_other_categories.add(t)
    mir_ids, dis_ids = {m:i for i,m in enumerate(mir)}, {d:i for i,d in enumerate(dis)}
    def project(triples):
        return {t for t in triples if t[0] in mir_ids and t[1] in dis_ids}

    sets = {"spld": ref, "raw_on_axes": project(raw)}
    raw_sizes = {}
    for name, typed in (("pairs", False), ("triplets", True)):
        for label, repeat in (("once", False), ("iterated", True)):
            rule = f"{name}_{label}"
            full = prune(raw, typed, repeat)
            raw_sizes[rule] = size(full)
            sets[f"spld_{rule}"] = prune(ref, typed, repeat)
            sets[f"raw_filter_first_{rule}"] = project(full)
            sets[f"raw_axes_first_{rule}"] = prune(sets["raw_on_axes"], typed, repeat)
    masks = {}
    stats = {}
    equivalent = {}
    for key, triples in sets.items():
        same = next((k for k in masks if sets[k] == triples), None)
        if same is not None:
            equivalent[key] = same
            continue
        # The port serializes channels in this order; the last positive wins.
        ids = {"circulation":1, "epigenetics":2, "target":3, "genetics":4, "tissue":5}
        scalar = np.zeros(y.shape[:2], dtype=np.int8)
        for m, d, kind in triples:
            i, j = mir_ids[m], dis_ids[d]
            scalar[i,j] = max(scalar[i,j], ids[kind])
        masks[key] = scalar
        stats[key] = dict(**size(triples), only_here=len(triples-ref), only_reference=len(ref-triples))
    probes = {}
    for m, _, _ in sorted(ref - sets["spld_pairs_once"]):
        probes[m] = {n:sorted({d for mm,d,_ in triples if mm==m}) for n,triples in (("raw",raw),("spld",ref))}
    groups = {}
    for arm in ("K", "T"):
        base = HERE / f"evidence/cpu-plan/v32-{arm}_star-1234-cpu"
        rows = defaultdict(list)
        for fold in range(1, 6):
            with np.load(base / f"fold_{fold}.npz") as a:
                m, d = a["test_pos"].T
                truth, scores = a["truth_pos"].ravel(), a["score_pos"]
            np.testing.assert_array_equal(masks["spld"][m,d], truth)
            for key, scalar in masks.items():
                test_y = scalar[m,d]
                keep = test_y > 0
                assert len(np.unique(test_y[keep])) == len(np.unique(truth[keep])) == 5
                rows[key].append(dict(n=int(keep.sum()), relabeled=int((test_y[keep]!=truth[keep]).sum()),
                    original=top1_five_types(truth[keep], scores[keep]),
                    alternative=top1_five_types(test_y[keep], scores[keep])))
        groups[arm] = {key:dict(n=sum(r["n"] for r in rs), relabeled=sum(r["relabeled"] for r in rs),
                                original=mean([r["original"] for r in rs]),
                                alternative=mean([r["alternative"] for r in rs]), folds=rs)
                       for key,rs in rows.items()}
        np.testing.assert_allclose(groups[arm]["spld"]["original"]["top1_recall"],
                                   read_json(base / "completion.json")["top1_five_types"]["top1_recall"])
    extra = sets["raw_on_axes"] - ref
    evidence = []
    for kind in types:
        with (folder / f"{prefix}{kind}.txt").open(encoding="latin-1", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                t = (row["mir"].strip().casefold(), row["disease"].strip().casefold(), kind)
                if t in extra:
                    evidence.append(dict(triplet=t, category=row["category"], pmid=row["pmid"]))
    return dict(raw_unfiltered=size(raw), raw_filtered=raw_sizes, on_axes=stats,
                equivalent_to=equivalent, extra_records=evidence, marginal_mirnas=probes, scores=groups,
                reference_tissue_supported_only_by_ns=len({t for t in raw & ref if t[2] == "tissue"}
                                                          - tissue_other_categories))


if __name__ == "__main__":
    write_json(HERE / "evidence/table3-v32/degree-cohort.json", {
        "v3_prefix": audit(ROOT / "HMDD_data/MDAv3.2", "v3_"),
        "unprefixed": audit(ROOT / "faithful_repro/lit/cuilab_old", "")})
