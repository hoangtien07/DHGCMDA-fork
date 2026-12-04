"""Compare archived K* CPU/CUDA predictions and bound selection among saved top labels."""
import io
import json
from fractions import Fraction

import numpy as np

from audit_release import git
from v32_runs import top1_five_types

REV = "1e5cb0aca5940877e713fce039c483c2cae7f15f"
RUNS = {"K_cpu": "evidence/cpu-plan/v32-K_star-1234-cpu",
        "K_cuda": "runs/v32-K_star-1234-cuda",
        "T_cpu": "evidence/cpu-plan/v32-T_star-1234-cpu"}


def saved(profile, filename):
    return git("show", f"{REV}:paper_repro/{RUNS[profile]}/{filename}")


def run():
    configs = {p: json.loads(saved(p, "config.json")) for p in RUNS}
    c, g = configs["K_cpu"], configs["K_cuda"]
    assert c["release"] == g["release"] and c["exist_weight"] == g["exist_weight"]
    assert c["type_weight"] == g["type_weight"]
    for key in ("dataset_sha256", "profile", "variant", "diagnostic"):
        assert c["input_manifest"][key] == g["input_manifest"][key]
    assert c["args"].keys() == g["args"].keys()
    assert {k for k in c["args"] if c["args"][k] != g["args"][k]} == {"device", "data_path"}
    rows = []
    seen = set()
    for fold in range(1, 6):
        top, recalls = {}, {}
        for p in RUNS:
            with np.load(io.BytesIO(saved(p, f"fold_{fold}.npz"))) as ref:
                ids_labels = [ref[k] for k in ("test_pos", "test_neg", "truth_pos", "truth_neg")]
                if p == "K_cpu":
                    fixed = ids_labels
                else:
                    for actual, expected in zip(ids_labels, fixed, strict=True):
                        np.testing.assert_array_equal(actual, expected)
                scores = ref["score_pos"]
                y = ref["truth_pos"].ravel()
                recalls[p] = top1_five_types(y, scores)["top1_recall"]
                top[p] = scores[:, 1:].argmax(axis=1) + 1
        positive = set(map(tuple, fixed[0]))
        assert len(positive) == len(y) == 1571 and seen.isdisjoint(positive)
        seen.update(positive)
        attainable = np.any([labels == y for labels in top.values()], axis=0)
        support = np.bincount(y.astype(int), minlength=6)[1:]
        hits = np.bincount(y[attainable].astype(int), minlength=6)[1:]
        ceiling = sum(Fraction(int(h), int(n)) for h, n in zip(hits, support))/5
        rows.append(dict(fold=fold, cpu_cuda_changed_top1=int((top["K_cpu"] != top["K_cuda"]).sum()),
                         support=support.tolist(), oracle_hits=hits.tolist(),
                         recalls=recalls, oracle_recall=float(ceiling)))
    means = {p: float(np.mean([r["recalls"][p] for r in rows])) for p in RUNS}
    for p in RUNS:
        done = json.loads(saved(p, "completion.json"))
        assert abs(means[p]-done["top1_five_types"]["top1_recall"]) < 1e-12
    return dict(revision=REV, runs=RUNS, distinct_positive_pairs=len(seen), folds=rows,
                changed_top1_total=sum(r["cpu_cuda_changed_top1"] for r in rows), mean_recall=means,
                mean_oracle_recall=float(np.mean([r["oracle_recall"] for r in rows])))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
