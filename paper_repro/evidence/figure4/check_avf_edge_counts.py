"""Bound round-2 edge overlap using only paired counts in the historical logs."""
import argparse
import json
from pathlib import Path
import re
from fractions import Fraction


ROOT = Path(__file__).resolve().parents[3]
LOGS = ROOT / "faithful_repro/logs"
EDGE_COUNTS = re.compile(r"^\s*ep (\d+) loss .* mm_edges (\d+) dd_edges (\d+) ")


def archived(suffix):
    folds = []
    epochs = {}
    path = LOGS / f"data_v2.0_protocol_type_seed_1234{suffix}.log"
    for line in path.read_text(encoding="utf-8").splitlines():
        match = EDGE_COUNTS.match(line)
        if match:
            epoch, mi, disease = map(int, match.groups())
            assert epoch not in epochs
            assert 0 <= mi <= 495 * 494 and 0 <= disease <= 383 * 382
            epochs[epoch] = mi, disease
        if line.startswith("FOLD "):
            _, index, data = line.split(" ", 2)
            assert int(index) == json.loads(data)["fold"] == len(folds)
            assert list(epochs) == [1, *range(50, max(epochs) + 1, 50)] and 50 in epochs
            folds.append(epochs)
            epochs = {}
    assert len(folds) == 5 and not epochs
    return folds


def upper(a, b):
    # The intersection contains at most min(a,b) edges, the union at least max(a,b).
    return Fraction(min(a, b), max(a, b)) if max(a, b) else Fraction(1)


def replay(data, split, cfg, fold):
    from unittest.mock import patch
    from trace_v20_avf import relation_ids, trainer

    class ReachedEpoch50(Exception):
        pass

    captured = []
    observed = 0
    edges = trainer.edges

    def inspect(a, sm, sd, theta):
        nonlocal observed
        output = edges(a, sm, sd, theta)
        observed += 1
        if observed == 1 + 50 // cfg.update_every:
            captured.extend(relation_ids(output, sm, sd))
            raise ReachedEpoch50
        return output

    trainer.seed_all(cfg.seed + fold)
    with patch.object(trainer, "edges", inspect):
        try:
            trainer.run_fold(data, split, cfg, "cpu", lambda message: None)
        except ReachedEpoch50:
            pass
    assert len(captured) == 2
    return captured


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Also rebuild the epoch-50 edges locally")
    args = parser.parse_args()
    full, concat = archived(""), archived("_ablation_no_avf")
    if args.replay:
        import numpy as np
        from trace_v20_avf import load_experiment
        data, _, cfg, splits = load_experiment()

    bounds = [[], []]
    for f, (a, b) in enumerate(zip(full, concat, strict=True)):
        assert a[1] == b[1] == (5386, 258)
        shared = sorted((a.keys() & b.keys()) - {1})
        for epoch in shared:
            for k in (0, 1):
                bounds[k].append(upper(a[epoch][k], b[epoch][k]))
        print("fold", f, "shared logged epochs", shared)
        if args.replay:
            x, y = (replay(data, splits[f], cfg[m], f) for m in ("none", "no_avf"))
        for k, kind in enumerate(("miRNA", "disease")):
            n, m = a[50][k], b[50][k]
            print("epoch50 archived", kind, n, m, "max Jaccard", f"{float(upper(n,m)):.6f}")
            if args.replay:
                edges1, edges2 = x[k], y[k]
                i = len(np.intersect1d(edges1, edges2))
                u = len(np.union1d(edges1, edges2))
                assert u == len(edges1) + len(edges2) - i
                exact = Fraction(i, u) if u else Fraction(1)
                assert exact <= upper(len(edges1), len(edges2))
                print("epoch50 local", kind, len(edges1), len(edges2), i, u, f"{float(exact):.6f}",
                      "above historical upper bound", exact > upper(n, m))
    for kind, values in zip(("miRNA", "disease"), bounds, strict=True):
        print(kind, "over all shared logged updates:", len(values), "different counts",
              sum(v < 1 for v in values), "max Jaccard < 0.5", sum(v < Fraction(1, 2) for v in values))


if __name__ == "__main__":
    main()
