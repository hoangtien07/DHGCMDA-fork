"""Score the four trained K* arms on identical IDs and bound selection of their Top-1 labels."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, recall_score

from check_v20_view_routing import digest, write_json

ROOT = Path(__file__).resolve().parent / "evidence"
OUT = ROOT / "v32-optimizer"


def score_paths(number):
    adam4 = OUT / f"fold{number}-adam-four-heads"
    adam8 = OUT / f"fold{number}-adam"
    adamw4 = ROOT / "type-graph" / f"fold{number}-four-heads"
    return {
        "8-AdamW": (ROOT / f"cpu-plan/v32-K_star-1234-cpu/fold_{number}.npz",
                    ROOT / "type-graph" / f"fold{number}-A.json"),
        "4-AdamW": (adamw4.with_suffix(".npz"), adamw4.with_suffix(".json")),
        "8-Adam": (adam8.with_suffix(".npz"), OUT / f"fold{number}-step650.json"),
        "4-Adam": (adam4.with_suffix(".npz"), adam4.with_suffix(".json")),
    }


def summarize():
    rows = []
    seen = set()
    joint_sum = Fraction(0)
    oracle_sum = Fraction(0)
    for number in (1, 2):
        paths = score_paths(number)
        arms, choices = {}, {}
        with np.load(paths["8-AdamW"][0]) as ref:
            y = ref["truth_pos"]
            ids = set(map(tuple, ref["test_pos"].tolist()))
            assert len(ids) == len(y) == 1571 and seen.isdisjoint(ids)
            seen.update(ids)
            with np.load(ROOT / "type-graph" / f"fold{number}-A.npz") as saved:
                fit = saved["fit_ids"]
            assert len(fit) == 6284 and ids.isdisjoint(map(tuple, fit.tolist()))
            for name, (path, evidence) in paths.items():
                audit = json.loads(evidence.read_bytes())
                assert audit.get("optimizer_steps", audit.get("steps")) == 650
                with np.load(path) as data:
                    for key in ("test_pos", "test_neg", "truth_pos", "truth_neg"):
                        np.testing.assert_array_equal(data[key], ref[key])
                    if "fit_pos" in data:
                        np.testing.assert_array_equal(data["fit_pos"], fit)
                    for key, record in audit["arrays"].items():
                        assert digest(data[key]) == record["sha256"]
                    scores = data["score_pos"]
                    assert scores.shape == (1571, 6) and np.isfinite(scores).all()
                    choice = scores[:, 1:].argmax(1) + 1
                cm = confusion_matrix(y, choice, labels=range(1, 6))
                tp, support = cm.diagonal(), cm.sum(axis=1)
                assert (support > 0).all()
                rate = sum(Fraction(int(h), int(n)) for h, n in zip(tp, support)) / 5
                p = np.mean(choice == y)
                r = float(rate)
                f = 2*p*r / (p+r)
                np.testing.assert_allclose(recall_score(y, choice, average="macro"), r, atol=1e-15, rtol=0)
                logged = audit.get("replayed_top1")
                if logged is None:
                    logged = {"top1_" + k: audit["scores"]["adam"][k] for k in ("precision", "recall", "f1")}
                np.testing.assert_allclose([logged["top1_"+k] for k in ("precision","recall","f1")],
                                           [p,r,f], rtol=0, atol=1e-14)
                arms[name] = dict(precision=p, recall=r, f1=f, tp=tp.tolist())
                choices[name] = choice
                if name == "4-Adam":
                    joint_sum += rate
        hit = np.stack([pred == y for pred in choices.values()])
        any_hit = hit.any(axis=0)
        oracle_tp = [int(any_hit[y == c].sum()) for c in range(1, 6)]
        oracle = sum(Fraction(h, int(n)) for h, n in zip(oracle_tp, support)) / 5
        oracle_sum += oracle
        r4 = arms["4-Adam"]["recall"] - arms["4-AdamW"]["recall"]
        r8 = arms["8-Adam"]["recall"] - arms["8-AdamW"]["recall"]
        rows.append(dict(fold=number, support=support.tolist(), arms=arms,
                         adam_effect_at_four_heads=r4, adam_effect_at_eight_heads=r8,
                         interaction_in_recall=r4-r8, oracle_tp=oracle_tp, oracle_recall=float(oracle),
                         all_wrong=int((~any_hit).sum()),
                         correct_only_with_four_head_adam=int(((choices["4-Adam"] == y) & (hit.sum(axis=0) == 1)).sum())))
    output = dict(unique_positive_test_ids=len(seen), folds=rows, threshold=0.84205,
                  four_head_adam_five_fold_upper=float((joint_sum+3)/5),
                  oracle_five_fold_upper=float((oracle_sum+3)/5))
    write_json(OUT / "head-optimizer-summary.json", output)
    return output


if __name__ == "__main__":
    print(json.dumps(summarize(), indent=2))
