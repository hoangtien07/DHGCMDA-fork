"""Compare published triplet benchmark rows from the two versioned PMC articles."""
import argparse
import hashlib
import io
import re
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal
from itertools import permutations
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from research_score import HERE, write_json


FILES = {
    "PMC13169815.1/PMC13169815.1.xml": "fa62d5bf8d2f8566083ee42f43554c204ab6f4dbd1c9530a571839df9acc75a9",
    "PMC11257412.1/PMC11257412.1.xml": "ae0c9b05c1f88da55b7d9dcae13e88b0e2dc3c243cb34ec3c7b0f367c59b5d7a",
    "PMC11257412.1/pcbi.1012287.s006.docx": "bef7a37ff5df87109ed1103a533bd008ae16b3834df5e42a9cb157a443ba0da9",
    "PMC11257412.1/pcbi.1012287.s001.docx": "0fd5c52857a68f3bba8991245bba7bf56012c186975cf8edca266f628347874d",
}
METRICS = ("AUPR", "AUC", "F1")


def read_sources(folder):
    sources = {}
    for key, sha in FILES.items():
        name = Path(key).name
        if folder:
            raw = (folder / name).read_bytes()
        else:
            with urllib.request.urlopen("https://pmc-oa-opendata.s3.amazonaws.com/" + key, timeout=30) as response:
                raw = response.read()
        assert hashlib.sha256(raw).hexdigest() == sha
        if name.endswith(".docx"):
            with ZipFile(io.BytesIO(raw)) as archive:
                raw = archive.read("word/document.xml")
        sources[name] = ET.fromstring(raw)
    return sources


def named_table(rows):
    method, *datasets = rows[0]
    assert method == "Method" and set(datasets) == {"HMDD v2.0", "HMDD v3.2"}
    assert [s.replace("-score", "") for s in rows[1]] == list(METRICS) * 2
    result = {}
    for method, *values in rows[2:]:
        method = method.replace("KBLTD_ARD", "KBLTDARD")
        assert len(values) == 6 and method not in result
        result[method] = {
            d: {k: Decimal(values[3*i+j].split("±")[0]) for j, k in enumerate(METRICS)}
            for i, d in enumerate(datasets)}
    return result


def article_table(root, name):
    table = root.find(f".//table-wrap[@id='{name}']//table")
    return named_table([["".join(c.itertext()).strip() for c in row if "".join(c.itertext()).strip()]
                        for row in table.findall(".//tr")])


def comparator_artifacts(folder):
    revision = "9736e5eaef4d08cfcd50c950dd55350394c1bad9"
    base = f"https://raw.githubusercontent.com/sdwuysp/MRFGMDA/{revision}/"
    hashes = {}

    def read(path):
        if folder:
            raw = (folder / "MRFGMDA" / path).read_bytes()
        else:
            with urllib.request.urlopen(base + path, timeout=30) as response:
                raw = response.read()
        hashes[path] = hashlib.sha256(raw).hexdigest()
        return raw

    relations = dict(line.split("\t") for line in
                     read("data/HMDD3/relations.dict").decode().splitlines())
    split_counts = {}
    for split in ("train", "valid", "test"):
        lines = read(f"data/HMDD3/{split}.txt").decode().splitlines()
        counts = Counter(line.split("\t")[1] for line in lines)
        assert set(counts) == set(relations.values())
        split_counts[split] = dict(counts)

    prefix = "paper_fig/5cv/"
    script = read(prefix + "5cv.py").decode()
    assert "np.savetxt(name, train_miRNA_dis_matrix, delimiter=',')" in script
    original = np.loadtxt(io.BytesIO(read(prefix + "m_d.txt")), delimiter=",")
    assert np.isin(original, [0, 1]).all()
    masks = []
    for k in range(5):
        matrix = np.loadtxt(io.BytesIO(read(prefix + f"out/result_cv={k}.csv")), delimiter=",")
        assert matrix.shape == original.shape and np.isin(matrix, [0, 1]).all()
        assert (matrix <= original).all()
        masks.append(matrix < original)
    multiplicity = np.sum(masks, axis=0)
    return dict(revision=revision, source_sha256=hashes, relations=relations,
                typed_split_counts=split_counts, figure_matrix_shape=list(original.shape),
                positive_cells=int(original.sum()),
                upper_triangle_positive_cells=int(np.triu(original, 1).sum()),
                removed_by_fold=[int(mask.sum()) for mask in masks],
                distinct_removed=int((multiplicity > 0).sum()),
                removed_more_than_once=int((multiplicity > 1).sum()))


def analyze(folder):
    files = read_sources(folder)
    dhg = files["PMC13169815.1.xml"]
    a = article_table(dhg, "Tab4")
    b = article_table(files["PMC11257412.1.xml"], "pcbi.1012287.t002")
    s4 = files["pcbi.1012287.s006.docx"]
    s = named_table([[t for c in row.findall("{*}tc")
                      if (t := "".join(x.text or "" for x in c.findall(".//{*}t")).strip())]
                     for row in s4.findall(".//{*}tr")])
    methods = sorted(a.keys() & b.keys())
    assert set(methods) == {"KBLTDARD", "SPLDHyperAWNTF", "TDRC", "TFLP"}
    assert all(s[m] == b[m] for m in methods)
    seed_text = " ".join(e.text or "" for e in files["pcbi.1012287.s001.docx"].findall(".//{*}t"))
    assert re.search(r"20 random seeds", seed_text)
    versions = sorted(a["DHGCMDA"])
    delta = {m: {d: {k: str(a[m][d][k] - b[m][d][k]) for k in METRICS} for d in versions} for m in methods}
    permutations_tested = []
    for order in permutations(versions):
        for cols in permutations(METRICS):
            matches = sum(a[m][d][k] == b[m][other][col] for m in methods
                          for d, other in zip(versions, order) for k, col in zip(METRICS, cols))
            permutations_tested.append(dict(source_dataset_order=order, source_metric_order=cols, matches=matches))
    ranks = {}
    for d in versions:
        ranks[d] = {}
        for k in METRICS:
            value = a["DHGCMDA"][d][k]
            ahead = {m: str(v[d][k] - value) for m, v in a.items() if v[d][k] > value}
            ranks[d][k] = dict(rank=1+len(ahead), ahead_by=ahead)
    text = " ".join("".join(p.itertext()) for p in dhg.findall(".//body//p"))
    reported = re.search(r"respective gains of ([\d.]+)%, ([\d.]+)% and ([\d.]+)% over KBLTDARD", text)
    gains = []
    for k, published in zip(METRICS, reported.groups(), strict=True):
        base = a["KBLTDARD"][versions[0]][k]
        number = (100 * (a["DHGCMDA"][versions[0]][k] - base) / base).quantize(Decimal(".01"))
        assert number == Decimal(published)
        gains.append(str(number))
    return dict(source_sha256=FILES, metrics=METRICS, differences_dhg_table_minus_ma_table=delta,
                matching_s4_means=len(methods)*6, column_permutations=permutations_tested,
                table4_ranks=ranks, v20_relative_gains_percent=gains,
                mrfgmda_comparator_artifacts=comparator_artifacts(folder))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="read previously downloaded source files")
    write_json(HERE / "evidence/table4-benchmark-sources.json", analyze(parser.parse_args().source_dir))
