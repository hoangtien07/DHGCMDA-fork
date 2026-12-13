"""Count distinct publications supporting case triplets after withholding all table citations."""
import csv
import io
from collections import defaultdict

from check_case_universes import SNAPSHOT, disease_key, raw_records, source
from research_score import HERE, write_json


def old_records(kind):
    path = f"faithful_repro/lit/cuilab_old/old_{kind}.txt"
    cols = (1, 3, 4) if kind == "target" else (0, 1, 2)
    for line in source(path).decode("utf-8-sig", errors="surrogateescape").splitlines():
        fields = line.split("\t")
        if not line.strip():
            continue
        m, d, p = (fields[i].strip() for i in cols)
        yield m.lower(), disease_key(d), p


def evaluate():
    ledger = list(csv.DictReader(io.StringIO(source("paper_repro/evidence/release-reproduction/case-ledger.csv")
                                             .decode("utf-8-sig"))))
    citations = {r["pmid"] for r in ledger if r["pmid"].isdigit()}
    assert len(citations) == 25 and len(ledger) == 30
    kinds = sorted({r["kind"] for r in ledger})
    sources = {"old": old_records,
               "v3_prefixed": lambda k: raw_records("HMDD_data/MDAv3.2/v3_", k),
               "unprefixed": lambda k: raw_records("faithful_repro/lit/cuilab_old/", k)}
    keys = {(r["mirna"], r["disease"], r["kind"]) for r in ledger}
    evidence = defaultdict(lambda: defaultdict(set))
    for name, records in sources.items():
        for k in kinds:
            for m, d, pmid in records(k):
                key = (m, d, k)
                if key in keys:
                    assert pmid.isdigit(), (name, key, pmid)
                    evidence[key][name].add(pmid)
    rows = []
    for r in ledger:
        records = evidence[r["mirna"], r["disease"], r["kind"]]
        union = set().union(*records.values())
        rows.append(dict(table=r["table"], row=int(r["listed_rank"]), mirna=r["mirna"], kind=r["kind"],
                         listed=r["pmid"], pmids={s: sorted(records[s]) for s in sources},
                         other_pmids=sorted(union - citations), same_listed=r["pmid"] in union))
    # Check the two v3 catalogs against the archived per-row crosswalk.
    with (HERE / "evidence/case-candidate-universes.csv").open(encoding="utf-8") as stream:
        for row, ref in zip(rows, csv.DictReader(stream), strict=True):
            assert (row["table"], row["row"], row["mirna"]) == (ref["table"], int(ref["rank"]), ref["mirna"])
            for s, col in (("v3_prefixed", "v3_raw_type_pmids"), ("unprefixed", "cuilab_unprefixed_type_pmids")):
                assert row["pmids"][s] == sorted(ref[col].split())
    counts = {}
    for t in ("5", "6"):
        group = [r for r in rows if r["table"] == t]
        counts[t] = {}
        for s in [*sources, "union"]:
            sets = [(set(r["pmids"][s]) if s in sources else set().union(*r["pmids"].values())) for r in group]
            counts[t][s] = dict(any=sum(bool(p) for p in sets),
                                listed=sum(r["listed"] in p for r, p in zip(group, sets)),
                                other=sum(bool(p - citations) for p in sets),
                                only_table_citations=sum(bool(p) and not (p - citations) for p in sets),
                                no_matching_record=sum(not p for p in sets))
    return dict(source_revision=SNAPSHOT, withheld_pmids=sorted(citations), counts=counts, rows=rows)


if __name__ == "__main__":
    write_json(HERE / "evidence/case-other-pmids.json", evaluate())
