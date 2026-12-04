"""Bind the GCAEMDA supplementary axes to the numeric release matrices."""
import argparse
import csv
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

from audit_release import REVISION, git
from check_release_anchors import names_by_id, release_file
from check_case_universes import disease_key, raw_records


HASHES = (
    "6f6bfc311dc4c2e5ed2b870de57d6305f1c3f60ebb9916bfaf69b6069dba801a",
    "3f7f6d8c510e3d765aee22943e4416aee78b5ac03ea72e345916c17affbfc4f1",
    "8a761042d06e547e4c92b6cbffd34b3df146e3c0bec3a8794817809194593243",
    "13cba071d57d05371f97b64d8d564d87ce2fb43a2ba12b4ba49af2969fca0ba9",
    "7a6c6ab99b7f22f0280e7e3e6a305a0037c287ea9467c485ee98c318b5d2cff3",
)


def xlsx_rows(content, sheet):
    book = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    try:
        return list(book[sheet].values)
    finally:
        book.close()


def support_s1(content):
    # S1 is strict OOXML. Read the dense numeric cells of the visible sheet.
    with ZipFile(io.BytesIO(content)) as z:
        with z.open("xl/worksheets/sheet3.xml") as f:
            out = np.empty((853, 591), dtype=np.int8)
            columns = [get_column_letter(i) for i in range(1, 592)]
            n = 0
            for _, row in ET.iterparse(f, events=("end",)):
                if row.tag.rsplit("}", 1)[-1] != "row":
                    continue
                n += 1
                assert int(row.attrib["r"]) == n
                assert [c.attrib["r"] for c in row] == [f"{col}{n}" for col in columns]
                values = [c.findtext("{*}v") for c in row]
                assert set(values) <= {"0", "1"}
                out[n-1] = values
                row.clear()
            assert n == 853
            return out


def release_large(name):
    return git("show", f"{REVISION}:HMDD_data/MDAv2.0/{name}")


def indexed_csv(name, shape):
    rows = csv.reader(io.StringIO(release_large(name).decode("utf-8-sig")))
    assert list(map(int, next(rows)[1:])) == list(range(shape[1]))
    data = np.array(list(rows), dtype=float)
    np.testing.assert_array_equal(data[:, 0], np.arange(shape[0]))
    return data[:, 1:]


def main(folder, crosswalk):
    files = []
    for i, sha in enumerate(HASHES, 1):
        blob = (folder / f"pcbi.1009655.s{i:03}.xlsx").read_bytes()
        assert hashlib.sha256(blob).hexdigest() == sha
        files.append(blob)
    signed = indexed_csv("mi_dis_mat_2.0.csv", (853, 591))
    support = support_s1(files[0])
    local_support = signed != 0
    mismatch = support != local_support
    changed = np.flatnonzero(mismatch.any(axis=0)) + 1
    assert int(support.sum()) == int(local_support.sum()) == 12446
    assert changed.tolist() == [19, 244, 245, 582] and mismatch.sum() == 358

    seq = np.array(xlsx_rows(files[3], "Sheet3"), dtype=float)
    sem = np.array(xlsx_rows(files[4], "Sheet3"), dtype=float)
    book = load_workbook(io.BytesIO(release_large("m_ss.xlsx")), read_only=True, data_only=True)
    try:
        data = np.array(list(book.active.values), dtype=float)
    finally:
        book.close()
    for axis in (data[0, 1:], data[1:, 0]):
        np.testing.assert_array_equal(axis, np.arange(1, 854))
    dss = indexed_csv("dis_sem_sim_2.0.csv", (591, 591))
    errors = {}
    for label, reference, local in (("sequence", seq, data[1:, 1:]), ("semantic", sem, dss)):
        np.testing.assert_allclose(reference, local, rtol=0, atol=1e-12)
        errors[label] = float(np.abs(reference - local).max())

    report = dict(release=REVISION, s1_support_shape=list(support.shape), pairs=int(support.sum()),
                  shared_edges=int((support & local_support).sum()), mismatched_cells=int(mismatch.sum()),
                  max_abs_difference=errors, axes={}, disease_checks={}, cases=[])
    by_name = {}
    records = []
    for axis, sheet, idx, expected, normalize in (
        ("miRNA", "DLP", 1, 853, str.lower), ("disease", "Sheet1 (3)", 2, 591, disease_key),
    ):
        rows = xlsx_rows(files[idx], sheet)
        names = [r[0].strip() for r in rows[1:]]
        assert len(names) == expected and all(names)
        indices = {normalize(v): i for i, v in enumerate(names, 1)}
        assert len(indices) == expected
        by_name[axis] = indices
        small = names_by_id(axis + " name.xls")
        small_ids = defaultdict(list)
        for i, name in small.items():
            small_ids[normalize(name)].append(i)
        mapped = [(i, small_ids[name]) for name, i in indices.items() if name in small_ids]
        report["axes"][axis] = dict(large_names=expected, small_ids=len(small),
                                   matched_large_names=len(mapped), matched_small_ids=sum(len(s) for _, s in mapped),
                                   ambiguous_small_ids=[s for _, s in mapped if len(s) > 1])
        for i, name in enumerate(names, 1):
            records.append((axis, i, name, " ".join(map(str, small_ids.get(normalize(name), [])))))
        # Compare the published similarity with runtime inputs on unambiguous shared names.
        unique = [(i-1, s[0]-1) for i, s in mapped if len(s) == 1]
        large_idx, small_idx = zip(*unique)
        ref = (seq if axis == "miRNA" else sem)[np.ix_(large_idx, large_idx)]
        lower = np.tril_indices(len(unique), -1)
        for name in (("M_GSM.txt",) if axis == "miRNA" else ("D_SSM1.txt", "D_SSM2.txt")):
            runtime = np.loadtxt(io.BytesIO(release_file(name)))[np.ix_(small_idx, small_idx)]
            diff = np.abs(ref[lower] - runtime[lower])
            report["axes"][axis][name] = dict(pairs=len(diff), mean_abs=float(diff.mean()),
                                               max_abs=float(diff.max()), above_1e_6=int((diff > 1e-6).sum()))

    raw_pairs = {(m, d) for m, d, _ in raw_records("faithful_repro/lit/cuilab_old/", "alldata")}
    for name, i in by_name["disease"].items():
        if i not in changed and name not in ("breast neoplasms", "carcinoma hepatocellular"):
            continue
        a, b = support[:, i-1], local_support[:, i-1]
        raw = np.array([(m, name) in raw_pairs for m in by_name["miRNA"]])
        report["disease_checks"][i] = dict(name=name, s1=int(a.sum()), release=int(b.sum()),
                                           support_mismatch=int((a != b).sum()), cuilab_named=int(raw.sum()),
                                           raw_vs_s1=int((a != raw).sum()), raw_vs_release=int((b != raw).sum()))
    for i, j in ((244, 245), (245, 244)):
        np.testing.assert_array_equal(support[:, i-1], local_support[:, j-1])
    # Relabeling preserves the multiset of degrees on each axis.
    for axis in (0, 1):
        assert not np.array_equal(np.sort(support.sum(axis)), np.sort(local_support.sum(axis)))
    ledger = git("show", "3d7a21b:paper_repro/evidence/release-reproduction/case-ledger.csv")
    for row in csv.DictReader(io.StringIO(ledger.decode())):
        m = by_name["miRNA"].get(row["mirna"])
        d = by_name["disease"][disease_key(row["disease"])]
        case = dict(table=int(row["table"]), rank=int(row["listed_rank"]), mirna=row["mirna"],
                    large_mir_id=m, large_disease_id=d, signed_entry=int(signed[m-1, d-1]) if m else None)
        if m is None:
            pattern = re.compile(re.escape(row["mirna"]) + r"-[0-9]+")
            case["numbered_name_candidates"] = {n: i for n, i in by_name["miRNA"].items() if pattern.fullmatch(n)}
        report["cases"].append(case)
    if crosswalk:
        with crosswalk.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("axis", "large_id_1based", "published_name", "v20_ids_1based"))
            writer.writerows(records)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory with GCAEMDA S1–S5")
    parser.add_argument("--crosswalk", type=Path, help="write the full name and release-ID crosswalk")
    args = parser.parse_args()
    print(json.dumps(main(args.folder, args.crosswalk), indent=2))
