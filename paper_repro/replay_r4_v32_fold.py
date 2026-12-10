"""Replay one archived R4 fold at seed 1234, capturing scores at the metric boundary."""
import argparse
from contextlib import nullcontext
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
import torch_geometric
from sklearn.metrics import f1_score

from research_score import binary, digest, mean, read_json, write_json

HERE = Path(__file__).resolve().parent
HISTORY = HERE.parent / "faithful_repro"
sys.path.insert(0, str(HISTORY / "code"))
import faithful_r4 as r4

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--fold", type=int, choices=range(5), default=0)
parser.add_argument("--dataset", choices=("v2.0", "v3.2"), default="v3.2")
parser.add_argument("--no-cl", action="store_true", help="Pair the native R4 no_cl arm with the saved full run")
parser.add_argument("--match-dropout", action="store_true", help="In no_cl, match and verify every full-arm dropout call")
parser.add_argument("--train-seed", type=int, default=1234, help="Base seed for model fitting only, plus fold index")
options = parser.parse_args()
if options.match_dropout and not options.no_cl:
    parser.error("--match-dropout requires --no-cl")
fold_index = options.fold
version, dataset = {"v2.0": ("v20", "v2.0"), "v3.2": ("v32", "v3.2_ref_MDAv3.2-3")}[options.dataset]
out = HERE / "evidence" / f"table4-{version}"
out.mkdir(exist_ok=True)
log_path = HISTORY / "results_r4" / f"{dataset}_triplet_none_s1234.json"
historical = read_json(log_path)
args = SimpleNamespace(**historical["args"])
assert args.data == dataset and args.protocol == "triplet" and args.seed == 1234
if options.no_cl:
    assert args.ablation == "none"
    args.ablation = "no_cl"
input_path = HISTORY / "data" / (args.data + ".npz")
with np.load(input_path) as source:
    data = {name: source[name] for name in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
torch.set_num_threads(args.threads)
r4.seed_all(args.seed)
fold = r4.make_splits(data["Y"], args, np.random.default_rng(args.seed))[fold_index]
stem = f"r4-fold{fold_index}-seed1234"
if options.no_cl or options.train_seed != args.seed:
    reference = out / (stem + ".npz")
    meta = read_json(reference.with_suffix(".json"))
    for name, file in (("input", input_path), ("code", Path(r4.__file__)), ("scores", reference),
                       ("historical", log_path)):
        assert digest(file) == meta[name + "_sha256"]
    assert (np.__version__, torch.__version__, torch_geometric.__version__) == (
        meta["numpy"], meta["torch"], meta["pyg"])
    with np.load(reference) as full:
        for name, ids in fold.items():
            np.testing.assert_array_equal(ids, full[name])
if options.train_seed != args.seed:
    stem += f"-train{options.train_seed}"
full_path = out / (stem + ".npz")
if options.no_cl:
    stem += "-no-cl"
trace = nullcontext()
if options.match_dropout:
    from r4_dropout_control import trace_training, verify_full_stream

    stem += "-matched"
    perm_length = int(np.prod(data["Y"].shape[:2])) - len(np.unique(fold["train"][:, :2], axis=0))
    trace = trace_training(r4, consume_permutation=perm_length)
r4.seed_all(options.train_seed + fold_index)
original_binary = r4.binary
validation, tests = [], []


def capture(y, score):
    metrics = original_binary(y, score)
    n = len(y) // 2
    np.testing.assert_array_equal(y, np.repeat([1, 0], n))
    assert np.isfinite(score).all()
    if n == len(fold["val"]):
        validation.append((metrics["aupr"], score.copy()))
    else:
        assert n == len(fold["test"])
        tests.append(score.copy())
    return metrics


with trace as observed, patch.object(r4, "binary", capture):
    run = r4.run_fold(data, fold, args, torch.device("cpu"), print)
best_index = int(np.argmax([aupr for aupr, _ in validation]))
assert (best_index + 1) * args.eval_every == run["best_epoch"]
assert len(tests) == args.n_neg_draws + 1
val_score = validation[best_index][1]
val_y = np.repeat([True, False], len(fold["val"]))
test_y = np.repeat([True, False], len(fold["test"]))
threshold = binary(val_y, val_score, drop_intermediate=False)["threshold"]
rows = []
for score in tests:
    metrics = binary(test_y, score, drop_intermediate=False)
    rows.append(dict(aupr=metrics["aupr"], auc=metrics["auc"], f1=metrics["f1"],
                     f1_val_threshold=float(f1_score(test_y, score >= threshold))))
summary = mean(rows[1:])
for name in ("aupr", "auc", "f1"):
    np.testing.assert_allclose([summary[name], rows[0][name]], [run[name], run[name + "_draw0"]],
                               rtol=0, atol=1e-9)
saved = historical["folds"][fold_index]
assert saved["fold"] == fold_index
path = out / (stem + ".npz")
arm_metadata = dict(ablation="no_cl", historical_reference_ablation="none") if options.no_cl else {}
if options.match_dropout:
    full_meta = read_json(full_path.with_suffix(".json"))
    assert digest(full_path) == full_meta["scores_sha256"]
    print(f"Checking full-arm RNG across {len(observed)} training epochs", flush=True)
    with np.load(full_path) as full:
        check = verify_full_stream(r4, data, fold, args, options.train_seed + fold_index, observed,
                                   full["best_val_scores"], full_meta["selected_epoch"])
    arm_metadata.update(dropout_control=check, permutation_length=perm_length)
if options.train_seed != args.seed:
    arm_metadata.update(split_seed=args.seed, training_seed=options.train_seed + fold_index,
                        fit_negative_seed=args.seed, ablation=args.ablation)
np.savez_compressed(path, **fold, best_val_scores=val_score, test_scores=np.stack(tests))
write_json(path.with_suffix(".json"), dict(
    **arm_metadata,
    numpy=np.__version__, torch=torch.__version__, pyg=torch_geometric.__version__,
    input_sha256=digest(input_path), code_sha256=digest(Path(r4.__file__)),
    historical_sha256=digest(log_path), scores_sha256=digest(path),
    selected_epoch=run["best_epoch"], historical_epoch=saved["best_epoch"],
    val_threshold=threshold, val_test_unknown_overlap=[
        len(set(map(tuple, fold["val_neg"])) & set(map(tuple, negatives)))
        for negatives in [fold["test_neg"], *fold["test_negs"]]],
    test_draws=rows, extra_draw_mean=summary, historical_fold=saved,
    delta_from_historical={k: summary[k] - saved[k] for k in ("aupr", "auc", "f1")}))
