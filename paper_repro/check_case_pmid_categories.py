"""Cross-check the published v2.0 case citations against the local HMDD v3.2 files."""

import csv
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "HMDD_data" / "MDAv3.2"
LEDGER = ROOT / "paper_repro/evidence/release-reproduction/case-ledger.csv"


def read_hmdd(path):
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE):
            disease = row["disease"].lower().replace(",", "")
            yield (row["pmid"], row["mir"], disease), row["category"]


def main():
    codes = defaultdict(set)
    for key, code in read_hmdd(DATA / "v3_alldata.txt"):
        codes[key].add(code)

    counts = Counter()
    with LEDGER.open(encoding="utf-8", newline="") as source:
        cases = list(csv.DictReader(source))
    category_rows = {
        kind: set(read_hmdd(DATA / f"v3_{kind}.txt")) for kind in {r["kind"] for r in cases}
    }
    print("table\trank\tpmid\tstatus\tcodes")
    for row in cases:
        key = row["pmid"], row["mirna"], row["disease"]
        matched = codes.get(key, set())
        if row["pmid"] == "unconfirmed":
            status = "no citation"
        elif not matched:
            status = "no exact record"
        elif any((key, code) in category_rows[row["kind"]] for code in matched):
            status = "same category"
        else:
            status = "different category"
        counts[row["table"], status] += 1
        print("\t".join([row["table"], row["listed_rank"], row["pmid"], status, ", ".join(sorted(matched))]))
    assert counts == {
        ("5", "same category"): 12, ("5", "no exact record"): 1, ("5", "no citation"): 2,
        ("6", "same category"): 9, ("6", "different category"): 1,
        ("6", "no exact record"): 2, ("6", "no citation"): 3,
    }


if __name__ == "__main__":
    main()
