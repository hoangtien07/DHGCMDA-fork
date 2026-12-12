"""Rebuild the KNN graphs during triplet training on the five-epoch HGT schedule."""
import argparse

import numpy as np

from check_v32_hgt_cadence import load_run
from check_v32_knn_interpretations import incidence, row_cosine
from check_v32_native_triplet import DATA, OUT, array_hash, inputs, run
from research_score import mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS, score_checkpoint


class AugmentedKNN:
    def __init__(self):
        self.active = ()
        self.events = []
        self.initial = None
        self.original = ()
        self.forward_epochs = []

    def observe(self, epoch, graphs):
        self.forward_epochs.append(epoch)
        if not self.active:
            if self.initial is None:
                self.initial = list(map(array_hash, graphs))
                self.original = tuple(graphs)
            assert epoch <= 5 and list(map(array_hash, graphs)) == self.initial
            return
        assert all(a is b for a, b in zip(graphs, self.active, strict=True))
        event = self.events[-1]
        assert 1 <= epoch - event["epoch"] <= 5
        event["training_forwards"].append(epoch)

    def rebuild(self, epoch, association, mirna, disease, kernel):
        assert epoch == self.forward_epochs[-1] == 5 * (1 + len(self.events))
        event = dict(epoch=epoch, training_forwards=[])
        graphs = []
        for name, matrix, target in (("mirna", mirna, association), ("disease", disease, association.T)):
            s = matrix.detach().numpy()
            np.testing.assert_allclose(s, s.T, rtol=0, atol=1e-6)
            assert s.shape == (len(target), len(target))
            features = np.column_stack((target.numpy(), s))
            h, ties = incidence(row_cosine(features), k=13)
            g = kernel._generate_G_from_H(h)
            assert np.isfinite(g.numpy()).all()
            event[name] = dict(reconstruction=array_hash(s), incidence=array_hash(h), propagation=array_hash(g),
                               tied_centers=ties)
            graphs.extend((g, g))
        self.events.append(event)
        self.active = tuple(graphs)
        return self.active

    def audit(self):
        assert self.forward_epochs == list(range(1, 31))
        assert len(self.events) == 6
        for event in self.events:
            e = event["epoch"]
            assert event["training_forwards"] == list(range(e + 1, min(e + 5, 30) + 1))
        return dict(initial_graphs=self.initial, updates=self.events, evaluated_graph_epochs=[10, 20, 30],
                    rule="Scalar fit labels concatenated with decoder similarity rows; cosine, 13 other "
                         "nodes plus center, equal graph for both views on each axis; no min-max rescaling.")


def compare(index=0):
    _, labels, fold, _, _, native, pairs, lookup, contract = inputs(index)
    control, a = load_run(f"native-hgt-five-fold{index}")
    updated, b = load_run(f"native-knn-five-fold{index}")
    for key in ("seed", "fit_target_sha256", "fit_counts", "fit_weights", "fit_negative_ids", "config_sha256",
                "split_sha256", "native_sha256", "view_sha256", "knn_input_sha256", "graph_epochs",
                "release_channels", "source_channels", "parameters", "hgt_layers"):
        assert control[key] == updated[key], key
    assert [k for k, v in control["code_sha256"].items() if v != updated["code_sha256"][k]] == ["main_experiments_hetero1.py"]
    assert contract["split_sha256"] == updated["split_sha256"] and labels[tuple(fold["test"].T)].all()
    measured = {}
    for epoch in (10, 30):
        key = f"epoch{epoch}"
        results = {}
        for arm, meta, scores in (("static", control, a), ("refreshed", updated, b)):
            np.testing.assert_array_equal(pairs, scores["pairs"])
            validation, pools = score_checkpoint(scores[key], pairs, lookup, fold, native)
            assert validation == meta["metrics"][key]["validation"]
            results[arm] = {pool: {metric: pools[pool][metric] for metric in PAPER} for pool in POOLS}
            for pool in POOLS:
                for metric, value in results[arm][pool].items():
                    np.testing.assert_allclose(value, meta["metrics"][key][pool][metric], atol=1e-12, rtol=0)
        results["difference"] = {p: {m: results["refreshed"][p][m] - results["static"][p][m]
                                     for m in PAPER} for p in POOLS}
        val, pools = score_checkpoint(b[f"static_eval{epoch}"], pairs, lookup, fold, native)
        results["refreshed_training_static_inference"] = {
            p: {m: pools[p][m] for m in PAPER} for p in POOLS}
        results["static_inference_validation_threshold"] = val["threshold"]
        measured[key] = results
    return dict(epochs=measured, test_positives=len(fold["test"]), split_sha256=contract["split_sha256"],
                control_sha256=control["scores_sha256"], refreshed_sha256=updated["scores_sha256"])


def summarize():
    rows, held_out = [], []
    rule = read_json(OUT / "native-knn-five-fold0.json")["knn_refresh"]["rule"]
    for index in range(5):
        row = compare(index)
        assert row == read_json(OUT / f"native-knn-five-fold{index}-comparison.json")
        meta = read_json(OUT / f"native-knn-five-fold{index}.json")
        trace = meta["knn_refresh"]
        epochs = list(range(5, 31, 5))
        assert [e["epoch"] for e in trace["updates"]] == epochs
        assert meta["graph_epochs"] == [0, *epochs] and meta["seed"] == 1234 + index
        assert trace["evaluated_graph_epochs"] == [10, 20, 30] and trace["rule"] == rule
        for e in trace["updates"]:
            assert e["training_forwards"] == list(range(e["epoch"] + 1, min(e["epoch"] + 6, 31)))
        with np.load(OUT / f"r4-fold{index}-seed1234.npz") as archive:
            held_out.append(archive["test"])
        rows.append(row)
    with np.load(DATA) as z:
        observed = np.sort(np.ravel_multi_index(np.vstack(held_out).T, z["Y"].shape))
        np.testing.assert_array_equal(observed, np.flatnonzero(z["Y"]))
    summaries = {}
    for group, folds in (("all_five", rows), ("follow_up_four", rows[1:])):
        summaries[group] = {}
        for epoch in ("epoch10", "epoch30"):
            summaries[group][epoch] = {}
            for pool in POOLS:
                values = [f["epochs"][epoch] for f in folds]
                arms = {arm: mean([r[arm][pool] for r in values])
                        for arm in ("static", "refreshed_training_static_inference", "refreshed")}
                contrasts = {}
                for label, left, right in (
                    ("combined", "refreshed", "static"),
                    ("switch_at_inference", "refreshed", "refreshed_training_static_inference"),
                    ("with_original_at_inference", "refreshed_training_static_inference", "static"),
                ):
                    deltas = [{m: r[left][pool][m] - r[right][pool][m] for m in PAPER} for r in values]
                    contrasts[label] = dict(mean=mean(deltas), by_fold=deltas,
                                            positive_folds={m: sum(d[m] > 0 for d in deltas) for m in PAPER})
                summaries[group][epoch][pool] = dict(arms=arms, contrasts=contrasts)
    return dict(positives=len(observed), rule=rule, summaries=summaries,
                aggregation="Equal weights for ten draws in each fold and then equal fold weights. "
                            "Fold order is 0..4 for all_five, 1..4 for follow_up_four.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--score-only", action="store_true")
    modes.add_argument("--summary", action="store_true", help="verify and summarize the five saved comparisons")
    parser.add_argument("--fold", type=int, choices=range(5))
    cli = parser.parse_args()
    if cli.summary:
        if cli.fold is not None:
            parser.error("--summary covers all five folds")
        write_json(OUT / "native-knn-five-cv.json", summarize())
    else:
        index = cli.fold or 0
        if not cli.score_only:
            run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN())
        write_json(OUT / f"native-knn-five-fold{index}-comparison.json", compare(index))
