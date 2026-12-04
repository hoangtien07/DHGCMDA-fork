"""Upper bounds for top-15 typed case hits when within-type rankings stay fixed."""
import csv
import hashlib
import io
import json
import re
from itertools import combinations, product

import numpy as np

from check_release_anchors import HERE, ROOT, git, names_by_id, triplets
from prepare_v32 import RELEASE_TYPES

SOURCE = "fcf3dbd"
TYPES = RELEASE_TYPES[:4]
K = 15


def bounds(scores, allowed, target):
    # Sort published rows first only when tied, yielding the best attainable prefix.
    prefix_hits, orders = [], []
    for t in range(4):
        ids = np.flatnonzero(allowed[:, t])
        order = ids[np.lexsort((ids, ~target[ids, t], -scores[ids, t]))]
        orders.append(order)
        prefix_hits.append(np.r_[0, target[order[:K], t].cumsum()])
    best = -1
    for a, b, c in product(range(K + 1), repeat=3):
        d = K - a - b - c
        if d < 0:
            continue
        quota = (a, b, c, d)
        hits = sum(int(h[q]) for h, q in zip(prefix_hits, quota))
        if hits > best:
            best, witness = hits, quota
    # Construct an actual global top 15 using one additive offset per type.
    adjusted = np.full(scores.shape, -np.inf)
    chosen = np.zeros(scores.shape, dtype=bool)
    for t, q in enumerate(witness):
        ids = orders[t]
        offset = scores[ids[q - 1], t] if q else scores[ids[0], t] + 1.
        adjusted[ids, t] = scores[ids, t] - offset
        chosen[ids[:q], t] = True
    assert chosen.sum() == K and adjusted[chosen].min() >= adjusted[~chosen].max()
    assert (chosen & target).sum() == best
    # Favorable ties also for the original unmodified scores.
    ids = np.flatnonzero(allowed.ravel())
    raw = ids[np.lexsort((ids, ~target.ravel()[ids], -scores.ravel()[ids]))[:K]]
    # Independently count the mandatory predecessors of any two published rows.
    required = []
    for m, t in np.argwhere(allowed & target):
        higher = np.flatnonzero(allowed[:, t] & (scores[:, t] > scores[m, t]))
        required.append({(j, t) for j in higher} | {(m, t)})
    slots_two = min(len(x | y) for x, y in combinations(required, 2))
    assert (best >= 2) == (slots_two <= K)
    return dict(eligible=int((allowed & target).sum()), raw_exact=int(target.ravel()[raw].sum()),
                upper_exact=best, witness_counts=list(witness), minimum_slots_for_two=slots_two)


def main():
    with (HERE / "evidence/release-reproduction/case-ledger.csv").open(encoding="utf-8") as f:
        ledger = list(csv.DictReader(f))
    paper = (ROOT / "_pdf_text/p34.txt").read_text(encoding="utf-8")
    assert [(r["mirna"], r["kind"]) for r in ledger] == re.findall(
        r"^(hsa-\S+)\s+(\w+)\s+(?:\d+|unconfirmed)\s*$", paper, re.MULTILINE)
    reverse = {name: i for i, name in names_by_id("miRNA name.xls").items()}
    diseases = names_by_id("disease name.xls")
    masks = {"all": (), "standard_unknown": triplets(""), "case_unknown": triplets("_forcasestudy")}
    paths = git("ls-tree", "-r", "--name-only", SOURCE, "results").decode().splitlines()
    tensors = [p for p in paths if p.endswith("/case_study_score.npy")]
    history = git("rev-list", "--objects", SOURCE, "--", "results/case_study_score.npy",
                  ":(glob)results/**/case_study_score.npy").decode().splitlines()
    blobs = {line.split()[0] for line in history if line.endswith("/case_study_score.npy")}
    assert blobs == {git("rev-parse", f"{SOURCE}:{p}").decode().strip() for p in tensors}
    result = {}
    for path in tensors:
        content = git("show", f"{SOURCE}:{path}")
        tensor = np.load(io.BytesIO(content))
        assert tensor.shape == (495, 383, 5) and np.isfinite(tensor).all()
        tables = {}
        for table in ("5", "6"):
            rows = [r for r in ledger if r["table"] == table]
            assert len(rows) == K
            disease_id, = {int(r["disease_id"]) for r in rows}
            scores = tensor[:, disease_id-1, 1:].astype(np.float64)
            target = np.zeros(scores.shape, dtype=bool)
            for r in rows:
                m = reverse.get(r["mirna"])
                assert diseases[disease_id] == r["disease"] and str(m or "") == r["mirna_id"]
                if m is not None:
                    target[m-1, TYPES.index(r["kind"])] = True
            tables[table] = {}
            for name, known in masks.items():
                allowed = np.ones(scores.shape, dtype=bool)
                for m, disease, t in known:
                    if disease == disease_id:
                        allowed[m-1, t-1] = False
                tables[table][name] = bounds(scores, allowed, target)
        result[path] = dict(sha256=hashlib.sha256(content).hexdigest(), tables=tables)
    print(json.dumps(dict(source=SOURCE, types=TYPES, tensors=result), indent=2))


if __name__ == "__main__":
    main()
