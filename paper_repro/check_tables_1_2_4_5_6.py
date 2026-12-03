"""Recount typed tensors, rescore archived R4 draws, and verify the case ledger."""
import json
import tempfile
from pathlib import Path

import numpy as np
from r4_score_audit import verify_replay
from research_score import BUNDLE, HERE, digest, mean, read_json
from verify_release_protocols import rank_cases


def main():
    evidence = HERE / "evidence"
    protocol = read_json(evidence / "release-reproduction/protocols.json")
    report = {}
    for version, dataset in (("v20", "v2.0"), ("v32", "v3.2_ref_MDAv3.2-3")):
        path = HERE.parent / "faithful_repro/data" / f"{dataset}.npz"
        with np.load(path) as z, np.load(BUNDLE / f"{version}-labels.npz") as bundle:
            assert ((z["Y"] == 0) | (z["Y"] == 1)).all()
            truth = z["Y"].astype(bool)
            types = z["type_names"].tolist()
            np.testing.assert_array_equal(truth[..., [types.index(t) for t in bundle["channels"]]], bundle["labels"])
            np.testing.assert_array_equal(bundle["labels"].sum((0, 1)), protocol[version]["classes"])
        recorded = protocol[version]
        assert list(truth.shape) == recorded["shape"]
        multiplicity = truth.sum(2)
        pairs = int(np.count_nonzero(multiplicity))
        multi = int((multiplicity > 1).sum())
        assert (pairs, multi, int(truth.sum())) == (recorded["pairs"], recorded["multilabel_pairs"], recorded["triplets"])
        coverage = np.zeros(truth.shape, dtype=int)
        rows = []
        for f in range(5):
            points = evidence / f"table4-{version}/r4-fold{f}-seed1234.npz"
            metadata = read_json(points.with_suffix(".json"))
            assert digest(points) == metadata["scores_sha256"] and digest(path) == metadata["input_sha256"]
            with np.load(points) as arrays:
                np.add.at(coverage, tuple(arrays["test"].T), 1)
                assert len(arrays["test_negs"]) == 10
                rows.append(verify_replay(f, arrays, metadata, truth))
        np.testing.assert_array_equal(coverage, truth)
        report[version] = dict(shape=truth.shape, pairs=pairs, multilabel=multi,
                               type_counts=dict(zip(types, truth.sum((0, 1)).tolist())), table4=mean(rows))
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        cases = rank_cases(folder)
        ledger = evidence / "release-reproduction/case-ledger.csv"
        assert (folder / ledger.name).read_text(encoding="utf-8") == ledger.read_text(encoding="utf-8")
        assert json.loads(json.dumps(cases)) == protocol["case_studies"]
    report["cases"] = {d: [[row["mirna_overlap"], row["exact"]] for mask in masks.values() for row in mask.values()]
                       for d, masks in cases["rankings"].items()}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
