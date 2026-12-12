"""Rebuild the KNN graphs during fold-0 training on the five-epoch HGT schedule."""
import argparse

import numpy as np

from check_v32_hgt_cadence import load_run
from check_v32_knn_interpretations import incidence, row_cosine
from check_v32_native_triplet import OUT, array_hash, inputs, run
from research_score import write_json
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


def compare():
    _, labels, fold, _, _, native, pairs, lookup, contract = inputs(0)
    control, a = load_run("native-hgt-five-fold0")
    updated, b = load_run("native-knn-five-fold0")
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score-only", action="store_true")
    if not parser.parse_args().score_only:
        run(False, fixed_hgt=True, knn_refresh=AugmentedKNN())
    write_json(OUT / "native-knn-five-fold0-comparison.json", compare())
