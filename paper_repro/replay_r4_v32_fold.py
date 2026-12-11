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
parser.add_argument("--no-hgt", choices=("projected", "direct"), help="Bypass HGT with a specified predictor input")
parser.add_argument("--match-dropout", action="store_true", help="In no_cl, match and verify every full-arm dropout call")
parser.add_argument("--common-epoch", action="store_true", help="Replay the missing arm at the earlier archived validation winner")
parser.add_argument("--train-seed", type=int, default=1234, help="Base seed for model fitting only, plus fold index")
options = parser.parse_args()
if options.no_hgt and (options.no_cl or options.match_dropout):
    parser.error("--no-hgt is a separate ablation")
if options.match_dropout and not options.no_cl:
    parser.error("--match-dropout requires --no-cl")
if options.common_epoch and (options.no_cl or options.match_dropout or options.dataset != "v2.0"):
    parser.error("--common-epoch selects the arm automatically and requires --dataset v2.0")
fold_index = options.fold
version, dataset = {"v2.0": ("v20", "v2.0"), "v3.2": ("v32", "v3.2_ref_MDAv3.2-3")}[options.dataset]
out = HERE / "evidence" / f"table4-{version}"
out.mkdir(exist_ok=True)
log_path = HISTORY / "results_r4" / f"{dataset}_triplet_none_s1234.json"
historical = read_json(log_path)
args = SimpleNamespace(**historical["args"])
assert args.data == dataset and args.protocol == "triplet" and args.seed == 1234
if options.common_epoch:
    seed_suffix = "" if options.train_seed == args.seed else f"-train{options.train_seed}"
    arm_stem = f"r4-fold{fold_index}-seed1234{seed_suffix}"
    other_arm = f"-no-hgt-{options.no_hgt}" if options.no_hgt else "-no-cl-matched"
    source_epochs = [read_json(out / (arm_stem + suffix + ".json"))["selected_epoch"]
                     for suffix in ("", other_arm)]
    target = min(source_epochs)
    assert 0 < target <= args.epochs and target % args.eval_every == 0
    if source_epochs[0] == source_epochs[1]:
        print(f"Both archives already contain epoch {target}")
        sys.exit(0)
    if options.no_hgt:
        if source_epochs[0] > target:
            options.no_hgt = None
            cached = out / f"{arm_stem}-common{target}.npz"
            if cached.exists():
                meta = read_json(cached.with_suffix(".json"))
                assert meta["selected_epoch"] == meta["common_epoch"] == target
                assert meta["training_seed"] == options.train_seed + fold_index and meta["ablation"] == "none"
                assert meta["scores_sha256"] == digest(cached)
                print(f"Reusing {cached.name}")
                sys.exit(0)
    else:
        options.no_cl = options.match_dropout = source_epochs[1] > target
    # No optimizer or RNG updates occur during validation. A single candidate makes
    # native R4 restore exactly this epoch's weights and graphs for all test draws.
    args.epochs = args.eval_every = target
if options.no_cl:
    assert args.ablation == "none"
    args.ablation = "no_cl"
if options.no_hgt:
    args.ablation = "no_hgt"
input_path = HISTORY / "data" / (args.data + ".npz")
with np.load(input_path) as source:
    data = {name: source[name] for name in ("Y", "sim_m1", "sim_m2", "sim_d1", "sim_d2")}
torch.set_num_threads(args.threads)
r4.seed_all(args.seed)
fold = r4.make_splits(data["Y"], args, np.random.default_rng(args.seed))[fold_index]
stem = f"r4-fold{fold_index}-seed1234"
if options.no_cl or options.no_hgt or options.train_seed != args.seed or options.common_epoch:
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
if options.no_hgt:
    from r4_hgt_bypass import bypass
    route_audit = {}
    trace = bypass(r4, options.no_hgt, route_audit)
    stem += f"-no-hgt-{options.no_hgt}"
if options.match_dropout:
    from r4_dropout_control import trace_training, verify_full_stream

    stem += "-matched"
    perm_length = int(np.prod(data["Y"].shape[:2])) - len(np.unique(fold["train"][:, :2], axis=0))
    trace = trace_training(r4, consume_permutation=perm_length)
if options.common_epoch:
    stem += f"-common{target}"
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
if options.no_hgt:
    assert set(route_audit) == {"miRNA", "disease"}
    arm_metadata.update(ablation=args.ablation, predictor_input=options.no_hgt, route_audit=route_audit,
                        train_seed=options.train_seed + fold_index,
                        bypass_code_sha256=digest(HERE / "r4_hgt_bypass.py"))
if options.common_epoch:
    assert len(validation) == 1 and run["best_epoch"] == target
    arm_metadata.update(common_epoch=target, source_epochs=source_epochs,
                        training_seed=options.train_seed + fold_index, ablation=args.ablation)
    if options.match_dropout:
        assert len(observed) == target
        arm_metadata.update(permutation_length=perm_length, matched_dropout_epochs=len(observed))
elif options.match_dropout:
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
