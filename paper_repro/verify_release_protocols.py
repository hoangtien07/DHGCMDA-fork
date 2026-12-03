"""Audit published units, saved case scores and the declared five-channel port."""

import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import openpyxl
from sklearn.metrics import average_precision_score

from audit_release import HERE, REVISION, ROOT, git
from check_release_anchors import names_by_id, triplets
from prepare_v32 import DATA, DATASET, PORT, RELEASE_TYPES, SOURCE_TYPES
from research_score import (HISTORY, binary, digest, harmonic, mean, read_json, read_npz,
                            release_fold, spld_metrics, write_json)
from v32_runs import top1_five_types

OUT = HERE / "evidence/release-reproduction"
SEED = 1234


def fixtures():
    # Missing third class, exact tie in first row, and two types in second.
    truth = np.array([[1, 0, 0], [1, 1, 0], [0, 1, 0]], dtype=bool)
    scores = np.array([[.5, .5, 0], [.6, .3, .1], [.7, .2, .1]])
    selected = scores.argmax(1)
    hits = truth[np.arange(len(truth)), selected]
    pair = dict(p=float(hits.mean()), micro=float(hits.sum()/truth.sum()),
                macro=float(np.mean((hits[:, None] & (np.eye(3, dtype=bool)[selected])).sum(0)[:2]
                                    / truth.sum(0)[:2])))
    np.testing.assert_allclose(list(pair.values()), [2/3, 1/2, 1/2])
    spld = spld_metrics(truth, scores)
    np.testing.assert_allclose([spld[k] for k in ("precision", "micro_recall", "pair_recall")],
                               [1/3, 1/4, 1/6])
    y = np.array([True, False, True, False])
    s = np.array([.9, .8, .8, .1])
    tri = binary(y, s, drop_intermediate=False)
    np.testing.assert_allclose([tri["auc"], tri["aupr"], tri["f1"], average_precision_score(y,s)],
                               [.875, 11/12, .8, 5/6])
    return dict(pair=pair, spld=spld, triplet=tri, triplet_ap=float(average_precision_score(y, s)))


def partition(y, version, out):
    rng = np.random.default_rng(SEED)
    positives = np.argwhere(y)
    pairs = np.argwhere(y.any(2))
    pair_folds = np.array_split(rng.permutation(pairs), 5)
    tri_folds = np.array_split(rng.permutation(positives), 5)
    unknown = np.argwhere(~y)
    chosen = rng.choice(len(unknown), len(positives), replace=False)
    negatives = np.split(unknown[chosen], np.cumsum([len(p) for p in tri_folds[:-1]]))
    arrays, rows = {}, []
    for f, (pair, tri, neg) in enumerate(zip(pair_folds, tri_folds, negatives), 1):
        rest = np.concatenate([other for i, other in enumerate(tri_folds, 1) if i != f])
        seen = np.zeros(y.shape[:2], dtype=bool)
        seen[tuple(rest[:, :2].T)] = True
        pair_types = y[tuple(pair.T)]
        arrays.update({f"pair_test_{f}": pair, f"triplet_test_{f}": tri,
                       f"triplet_unknown_{f}": neg})
        assert not y[tuple(neg.T)].any()
        rows.append(dict(pair_test=len(pair), pair_triplets=int(pair_types.sum()),
                         triplet_fit=len(rest), triplet_test=len(tri), triplet_unknown=len(neg),
                         fit_labels_lost_on_scalar_collapse=len(rest) - int(seen.sum()),
                         overlapping_positive_test_triplets=int(seen[tuple(tri[:, :2].T)].sum())))
    dest = out / f"{version}-partitions.npz"
    np.savez_compressed(dest, **arrays)
    return dict(shape=list(y.shape), pairs=len(pairs), triplets=len(positives),
                multilabel_pairs=int((y.sum(2) > 1).sum()), classes=y.sum((0, 1)).tolist(),
                mirna_under_two=int((y.sum((1, 2)) < 2).sum()),
                disease_under_two=int((y.sum((0, 2)) < 2).sum()),
                triplet_unknown_pool=len(unknown), folds=rows, sha256=digest(dest),
                fit_rule="All other positive folds. Negative rows listed are test only.")


def rank_cases(out):
    mi = names_by_id("miRNA name.xls")
    reverse = {name: i for i, name in mi.items()}
    diseases = names_by_id("disease name.xls")
    normal, special = triplets(""), triplets("_forcasestudy")
    text = (ROOT / "_pdf_text/p34.txt").read_text(encoding="utf-8")
    rows = re.findall(r"^(hsa-\S+)\s+(\w+)\s+(\d+|unconfirmed)\s*$", text, re.MULTILINE)
    assert len(rows) == 30
    channels = {name: i for i, name in enumerate(RELEASE_TYPES[:4], 1)}
    accessions = read_json(OUT / "mirbase-accessions.json")
    file = ROOT / "results/case_study_score.npy"
    tensor = np.load(file, allow_pickle=False)
    assert tensor.shape == (495, 383, 5) and np.isfinite(tensor).all()
    rankings, ledger = {}, []
    for number, disease, table in ((5, "breast neoplasms", rows[:15]),
                                   (6, "carcinoma hepatocellular", rows[15:])):
        disease_id, = [i for i, label in diseases.items() if label == disease]
        target = [(reverse.get(name), channels[t]) for name, t, _ in table]
        score = tensor[:, disease_id-1, 1:]
        rankings[disease] = {}
        for name, known in (("all", set()), ("standard_unrecorded", normal), ("case_unrecorded", special)):
            allowed = np.ones(score.shape, dtype=bool)
            for m, d, t in known:
                if d == disease_id:
                    allowed[m-1, t-1] = False
            flat = np.where(allowed, score, -np.inf)
            mi_rank = np.lexsort((np.arange(len(mi)), -flat.max(1)))[:15]
            typed_rank = np.lexsort((np.arange(flat.size), -flat.ravel()))[:15]
            units = {
                "one_per_mirna": [(int(i+1), int(flat[i].argmax()+1)) for i in mi_rank],
                "all_mirna_type": [(int(i//4+1), int(i%4+1)) for i in typed_rank],
            }
            rankings[disease][name] = {
                unit: dict(mirna_overlap=len({i for i, _ in hits} & {i for i, _ in target}),
                           exact=len(set(hits) & set(target)),
                           exact_position=sum(a == b for a, b in zip(hits, target)),
                           top15=hits) for unit, hits in units.items()}
        for rank, ((mirna, kind, pmid), (i, t)) in enumerate(zip(table, target), 1):
            key = (i, disease_id, t)
            ledger.append(dict(table=number, listed_rank=rank, mirna=mirna, mirna_id=i,
                               accession="|".join(accessions.get(mirna, [])),
                               disease_id=disease_id, disease=disease, kind=kind, pmid=pmid,
                               standard_present=key in normal, case_present=key in special,
                               case_file_removed=key in (normal-special), candidate_all=i is not None,
                               candidate_standard_unknown=i is not None and key not in normal,
                               candidate_case_unknown=i is not None and key not in special))
    with (out / "case-ledger.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, ledger[0].keys())
        writer.writeheader()
        writer.writerows(ledger)
    return dict(source_sha256=digest(file), duplicate_disease_names={
        name: [k for k, n in diseases.items() if n == name]
        for name, count in Counter(diseases.values()).items() if count > 1}, rankings=rankings)


def five_channel(y):
    import torch
    manifest = read_json(DATA / "manifest.json")
    for path, expected in manifest["code_sha256"].items():
        assert digest(PORT / path) == expected or hashlib.sha256((PORT / path).read_bytes()).hexdigest() == expected
    for path, expected in manifest["data"]["variants"]["standard"].items():
        assert digest(DATA / "standard" / DATASET / path) == expected
    sys.path.insert(0, str(PORT))
    import main_experiments_hetero1 as port
    from Calculate_Metrics import Metric_fun

    torch.set_num_threads(2)
    port.seed_torch(SEED)
    file = DATA / "standard" / DATASET / "multi_all_mirna_disease_pairs_without_negative.csv"
    scalar = port.prepare_data.__globals__["prepare_data_optimized"].__globals__["read_association_csv"](str(file))
    expected = (y * np.arange(1, 6)).max(2)
    np.testing.assert_array_equal(scalar, expected)
    coords = [np.argwhere(expected == kind)[0] for kind in range(1, 6)]
    decoder = port.HeterogenousGraphCLAMIR(
        411, 271, [256, 256], 64, SimpleNamespace(n_head=8, nlayer=2, dropout=.3, alpha=.5,
                                                  num_association_types=5)).association_predictor
    decoder.eval()
    score = decoder(torch.randn(411, 256), torch.randn(271, 256))
    assert score.shape == (411, 271, 6)
    labels = torch.as_tensor(np.array(coords), dtype=torch.long)
    negatives = torch.as_tensor(np.argwhere(expected == 0)[:5], dtype=torch.long)
    criterion = port.SimplifiedMultiTypeAssociationLoss(SimpleNamespace(alpha=.5))
    with patch.object(port.F, "cross_entropy", wraps=port.F.cross_entropy) as cross_entropy:
        loss = criterion(labels, negatives, score, scalar)
        ce_targets = cross_entropy.call_args.args[1].tolist()
    assert ce_targets == list(range(5))
    loss.backward()
    grad = float(decoder.type_relations.grad[4].norm())
    assert grad > 0
    test_scores = np.c_[np.ones(5), np.eye(5)]
    old = Metric_fun().compute_top1_metrics(np.arange(1, 6).tolist(), test_scores.tolist())
    fixed = top1_five_types(np.arange(1, 6), test_scores)
    assert old["top1_f1"] == 0 and fixed["top1_f1"] == 1
    return dict(decoder_shape=list(score.shape), channel5_gradient_norm=grad,
                cross_entropy_targets=ce_targets,
                loss=float(loss.detach()), original_top1=float(old["top1_f1"]),
                extended_top1=float(fixed["top1_f1"]), port_manifest_sha256=digest(DATA / "manifest.json"))


def released_workbooks():
    records = {}
    for name, runtime_shape in (("m_ss.xlsx", (495, 495)), ("d_gs.xlsx", (383, 383))):
        path = ROOT / "HMDD_data/MDAv2.0" / name
        blob = git("rev-parse", f"{REVISION}:{path.relative_to(ROOT).as_posix()}").decode().strip()
        assert digest(path) == hashlib.sha256(git("cat-file", "blob", blob)).hexdigest()
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            sheet = book.active
            header = next(sheet.values)
            axis = [row[0] for row in sheet.iter_rows(min_col=1, max_col=1, values_only=True)]
            assert [int(i) for i in header[1:]] == [int(i) for i in axis[1:]]
            records[name] = dict(git_blob=blob, sha256=digest(path), shape=[len(axis)-1, len(header)-1],
                                 runtime_shape=list(runtime_shape),
                                 headers="bare numeric IDs; crosswalk to benchmark names unavailable")
        finally:
            book.close()
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=OUT)
    args = parser.parse_args()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    v20 = np.zeros((495, 383, 4), dtype=bool)
    v20[tuple((np.array(sorted(triplets(""))) - 1).T)] = True
    tensor = ROOT / "v3.2_spld_paper/Y_multilabel.npy"
    v32 = np.load(tensor, allow_pickle=False)[..., [SOURCE_TYPES.index(t) for t in RELEASE_TYPES]].astype(bool)
    np.testing.assert_array_equal(v32, read_npz(HERE / "evidence/post-review/v32-labels.npz")["labels"])
    folds = [read_npz(HISTORY / "c1-cpu" / f"fold_{i}.npz") for i in range(1, 6)]
    release = [release_fold(data) for data in folds]
    multi = [spld_metrics(v20[tuple(data["test_pos"].T)], data["score_pos"][:, 1:]) for data in folds]
    result = dict(fixtures=fixtures(), released_workbooks=released_workbooks(),
                  c1_fold_counts=[{k: f[k] for k in ("n_pos", "n_neg_pool",
                                                                         "n_neg_per_draw")} for f in release],
                  v20=partition(v20, "v20", out), v32=partition(v32, "v32", out))
    result["c1_top1"] = dict(release_scalar=mean([row["top1"] for row in release]),
                             multi_hot_spld=mean(multi), multi_hot_spld_folds=multi,
                             harmonic_after_aggregation=harmonic(mean(multi)["precision"],
                                                                 mean(multi)["micro_recall"]))
    result["v32"].update(tensor_sha256=digest(tensor), order=list(RELEASE_TYPES),
                         views={f: digest(tensor.parent / f) for f in
                                ("D_MESH.npy", "M_MISIM.npy", "miRNA_names.txt", "disease_names.txt",
                                 "triplets.csv")})
    result["case_studies"] = rank_cases(out)
    result["port"] = five_channel(v32)
    write_json(out / "protocols.json", result)


if __name__ == "__main__":
    main()
