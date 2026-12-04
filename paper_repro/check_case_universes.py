"""Compare the 30 published case rows with the named v2 and v3.2 artifacts."""
import csv
import io
import sys
from collections import defaultdict

import numpy as np

from audit_release import git
from check_release_anchors import names_by_id, release_file, triplets
from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES


SNAPSHOT = "18d165e"


def source(path):
    return git("show", f"{SNAPSHOT}:{path}")


def disease_key(name):
    return " ".join(name.strip('"').lower().replace(",", "").split())


def spld():
    folder = "HMDD_data/MDAv3.2-3"
    axes = []
    for csv_name, text_name, size in (("mi", "miRNA", 411), ("dis", "disease", 271)):
        data = source(f"{folder}/{csv_name}_name_3.2_3.csv")
        rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"))))[1:]
        assert [int(i) for i, _ in rows] == list(range(size))
        names = [v for _, v in rows]
        assert names == source(f"v3.2_spld_paper/{text_name}_names.txt").decode("utf-8-sig").splitlines()
        axes.append(names)
    tensor = np.load(io.BytesIO(source("v3.2_spld_paper/Y_multilabel.npy")), allow_pickle=False)
    assert tensor.shape == (411, 271, 5)
    for k, kind in enumerate(SOURCE_TYPES):
        rows = csv.reader(io.StringIO(source(f"{folder}/{kind}.csv").decode("utf-8-sig")))
        assert list(map(int, next(rows)[1:])) == list(range(271))
        values = np.array(list(rows), dtype=int)
        np.testing.assert_array_equal(values[:, 0], np.arange(411))
        np.testing.assert_array_equal(values[:, 1:], tensor[:, :, k])
    return axes[0], axes[1], tensor


def raw_records(prefix, filename):
    data = source(f"{prefix}{filename}.txt")
    # The historical TSVs include non-UTF-8 bytes in free-text descriptions.
    text = data.decode("utf-8-sig", errors="surrogateescape")
    for row in csv.DictReader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE):
        yield row["mir"].lower(), disease_key(row["disease"]), row["pmid"]


def raw_catalog(prefix, kinds):
    all_records = set(raw_records(prefix, "alldata"))
    pmids = defaultdict(set)
    for kind in kinds:
        for m, d, p in raw_records(prefix, kind):
            assert (m, d, p) in all_records
            pmids[m, d, kind].add(p)
    return {m for m, d, p in all_records}, {(m, d) for m, d, p in all_records}, pmids


def main():
    ledger = source("paper_repro/evidence/release-reproduction/case-ledger.csv")
    cases = list(csv.DictReader(io.StringIO(ledger.decode("utf-8-sig"))))
    mir20 = {n: i for i, n in names_by_id("miRNA name.xls").items()}
    dis20 = names_by_id("disease name.xls")
    binary = np.loadtxt(io.BytesIO(release_file("mirna-disease.txt")), dtype=int)
    pairs20 = set(map(tuple, binary))
    labels20 = triplets("")
    assert len(pairs20) == 5430 and all((m, d) in pairs20 for m, d, _ in labels20)
    mir32, dis32, tensor = spld()
    dis32 = [disease_key(n) for n in dis32]
    assert len(set(mir32)) == len(mir32)
    kinds = {r["kind"] for r in cases}
    catalogs = [raw_catalog(prefix, kinds) for prefix in
                ("HMDD_data/MDAv3.2/v3_", "faithful_repro/lit/cuilab_old/")]

    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("table", "rank", "mirna", "disease", "kind", "listed_pmid", "v20_id_1based",
                  "v20_binary_pair", "v20_type_release", "v20_type_swap34", "spld_mir_id_0based",
                  "spld_disease_id_0based", "spld_pair", "spld_type",
                  *(f"{prefix}_{field}" for prefix in ("v3_raw", "cuilab_unprefixed")
                    for field in ("name", "pair", "type_pmids", "listed_pmid_same_type"))))
    for r in cases:
        name, disease, kind = r["mirna"], r["disease"], r["kind"]
        m, d = mir20.get(name), int(r["disease_id"])
        assert str(m or "") == r["mirna_id"] and disease_key(dis20[d]) == disease
        t = RELEASE_TYPES.index(kind) + 1
        assert dis32.count(disease) == 1
        j = dis32.index(disease)
        i = mir32.index(name) if name in mir32 else None
        evidence = []
        for raw_names, raw_pairs, pmids in catalogs:
            records = sorted(pmids[name, disease, kind])
            evidence.extend((name in raw_names, (name, disease) in raw_pairs, " ".join(records),
                             r["pmid"] in records if r["pmid"] != "unconfirmed" else None))
        out.writerow((r["table"], r["listed_rank"], name, disease, kind, r["pmid"], m,
                      (m, d) in pairs20 if m else None,
                      (m, d, t) in labels20 if m else None,
                      (m, d, {3: 4, 4: 3}.get(t, t)) in labels20 if m else None,
                      i, j, bool(tensor[i, j].any()) if i is not None else None,
                      bool(tensor[i, j, SOURCE_TYPES.index(kind)]) if i is not None else None,
                      *evidence))


if __name__ == "__main__":
    main()
