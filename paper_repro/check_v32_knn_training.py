"""Rebuild the KNN graphs during triplet training on the five-epoch HGT schedule."""
import argparse

import numpy as np

from check_v32_hgt_cadence import load_run
from check_v32_knn_interpretations import incidence, row_cosine
from check_v32_native_triplet import DATA, OUT, array_hash, inputs, run
from research_score import mean, read_json, write_json
from summarize_v32_native_triplet import PAPER, POOLS, score_checkpoint


class AugmentedKNN:
    def __init__(self, hold_first=False):
        self.hold_first = hold_first
        self.run_name = "native-knn-hold-first" if hold_first else "native-knn-five"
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
        if self.hold_first and self.active:
            for axis, matrix, graph in (("mirna", mirna, self.active[0]), ("disease", disease, self.active[2])):
                event[axis] = dict(reconstruction=array_hash(matrix.detach()), propagation=array_hash(graph))
                assert event[axis]["propagation"] == self.events[0][axis]["propagation"]
            event["retained_from_epoch"] = 5
            self.events.append(event)
            return self.active
        graphs = []
        for name, matrix, target in (("mirna", mirna, association), ("disease", disease, association.T)):
            s = matrix.detach().numpy()
            np.testing.assert_allclose(s, s.T, rtol=0, atol=1e-6)
            assert s.shape == (len(target), len(target))
            features = np.column_stack((target.numpy(), s))
            if not np.isfinite(features).all():
                raise ValueError(f"Non-finite KNN features at epoch {epoch} on {name}")
            zero_rows = np.flatnonzero(~features.any(axis=1))
            h, ties = incidence(row_cosine(features), k=13)
            g = kernel._generate_G_from_H(h)
            assert np.isfinite(g.numpy()).all()
            event[name] = dict(reconstruction=array_hash(s), incidence=array_hash(h), propagation=array_hash(g),
                               tied_centers=ties)
            if len(zero_rows):
                event[name]["zero_feature_rows"] = zero_rows.tolist()
            graphs.extend((g, g))
        self.events.append(event)
        self.active = tuple(graphs)
        return self.active

    def audit(self, stop=30):
        assert self.forward_epochs == list(range(1, stop + 1))
        assert len(self.events) == stop // 5
        for event in self.events:
            e = event["epoch"]
            assert event["training_forwards"] == list(range(e + 1, min(e + 5, stop) + 1))
        return dict(initial_graphs=self.initial, updates=self.events, evaluated_graph_epochs=list(range(10, stop + 1, 10)),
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


def compare_hold_first(index):
    _, _, fold, _, _, native, pairs, lookup, contract = inputs(index)
    periodic, updated = load_run(f"native-knn-five-fold{index}")
    first, held = load_run(f"native-knn-hold-first-fold{index}")
    for field in ("release", "code_sha256", "config_sha256", "seed", "parameters", "hgt_layers",
                  "split_sha256", "native_sha256", "fit_target_sha256", "fit_negative_ids", "fit_weights",
                  "view_sha256", "knn_input_sha256", "release_channels", "source_channels", "graph_epochs"):
        assert first[field] == periodic[field], field
    assert contract["split_sha256"] == first["split_sha256"]
    a, b = first["knn_refresh"], periodic["knn_refresh"]
    assert a["initial_graphs"] == b["initial_graphs"] and a["updates"][0] == b["updates"][0]
    assert first["graph_epochs"] == list(range(0, 31, 5))
    for fixed, rebuilt in zip(a["updates"][1:], b["updates"][1:], strict=True):
        assert fixed["retained_from_epoch"] == 5 and fixed["epoch"] == rebuilt["epoch"]
        for axis in ("mirna", "disease"):
            original = a["updates"][0][axis]["propagation"]
            assert fixed[axis]["propagation"] == original
            assert rebuilt[axis]["propagation"] != original
            if fixed["epoch"] == 10:
                assert fixed[axis]["reconstruction"] == rebuilt[axis]["reconstruction"]
    for archive in (held, updated):
        np.testing.assert_array_equal(archive["pairs"], pairs)
    np.testing.assert_array_equal(held["static_eval10"], updated["static_eval10"])
    epochs = {}
    for epoch in (10, 30):
        key = f"epoch{epoch}"
        arms = {}
        for label, meta, archive in (("hold_first", first, held), ("periodic", periodic, updated)):
            validation, pools = score_checkpoint(archive[key], pairs, lookup, fold, native)
            assert validation == meta["metrics"][key]["validation"]
            arms[label] = {p: {m: pools[p][m] for m in PAPER} for p in POOLS}
            for p in POOLS:
                for m in PAPER:
                    np.testing.assert_allclose(pools[p][m], meta["metrics"][key][p][m], rtol=0, atol=1e-12)
        arms["periodic_minus_hold_first"] = {
            p: {m: arms["periodic"][p][m] - arms["hold_first"][p][m] for m in PAPER} for p in POOLS}
        epochs[key] = arms
    return dict(fold=index, seed=first["seed"], test_positives=len(fold["test"]), epochs=epochs,
                split_sha256=first["split_sha256"], hold_first_scores_sha256=first["scores_sha256"],
                periodic_scores_sha256=periodic["scores_sha256"],
                epoch10_common_initial_knn_scores_identical=True)


def summarize_hold_first():
    rows, test_ids = [], []
    for index in range(5):
        row = compare_hold_first(index)
        assert row == read_json(OUT / f"native-knn-hold-first-fold{index}-comparison.json")
        rows.append(row)
        with np.load(OUT / f"r4-fold{index}-seed1234.npz") as split:
            test_ids.append(split["test"])
    with np.load(DATA) as z:
        observed = np.ravel_multi_index(np.vstack(test_ids).T, z["Y"].shape)
        np.testing.assert_array_equal(np.sort(observed), np.flatnonzero(z["Y"]))
    groups = {}
    for name, group in (("all_five", rows), ("follow_up_four", rows[1:])):
        epochs = {}
        for key in ("epoch10", "epoch30"):
            pools = {}
            for pool in POOLS:
                pools[pool] = {arm: mean([r["epochs"][key][arm][pool] for r in group])
                               for arm in ("hold_first", "periodic", "periodic_minus_hold_first")}
                deltas = [r["epochs"][key]["periodic_minus_hold_first"][pool] for r in group]
                pools[pool]["positive_folds"] = {m: sum(d[m] > 0 for d in deltas) for m in PAPER}
            epochs[key] = pools
        groups[name] = epochs
    return dict(test_positives=len(observed), groups=groups,
                aggregation="Average of 10 draws per fold, equal weight per fold within each group.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--score-only", action="store_true")
    modes.add_argument("--summary", action="store_true", help="verify and summarize the five saved comparisons")
    parser.add_argument("--fold", type=int, choices=range(5))
    parser.add_argument("--hold-first", action="store_true", help="hold the first rebuilt KNN from epoch 5 onward")
    cli = parser.parse_args()
    if cli.summary:
        if cli.fold is not None:
            parser.error("--summary covers all five folds")
        if cli.hold_first:
            write_json(OUT / "native-knn-hold-first-cv.json", summarize_hold_first())
        else:
            write_json(OUT / "native-knn-five-cv.json", summarize())
    else:
        index = cli.fold or 0
        schedule = AugmentedKNN(hold_first=cli.hold_first)
        if not cli.score_only:
            run(False, fold_index=index, fixed_hgt=True, knn_refresh=schedule)
        result = compare_hold_first(index) if cli.hold_first else compare(index)
        write_json(OUT / f"{schedule.run_name}-fold{index}-comparison.json", result)
