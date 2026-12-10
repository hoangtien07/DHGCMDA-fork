"""Run recovered SPLD CV_type scoring on three frozen v3.2 prediction sets."""
import sys
from fractions import Fraction
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from research_score import BUNDLE, HERE, SEEDS, SPLD, digest, harmonic, mean, read_json, read_npz, write_json
from clean_protocol import load_module


def main():
    manifest = read_json(BUNDLE / "manifest.json")["files"]

    def checked(name):
        path = BUNDLE / name
        assert digest(path) == manifest[path.relative_to(HERE.parent).as_posix()]
        return read_npz(path)

    labels = checked("v32-labels.npz")
    native_order = ["target", "circulation", "epigenetics", "genetics", "tissue"]
    columns = [labels["channels"].tolist().index(c) for c in native_order]
    truth = labels["labels"][:, :, columns].astype(bool)
    expected_ids = np.argwhere(truth.any(axis=2))
    assert len(expected_ids) == 8735 and truth.sum() == 11748
    sys.path[:0] = [str(SPLD.parent), str(SPLD.parent / "method")]
    experiments = load_module(SPLD, "recovered_spld_experiments").Experiments
    target = np.array([0.6219, 0.4624, 0.5304])  # Table 3, HMDD v3.2, SPLD row
    result = {}
    for seed in SEEDS:
        scores_by_id = np.full(truth.shape, np.nan)
        ordered, folds = [], []
        for k in range(1, 6):
            data = checked(f"v32-{seed}-{k}.npz")
            pairs, scores = data["test_pos"], data["spld_test"][:, columns]
            assert pairs.shape == (1747, 2) and scores.shape == (1747, 5) and np.isfinite(scores).all()
            ix = tuple(pairs.T)
            scores_by_id[ix] = scores
            ordered.append(pairs)
            y = truth[ix]
            support = y.sum(1)
            assert support.min() > 0
            pred = np.argsort(scores, axis=1)[:, -1]
            hit = y[np.arange(len(y)), pred]
            p = int(hit.sum()) / len(y)
            micro = int(hit.sum()) / int(support.sum())
            pair = float(np.mean(hit / support))
            folds.append(dict(fold=k, pairs=len(y), labels=int(support.sum()), hits=int(hit.sum()),
                              ties=int(((scores == scores.max(1, keepdims=True)).sum(1) > 1).sum()),
                              metrics=dict(precision=p, micro_recall=micro, pair_recall=pair,
                                           f1_micro=harmonic(p, micro), f1_pair=harmonic(p, pair))))
        ids = np.concatenate(ordered)
        np.testing.assert_array_equal(np.unique(ids, axis=0), expected_ids)
        # Preserve the recovered CV_type scoring loop. Only frozen IDs and predictions
        # matter here; the model callback ignores its freshly constructed training inputs.
        stub = SimpleNamespace(type_tensor=truth, mi_sim=np.eye(411), dis_sim=np.eye(271))
        evaluator = experiments(stub, r=4, alpha=2, beta=2, lam_t=.001, lam_c=.3)
        evaluator.model = lambda: lambda *args, **kwargs: scores_by_id
        with patch.object(np.random, "shuffle", lambda indices: np.copyto(indices, ids)):
            native = evaluator.CV_type()
        metrics = mean([row["metrics"] for row in folds])
        np.testing.assert_allclose(native, [metrics[k] for k in ("precision", "micro_recall", "pair_recall")],
                                   atol=1e-14, rtol=0)
        differences = {}
        for name, recall, f1 in (("micro", "micro_recall", "f1_micro"), ("pair", "pair_recall", "f1_pair")):
            delta = np.array([metrics["precision"], metrics[recall], metrics[f1]]) - target
            differences[name] = dict(delta_prf=delta.tolist(), within_01=(abs(delta) <= .1).tolist())
        result[seed] = dict(folds=folds, mean=metrics, recovered_outputs=native.tolist(), comparison=differences)
    # On one pooled pass, a single integer determines all three micro-based metrics.
    pairs, total_labels = len(expected_ids), int(truth.sum())
    targets = [Fraction(str(x)) for x in target]
    half_digit = Fraction(1, 20000)
    feasible = []
    for hits in range(pairs + 1):
        precision = Fraction(hits, pairs)
        if abs(precision - targets[0]) >= half_digit:
            continue
        values = [precision, Fraction(hits, total_labels), Fraction(2*hits, pairs + total_labels)]
        if all(abs(v - t) < half_digit for v, t in zip(values, targets)):
            feasible.append(dict(hits=hits, prf=[float(v) for v in values]))
    write_json(HERE / "evidence/table3-v32/spld-frozen-scorers.json",
               dict(paper_prf=target.tolist(), channel_order=native_order,
                    evaluator_sha256=digest(SPLD), seeds=result,
                    pooled_micro_matches_at_four_decimals=feasible))


if __name__ == "__main__":
    main()
