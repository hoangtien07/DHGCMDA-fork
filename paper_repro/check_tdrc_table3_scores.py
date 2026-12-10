"""Apply TDRC's original CV_type evaluator to frozen local out-of-fold scores."""
import hashlib
import json
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from clean_protocol import load_frozen_fold, load_module
from prepare_v32 import ROOT, RELEASE_TYPES, sha


def main():
    folder = ROOT / "paper_repro/runs/cpu"
    all_scores = np.full((411, 271, 5), np.nan)
    ordered_ids, rows = [], []
    for fold in range(1, 6):
        stem = f"v3.2_spld_paper-42-fold{fold}"
        directory = folder/"clean_baselines"/(stem+"-tdrc")
        truth, _, parts, split_hash = load_frozen_fold("v3.2_spld_paper", 42, fold, runs=folder)
        record = json.loads((directory/"completion.json").read_bytes())
        assert sha(directory/"scores.npz") == record["scores_sha256"] and split_hash == record["split_sha256"]
        with np.load(directory/"scores.npz") as z:
            ids = parts["test_pos"]
            order = np.concatenate([parts[k] for k in ("val_pos","val_neg","test_pos","test_neg")])
            np.testing.assert_array_equal(z["pairs"], order)
            start = len(parts["val_pos"])+len(parts["val_neg"])
            scores = z["scores"][start:start+len(ids)]
        ix = tuple(ids.T)
        assert np.isnan(all_scores[ix]).all() and np.isfinite(scores).all()
        all_scores[ix] = scores
        ordered_ids.append(ids)
        y = truth[ix]
        n_labels = y.sum(1)
        assert len(ids) == 1747 and n_labels.min() > 0
        pred = scores.argsort(axis=1)[:, -1]  # same tie handling as the native evaluator
        hits = y[np.arange(len(ids)), pred]
        class_hits = np.bincount(pred, weights=hits, minlength=5)
        p, r = int(hits.sum())/len(ids), int(hits.sum())/int(n_labels.sum())
        historical_hits = int(y[np.arange(len(ids)), scores.argmax(1)].sum())
        assert historical_hits/len(ids) == record["outer_test"]["tdrc_top1_precision"]
        rows.append(dict(fold=fold, pairs=len(ids), labels=int(n_labels.sum()), hits=int(hits.sum()),
                         tied_top=int(((scores == scores.max(1, keepdims=True)).sum(1)>1).sum()), argmax_hits=historical_hits,
                         precision=float(p), micro_recall=float(r), derived_f1=float(2*p*r/(p+r)),
                         recall_per_pair=float((hits/n_labels).mean()),
                         recall_per_class=float(np.mean(class_hits / y.sum(0))),
                         split_sha256=record["split_sha256"], scores_sha256=record["scores_sha256"]))
    ids = np.concatenate(ordered_ids)
    assert len(ids) == len(np.unique(ids, axis=0)) == int(truth.any(2).sum()) == 8735

    # Feed the archived code the observed folds and OOF scores; bypass only its fitting and shuffle.
    source = ROOT/"baselines/TDRC/experiments.py"
    sys.path.insert(0, str(source.parent))
    experiments = load_module(source, "tdrc_experiments").Experiments
    stub = SimpleNamespace(type_tensor=truth, dis_sim=None, get_functional_sim=lambda train: [[0.]])
    evaluator = experiments(stub, r=1, alpha=1, beta=1, lam=1)
    evaluator.model = lambda: lambda *args, **kwargs: all_scores
    with patch.object(np.random, "shuffle", lambda arr: np.copyto(arr, ids)):
        native = evaluator.CV_type()
    np.testing.assert_allclose(native, [np.mean([r[k] for r in rows]) for k in ("precision","micro_recall")],
                               atol=1e-14, rtol=0)
    report = dict(dataset="v3.2_spld_paper", channel_order=RELEASE_TYPES, seed=42, folds=rows, native_precision_recall=native.tolist(),
                  native_evaluator_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  mean={k:np.mean([row[k] for row in rows]) for k in
                        ("precision","micro_recall","derived_f1","recall_per_pair","recall_per_class")})
    path = ROOT/"paper_repro/evidence/table3-v32/tdrc-frozen-scorers.json"
    path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
