"""Check v2 numeric type IDs against named HMDD files and prior published case lists."""
import argparse
import csv
import hashlib
import io
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from audit_release import HERE, git
from check_release_anchors import names_by_id, release_file


def disease_key(name):
    return " ".join(name.lower().replace(",", "").split())


def check_codes():
    mi = names_by_id("miRNA name.xls")
    disease = names_by_id("disease name.xls")
    groups = []
    for kind in ("circulation", "epigenetics", "target", "genetics"):
        data = git("show", f"13abefa:faithful_repro/lit/cuilab_old/old_{kind}.txt")
        mi_col, dis_col = (1, 3) if kind == "target" else (0, 1)
        pairs = set()
        for line in data.decode("utf-8", errors="replace").splitlines():
            fields = line.lower().split("\t")
            if len(fields) > dis_col:
                pairs.add((fields[mi_col].strip(), disease_key(fields[dis_col])))
        groups.append(pairs)
    data = release_file("multi_all_mirna_disease_pairs_without_negative.csv")
    triples = np.loadtxt(io.BytesIO(data), delimiter=",", dtype=int)
    total = np.zeros((4, 4), dtype=int)
    exclusive = np.zeros_like(total)
    for m, d, code in triples:
        matches = np.array([(mi[m], disease_key(disease[d])) in group for group in groups])
        total[code - 1] += matches
        if matches.sum() == 1:
            exclusive[code - 1] += matches
    print("Numeric ID (rows) x named file (circulation, epigenetics, target, genetics)")
    print("Any match", total, "Single-file match", exclusive, sep="\n")
    assert exclusive.tolist() == [[312, 0, 0, 0], [0, 109, 1, 0], [0, 0, 0, 194], [0, 0, 433, 0]]


def check_weight_tables(folder):
    supplement = folder / "DataSheet1.docx"
    article = folder / "PMC9335924.1.xml"
    assert hashlib.sha256(supplement.read_bytes()).hexdigest() == "f9555a816e8c251cf60f35ed76d4c41234514944b8c36f65ce38279f274423af"
    assert hashlib.sha256(article.read_bytes()).hexdigest() == "b28eb194fd8b8ec535d2f9ae316c5d22c7d45da4d7550b935ba454d1e17ce0f2"
    with ZipFile(supplement) as archive:
        document = ET.fromstring(archive.read("word/document.xml"))
    tables = {}
    for label, table in zip(("S2", "S3"), document.findall(".//{*}tbl")[1:], strict=True):
        rows = []
        for rank, tr in enumerate(table.findall("{*}tr")[1:], 1):
            index, *values = ["".join(cell.itertext()).strip().lower() for cell in tr.findall("{*}tc")]
            assert int(index) == rank
            rows.append(values)
        tables[label] = rows
    table = ET.parse(article).find(".//table-wrap[@id='T4']")
    lines = [["".join(cell.itertext()).strip().lower() for cell in tr.findall("td")]
             for tr in table.findall(".//tbody/tr")]
    tables["T4"] = [row[col:col + 5] for col in (0, 5) for row in lines]
    assert [len(rows) for rows in tables.values()] == [100, 100, 50]
    with (HERE / "evidence/release-reproduction/case-ledger.csv").open(encoding="utf-8") as f:
        published = {(r["disease"], r["mirna"]): r for r in csv.DictReader(f)}
    for label, rows in tables.items():
        for rank, (mi, disease, kind, score, pmid) in enumerate(rows, 1):
            disease = disease.replace(" and ", " ").replace(",", "")
            match = published.get((disease, mi))
            if match:
                print(label, rank, mi, kind, pmid, "DHGCMDA", match["table"], match["listed_rank"],
                      match["kind"], match["pmid"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weight-files", type=Path, help="directory containing the PMC XML and DOCX")
    args = parser.parse_args()
    check_codes()
    if args.weight_files:
        check_weight_tables(args.weight_files)
