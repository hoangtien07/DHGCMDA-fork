"""Replay the fork's six saved case lists and trace their exposure to the fit labels."""
import csv
import io

import numpy as np

from audit_release import DATASET, HERE, REVISION, git
from check_case_rank_bounds import SOURCE, TYPES
from check_release_anchors import names_by_id, release_file


RUNS = [
    ("a4f5c11", "case_study", "results/snapshot_phaseBC_w0.3"),
    ("5eb4a66", "case_study_w0.1", "results/snapshot_planC_w0.1"),
    ("e7be314", "phase_d_casestudy", "results"),
]
STANDARD = "multi_all_mirna_disease_pairs_without_negative.csv"


def exposure(selected, fit, known):
    return (sum((m, d) in fit for m, d, t in selected),
            sum(key in known for key in selected),
            sum(fit.get((m, d)) == t for m, d, t in selected))


def main():
    names = names_by_id("miRNA name.xls")
    diseases = names_by_id("disease name.xls")
    data = release_file(STANDARD)
    triples = np.loadtxt(io.BytesIO(data), delimiter=",", dtype=int)
    known = set(map(tuple, triples))
    # The historical loader assigns each row in file order. Last type wins.
    fit = {(m, d): t for m, d, t in triples}
    assert len(known) == len(triples) == 1679 and len(fit) == 1498
    assert "results/case_study_score.npy" not in git("ls-tree", "-r", "--name-only", REVISION).decode().splitlines()
    print("run table pair_seen triplet_seen scalar_match")
    with (HERE / "evidence/release-reproduction/case-ledger.csv").open(encoding="utf-8", newline="") as source:
        ledger = list(csv.DictReader(source))
    for table in ("5", "6"):
        published = [(int(row["mirna_id"]), int(row["disease_id"]), TYPES.index(row["kind"]) + 1)
                     for row in ledger if row["table"] == table and row["mirna_id"]]
        print("paper", table, *exposure(published, fit, known))
    for rev, log_name, folder in RUNS:
        log_bytes = git("show", f"{rev}:logs/{log_name}.log")
        log = log_bytes.decode("utf-16" if log_bytes.startswith(b"\xff\xfe") else "utf-8")
        for marker in [f"{STANDARD}: (1679, 3)", "Total nonzero associations: 1498",
                       "Sampled negative: 14980", "Epoch 650:", "Training done in", "Cached score to"]:
            assert marker in log, (rev, marker)
        assert "Loading cached score from" not in log
        assert git("show", f"{rev}:{DATASET}/{STANDARD}") == data
        for filename in ("miRNA name.xls", "disease name.xls"):
            assert git("show", f"{rev}:{DATASET}/{filename}") == release_file(filename)
        tensor_bytes = git("show", f"{rev}:results/case_study_score.npy")
        assert tensor_bytes == git("show", f"{SOURCE}:{folder}/case_study_score.npy")
        tensor = np.load(io.BytesIO(tensor_bytes))
        for table, disease, label in [(5, 50, "breast"), (6, 59, "hcc")]:
            assert f"idx={disease-1}, name='{diseases[disease]}'" in log
            scores = tensor[:, disease - 1, 1:]
            ranked = np.argsort(-scores.max(axis=1))[:15]
            csv_bytes = git("show", f"{rev}:results/case_study_{label}.csv")
            assert csv_bytes == git("show", f"{SOURCE}:{folder}/case_study_{label}.csv")
            rows = list(csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig"))))
            assert len(rows) == len(ranked) == 15
            selected = []
            for rank, (m, row) in enumerate(zip(ranked, rows), 1):
                t = int(scores[m].argmax())
                assert (int(row["rank"]), row["miRNA_name"], row["predicted_type"], float(row["score"])) == (
                    rank, names[m + 1], TYPES[t], float(scores[m, t]))
                selected.append((m + 1, disease, t + 1))
            print(rev, table, *exposure(selected, fit, known))


if __name__ == "__main__":
    main()
