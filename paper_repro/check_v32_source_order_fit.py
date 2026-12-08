"""Paired K* fits changing only the scalar target supplied to the type loss."""
import argparse
import json
import os
from contextlib import ExitStack
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from replay_v32_locked_fold import HERE, run
from prepare_v32 import DATASET, RELEASE_TYPES, ROOT, SOURCE_TYPES, sha
from score_type_graph import metrics
import numpy as np
import torch

OUT = HERE / "evidence/v32-source-order-fit"
GRAPH_OUT = HERE / "evidence/v32-source-order-graph"


def labels():
    path = ROOT / DATASET / "triplets.csv"
    manifest = json.loads((HERE / "data/manifest.json").read_bytes())["data"]
    assert sha(path) == manifest["source_sha256"]["triplets.csv"]
    rows = np.loadtxt(path, delimiter=",", skiprows=1, dtype=int)
    original = np.zeros((411, 271), dtype=int)
    source = np.zeros_like(original)
    mapping = [RELEASE_TYPES.index(name) + 1 for name in SOURCE_TYPES]
    for m, d, k in rows:
        original[m, d] = max(original[m, d], mapping[k])
        source[m, d] = mapping[k]
    assert (original != source).sum() == 287 and np.array_equal(original > 0, source > 0)
    return original, source


def fit(number, scratch, folder=OUT):
    os.environ["DHGCMDA_RUN_ROOT"] = str(scratch)
    from run_v20 import train_full_fold

    original, source = labels()
    ref = json.loads((HERE / f"evidence/type-graph/fold{number}-A.json").read_bytes())
    calls = 0

    def train(trainer, model, fold, opt, args):
        import main_experiments_hetero1 as author
        np.testing.assert_array_equal(fold[4].numpy(), original)
        ids = fold[2][0]
        target = torch.as_tensor(source, dtype=fold[4].dtype, device=fold[4].device)
        graph_order = folder == GRAPH_OUT
        data = (*fold[:4], target, *fold[5:]) if graph_order else fold
        native = author.SimplifiedMultiTypeAssociationLoss._compute_type_loss

        def loss(self, indices, prediction, matrix):
            nonlocal calls
            assert torch.equal(self._process_indices(indices, *matrix.shape), ids)
            assert torch.equal(matrix, data[4])
            calls += 1
            return native(self, indices, prediction, target)

        with ExitStack() as patches:
            if graph_order:
                from check_c1_pair_mask import verify_graph
                evaluate = author.test_optimized
                def check_inputs(model, batch, mi, disease, *tail):
                    assert torch.equal(mi[:, :target.shape[1]], target)
                    assert torch.equal(disease[:, :target.shape[0]], target.T)
                    verify_graph(tail[-1], target)
                    return evaluate(model, batch, mi, disease, *tail)
                patches.enter_context(patch.object(author, "test_optimized", check_inputs))
            patches.enter_context(patch.object(author.SimplifiedMultiTypeAssociationLoss, "_compute_type_loss", loss))
            return train_full_fold(trainer, model, data, opt, args)

    boundary = HERE / "evidence/v32-misim-fold2/control-before-eval-1.npz" if number == 2 else None
    output = scratch / "result.npz"
    check = run("K_star", scratch, number=number, boundary=boundary, train_fold=train, fold_output=output)
    for key in ("initial_state", "fold_inputs", "torch_rng", "input_manifest"):
        assert check[key] == ref[key]
    for key in ("test_pos", "test_neg", "truth_pos", "truth_neg"):
        assert check["arrays"][key]["byte_equal"]
    assert calls == check["optimizer_steps"] == 650
    output.replace(folder / f"fold{number}.npz")


def score(number, folder=OUT):
    original, source = labels()
    ref = json.loads((HERE / f"evidence/type-graph/fold{number}-A.json").read_bytes())
    archive = HERE / f"evidence/cpu-plan/v32-K_star-1234-cpu/fold_{number}.npz"
    with np.load(archive) as control, np.load(folder / f"fold{number}.npz") as alt:
        assert sha(archive) == ref["reference_npz_sha256"]
        for key in ("test_pos", "test_neg", "truth_pos", "truth_neg"):
            np.testing.assert_array_equal(control[key], alt[key])
        test = tuple(alt["test_pos"].T)
        fit_ids = tuple(alt["fit_pos"].T)
        np.testing.assert_array_equal(control["truth_pos"], original[test])
        changed = original[test] != source[test]
        scores = {arm: {rule: metrics(y[test], data["score_pos"])
                        for rule, y in (("release", original), ("source", source))}
                  for arm, data in (("release", control), ("source", alt))}
        predictions = [v["score_pos"][:, 1:].argmax(1) for v in (control, alt)]
        flips = predictions[0] != predictions[1]
        return dict(fold=number, steps=650, fit_size=len(fit_ids[0]), test_size=len(test[0]),
                    fit_changed=int((original[fit_ids] != source[fit_ids]).sum()), test_changed=int(changed.sum()),
                    prediction_flips=int(flips.sum()), flips_on_changed_labels=int((flips & changed).sum()),
                    scores=scores, prediction_file_sha256=sha(folder / f"fold{number}.npz"),
                    control_file_sha256=sha(archive))


def summarize(folder=OUT):
    from check_v32_joint_top1 import limits

    original, source = labels()
    transition = np.zeros((5, 5), dtype=int)
    pos = original > 0
    np.add.at(transition, (original[pos] - 1, source[pos] - 1), 1)
    exposure = []
    for number in range(1, 6):
        archive = HERE / f"evidence/cpu-plan/v32-K_star-1234-cpu/fold_{number}.npz"
        with np.load(archive) as control:
            test = tuple(control["test_pos"].T)
            a, b = original[test], source[test]
            np.testing.assert_array_equal(a, control["truth_pos"])
            # One column per possible fixed Top-1 prediction, one row per test ID.
            def credit(y):
                n = np.bincount(y, minlength=6)[1:]
                assert np.all(n > 0)
                return (y[:, None] == np.arange(1, 6)) / (5 * n)
            delta = credit(b) - credit(a)
            exposure.append(dict(fold=number, changed=int((a != b).sum()),
                                 max_precision_change=float((a != b).mean()),
                                 min_recall_change=float(delta.min(1).sum()),
                                 max_recall_change=float(delta.max(1).sum())))
    folds = [score(i, folder) for i in (1, 2)]
    caps = {}
    for rule in ("release", "source"):
        caps[rule] = {metric: (3 + sum(f["scores"]["source"][rule][metric] for f in folds)) / 5
                      for metric in ("precision", "recall", "f1")}
    tensor_path = ROOT / DATASET / "Y_multilabel.npy"
    pinned = json.loads((HERE / "data/manifest.json").read_bytes())["data"]["source_sha256"]
    assert sha(tensor_path) == pinned["Y_multilabel.npy"]
    tensor = np.load(tensor_path, allow_pickle=False)
    channels = [SOURCE_TYPES.index(name) for name in RELEASE_TYPES]
    np.testing.assert_array_equal((tensor[:, :, channels] * np.arange(1, 6)).max(2), original)
    oracle = []
    for number in (1, 2):
        with np.load(folder / f"fold{number}.npz") as trained:
            truth = tensor[tuple(trained["test_pos"].T)][:, channels].astype(bool)
            pred = trained["score_pos"][:, 1:].argmax(1)
        eligible = truth[np.arange(len(pred)), pred]
        hits = np.bincount(pred[eligible], minlength=5)
        forced = truth[(truth.sum(1) == 1) & ~eligible].sum(0)
        assert np.all(truth[truth.sum(1) == 1].any(0))
        values = limits(hits, forced, int(eligible.sum()), len(pred), 0)
        oracle.append(dict(fold=number, possible_hits=hits.tolist(), forced_fn=forced.tolist(),
                           recall_upper_fraction=str(values[1])))
    oracle_cap = (3 + sum(Fraction(f["recall_upper_fraction"]) for f in oracle)) / 5
    result = dict(seed=1234, type_order=RELEASE_TYPES, release_to_source=transition.tolist(),
                  triplet_sha256=sha(ROOT / DATASET / "triplets.csv"),
                  fixed_prediction_effect_of_rescoring=exposure, evaluated_folds=[1, 2],
                  remaining_folds_assumed_perfect=3, five_fold_upper_bounds=caps,
                  exploratory_any_true_scalar=dict(folds=oracle, five_fold_recall_upper=str(oracle_cap),
                                                   decimal=float(oracle_cap)))
    if folder == GRAPH_OUT:
        result["training_matrix"] = "Local CSV last row for graph features, association edges and type loss"
        paired = []
        seen = set()
        for number in (1, 2):
            prior = OUT / f"fold{number}.npz"
            prior_metrics = json.loads((OUT / f"fold{number}.json").read_bytes())
            assert sha(prior) == prior_metrics["prediction_file_sha256"]
            with np.load(prior) as loss_only, np.load(folder / f"fold{number}.npz") as combined:
                for key in ("fit_pos", "test_pos", "test_neg", "truth_pos", "truth_neg"):
                    np.testing.assert_array_equal(loss_only[key], combined[key])
                test_ids = combined["test_pos"]
                keys = set(map(tuple, test_ids))
                assert len(keys) == len(test_ids) and seen.isdisjoint(keys)
                seen.update(keys)
                y = source[tuple(test_ids.T)]
                a, b = [v["score_pos"][:, 1:].argmax(1) + 1 for v in (loss_only, combined)]
                paired.append(dict(fold=number, changed=int((a != b).sum()),
                                   gained=int(((a != y) & (b == y)).sum()), lost=int(((a == y) & (b != y)).sum()),
                                   loss_only=metrics(y, loss_only["score_pos"]), graph_and_loss=metrics(y, combined["score_pos"])))
        result["paired_source_truth"] = paired
    (folder / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fold", choices=("1", "2", "summary"))
    parser.add_argument("--score-only", action="store_true")
    parser.add_argument("--graph", action="store_true", help="Also use CSV order in the training association matrix")
    args = parser.parse_args()
    folder = GRAPH_OUT if args.graph else OUT
    if args.fold == "summary":
        summarize(folder)
        raise SystemExit
    number = int(args.fold)
    folder.mkdir(exist_ok=True)
    if not args.score_only:
        with TemporaryDirectory(dir=HERE / "runs") as tmp:
            fit(number, Path(tmp), folder)
    result = score(number, folder)
    (folder / f"fold{number}.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
