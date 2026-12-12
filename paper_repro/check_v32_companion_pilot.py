"""Randomized reciprocal withholding of one companion type on v3.2 split 42."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import check_v20_release_loss as scorer
import check_v32_native_triplet as port
from check_v32_knn_training import AugmentedKNN
from check_v32_paired_fit_exposure import credit, resample_clusters
from research_score import digest, read_json, write_json


OUT = port.OUT
STEM = "native-knn-scalar-full-count-weights-fold"
PILOT = "native-companion-pilot"
ASSIGNMENT_SEED = 611


def allocate(labels, fold):
    """Each row holds two test indices, with the companion withheld in A and B respectively."""
    fit_types = np.full(labels.shape[:2], -1)
    train = fold["train"]
    fit_types[tuple(train[:, :2].T)] = train[:, 2]
    test = fold["test"]
    rows = tuple(test[:, :2].T)
    companions = fit_types[rows]
    # Two known types, one in test and at least one in train, exhaust the pair.
    eligible = (labels.sum(2)[rows] == 2) & (companions >= 0)
    assert np.all(companions[eligible] != test[eligible, 2])
    valid_pairs = np.ravel_multi_index(fold["val"][:, :2].T, labels.shape[:2])
    assert not np.isin(np.ravel_multi_index(test[eligible, :2].T, labels.shape[:2]), valid_pairs).any()
    rng = np.random.default_rng(ASSIGNMENT_SEED)
    blocks = []
    for fit_type, query_type in np.unique(np.c_[companions[eligible], test[eligible, 2]], axis=0):
        group = np.flatnonzero(eligible & (companions == fit_type) & (test[:, 2] == query_type))
        shuffled = rng.permutation(group)
        blocks.extend(shuffled[:len(group) // 2 * 2].reshape(-1, 2))
    blocks = np.asarray(blocks)
    assert len(np.unique(test[blocks.ravel(), :2], axis=0)) == blocks.size
    return blocks, int(eligible.sum())


def arm_inputs(base, blocks, side):
    args, labels, fold, views, target, native, pairs, lookup, contract = base
    removed = fold["test"][blocks[:, side], :2]
    shape = labels.shape[:2]
    excluded = np.ravel_multi_index(removed.T, shape)
    train = fold["train"]
    keep = ~np.isin(np.ravel_multi_index(train[:, :2].T, shape), excluded)
    assert (~keep).sum() == len(removed)
    adjusted = dict(fold, train=train[keep])
    target = target.clone()
    target[tuple(removed.T)] = 0
    mask = (target.numpy() > 0).astype(np.float32)
    witness = np.zeros_like(mask)
    witness[tuple(adjusted["train"][:, :2].T)] = 1
    np.testing.assert_array_equal(witness, mask)
    views = [port.r4.gip(mask), views[1], port.r4.gip(mask.T), views[3]]
    counts = np.bincount(target.numpy().astype(int).ravel())[1:].tolist()
    contract = dict(contract, fit_counts=counts, weights=port.effective_weights(counts, args.beta),
                    split_sha256=port.array_hash(adjusted["train"]))
    return args, labels, adjusted, views, target, native, pairs, lookup, contract


def pilot_name(index):
    return PILOT if index == 0 else f"{PILOT}-fold{index}"


def train_arm(arm, index):
    base = port.inputs(index, 42)
    args, labels, fold = base[:3]
    blocks, eligible = allocate(labels, fold)
    adjusted = arm_inputs(base, blocks, "AB".index(arm))
    available, original = port.sample_pairs(fold, labels.shape[:2], args)
    # The release caps the actual loss at ten negatives per positive pair.
    # Both balanced arms use the same ordered prefix before that cap operates.
    n_negative = args.neg_ratio * int((adjusted[4] > 0).sum())
    assert args.neg_ratio == 10 and 0 < n_negative < len(original)
    frozen = available, original[:n_negative]

    print(f"Arm {arm}: {eligible} eligible, {len(blocks)} blocks, {n_negative} negatives", flush=True)

    def sample(current, shape, cfg, fit_only=False):
        assert current is adjusted[2] and tuple(shape) == labels.shape[:2] and cfg is args and not fit_only
        return frozen

    with TemporaryDirectory(dir=OUT) as tmp:
        scratch = Path(tmp)
        with patch.multiple(port, OUT=scratch, inputs=lambda *_: adjusted, sample_pairs=sample), \
                patch.object(scorer, "sample_pairs", sample):
            port.run(False, fold_index=index, fixed_hgt=True, knn_refresh=AugmentedKNN(), without_type_smoothing=True,
                     direct_log=True, recount_type_weights=True)
        run = read_json(scratch / f"{STEM}{index}.json")
        assert run["fit_negative_ids"] == port.array_hash(frozen[1]) and run["stop_epoch"] == 30
        scores = scratch / f"{STEM}{index}.npz"
        assert digest(scores) == run["scores_sha256"]
        path = OUT / f"{pilot_name(index)}-{arm}.npz"
        with np.load(scores) as z:
            np.savez_compressed(scratch / path.name, pairs=z["pairs"], epoch30=z["epoch30"])
        run.pop("scores_sha256")
        run.update(epoch30_archive_sha256=digest(scratch / path.name), arm=arm, parent_split_sha256=base[-1]["split_sha256"],
                   train_ids_sha256=run.pop("split_sha256"), eligible=eligible, block_count=len(blocks),
                   test_index_blocks_sha256=port.array_hash(blocks))
        write_json(scratch / path.with_suffix(".json").name, run)
        (scratch / path.name).replace(path)
        (scratch / path.with_suffix(".json").name).replace(path.with_suffix(".json"))


def ranks(heads, test, draws, lookup, reference_auc):
    channels = np.array([1 + port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])

    def scores(ids):
        rows = lookup[tuple(ids[:, :2].T)]
        assert np.all(rows >= 0)
        exist = heads[rows, 0]
        conditional = heads[rows, channels[ids[:, 2]]]
        return exist * conditional, exist, conditional

    pos = scores(test)
    result = np.zeros((len(test), len(pos)))
    for ids in draws:
        neg = scores(ids)
        for j, (p, n) in enumerate(zip(pos, neg, strict=True)):
            result[:, j] += credit(p, n)
    result /= len(draws)
    np.testing.assert_allclose(result[:, 0].mean(), reference_auc, rtol=0, atol=1e-12)
    return result


def analyze(index):
    base = port.inputs(index, 42)
    args, labels, fold, _, _, native, pairs, lookup, parent = base
    blocks, eligible = allocate(labels, fold)
    block_queries = fold["test"][blocks, 2]
    np.testing.assert_array_equal(block_queries[:, 0], block_queries[:, 1])
    other = np.ones(len(fold["test"]), bool)
    other[blocks.ravel()] = False
    prefix = pilot_name(index)
    archives = dict(original=f"{STEM}{index}-split42-selected", A=prefix + "-A", B=prefix + "-B")
    runs, all_ranks, sources = {}, {}, {}
    original_neg = port.sample_pairs(fold, labels.shape[:2], args)[1]
    for name, stem in archives.items():
        path = OUT / (stem + ".npz")
        meta = read_json(path.with_suffix(".json"))
        hash_key = "scores_sha256" if name == "original" else "epoch30_archive_sha256"
        assert meta[hash_key] == digest(path) and meta["seed"] == args.seed + index
        if name == "original":
            assert meta["split_sha256"] == parent["split_sha256"]
            assert meta["fit_negative_ids"] == port.array_hash(original_neg)
        else:
            side = "AB".index(name)
            _, _, adjusted, views, target, *_, contract = arm_inputs(base, blocks, side)
            assert meta["parent_split_sha256"] == parent["split_sha256"]
            assert meta["train_ids_sha256"] == contract["split_sha256"]
            assert meta["test_index_blocks_sha256"] == port.array_hash(blocks)
            assert meta["fit_target_sha256"] == port.array_hash(target)
            assert meta["view_sha256"] == list(map(port.array_hash, views))
            assert meta["fit_negative_ids"] == port.array_hash(original_neg[:meta["fit_negatives"]])
            for col in (0, 1):
                query = fold["test"][blocks[:, col], :2]
                assert np.all((target.numpy()[tuple(query.T)] > 0) == (col != side))
            assert len(adjusted["train"]) == len(fold["train"]) - len(blocks)
        with np.load(path) as z:
            np.testing.assert_array_equal(z["pairs"], pairs)
            all_ranks[name] = {}
            for key, draws in (("native_draws", native), ("r4_draws", fold["test_negs"])):
                all_ranks[name][key] = ranks(z["epoch30"], fold["test"], draws, lookup, meta["metrics"]["epoch30"][key]["auc"])
        runs[name] = meta
        sources[name] = digest(path)
    for field in ("seed", "fit_counts", "fit_weights", "type_loss_counts", "type_loss_weights",
                  "fit_negative_ids", "graph_epochs", "code_sha256", "parameters", "release_channels",
                  "source_channels", "config_sha256", "native_sha256"):
        assert runs["A"][field] == runs["B"][field], field
    assert runs["A"]["fit_target_sha256"] != runs["B"]["fit_target_sha256"]
    for j in (1, 3):
        assert runs["A"]["view_sha256"][j] == runs["B"]["view_sha256"][j] == runs["original"]["view_sha256"][j]

    results, joint_differences = {}, {}
    for key in ("native_draws", "r4_draws"):
        a, b, original = (all_ranks[name][key] for name in ("A", "B", "original"))
        retained = np.stack((b[blocks[:, 0]], a[blocks[:, 1]]), axis=1)
        withheld = np.stack((a[blocks[:, 0]], b[blocks[:, 1]]), axis=1)
        delta = retained - withheld
        joint = delta[:, :, 0]
        joint_differences[key] = joint.ravel()
        by_type = {}
        for k in np.unique(block_queries):
            typed = joint[block_queries == k]
            by_type[port.prep.SOURCE_TYPES[k]] = dict(triplets=len(typed), difference=float(typed.mean()))
        rng = np.random.default_rng(1234)
        resampled = rng.choice(joint.mean(1), size=(5000, len(blocks))).mean(1)
        results[key] = dict(
            metric_order=["joint", "existence", "conditional_type"],
            retained=retained.mean(axis=(0, 1)).tolist(), withheld=withheld.mean(axis=(0, 1)).tolist(),
            difference=delta.mean(axis=(0, 1)).tolist(), original=original[blocks].mean(axis=(0, 1)).tolist(),
            joint_difference_by_retaining_arm=dict(A=float(joint[:, 1].mean()), B=float(joint[:, 0].mean())),
            joint_by_query_type=by_type,
            joint_fraction_improved=float((joint > 0).mean()), block_percentiles_95=np.quantile(resampled, [.025, .975]).tolist(),
            remaining_test_A_minus_B=float((a[other, 0] - b[other, 0]).mean()),
            whole_fold_auc={name: float(value[key][:, 0].mean()) for name, value in all_ranks.items()})
    report = dict(split_seed=42, fold=index, model_seed=args.seed + index, epoch=30, assignment_seed=ASSIGNMENT_SEED,
                  eligible=eligible, matched=blocks.size, remaining_test=int(other.sum()),
                  fit_negatives=runs["A"]["fit_negatives"], source_archives_sha256=sources, results=results)
    write_json(OUT / (prefix + ".json"), report)
    ids = np.ravel_multi_index(fold["test"][blocks.ravel()].T, labels.shape)
    return report, ids, joint_differences


def summarize():
    folds = [analyze(i) for i in range(5)]
    summaries = {}
    for name, selected in (("confirmation_folds_1_to_4", folds[1:]), ("all_folds", folds)):
        ids = np.concatenate([ids for _, ids, _ in selected])
        assert len(np.unique(ids)) == len(ids)
        pair_ids = ids // len(port.prep.SOURCE_TYPES)
        results = {}
        for key in ("native_draws", "r4_draws"):
            effects = [row[2][key] for row in selected]
            d = np.concatenate(effects)
            means = [float(v.mean()) for v in effects]
            leave_one_out = [float(np.concatenate(effects[:i] + effects[i+1:]).mean()) for i in range(len(effects))]
            result = dict(joint_difference=float(d.mean()), equal_fold_difference=float(np.mean(means)),
                          fraction_improved=float((d > 0).mean()), fold_effects=means,
                          leave_one_fold_out=leave_one_out, conditional_pair_bootstrap=resample_clusters(d, pair_ids))
            result["whole_test_auc_mean_over_folds"] = {
                arm: float(np.mean([row[0]["results"][key]["whole_fold_auc"][arm] for row in selected]))
                for arm in ("original", "A", "B")}
            for field in ("withheld", "retained", "difference"):
                values = [row[0]["results"][key][field] for row in selected]
                result[field] = np.average(values, axis=0, weights=[len(v) for v in effects]).tolist()
            result["joint_by_query_type"] = {}
            for query_type in port.prep.SOURCE_TYPES:
                strata = [row[0]["results"][key]["joint_by_query_type"].get(query_type) for row in selected]
                strata = [entry for entry in strata if entry]
                if strata:
                    counts = [entry["triplets"] for entry in strata]
                    result["joint_by_query_type"][query_type] = dict(triplets=sum(counts), difference=float(
                        np.average([entry["difference"] for entry in strata], weights=counts)))
            np.testing.assert_allclose(result["joint_difference"], result["difference"][0], atol=1e-12, rtol=0)
            results[key] = result
        summaries[name] = dict(triplets=len(ids), unique_pairs=len(np.unique(pair_ids)), results=results)
    write_json(OUT / f"{PILOT}-cv.json", dict(metric_order=["joint", "existence", "conditional_type"],
               folds=[dict(index=i, sha256=digest(OUT / (pilot_name(i) + ".json"))) for i in range(5)], **summaries))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=("A", "B"))
    parser.add_argument("--fold", type=int, choices=range(5), default=0)
    parser.add_argument("--summarize", action="store_true")
    cli = parser.parse_args()
    if cli.summarize:
        if cli.arm or cli.fold:
            parser.error("--summarize aggregates all folds")
        summarize()
    elif cli.arm:
        train_arm(cli.arm, cli.fold)
    else:
        analyze(cli.fold)
