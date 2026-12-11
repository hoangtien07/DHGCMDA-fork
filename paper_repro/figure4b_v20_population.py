"""Compare the common-epoch Figure 4b arms over complete negative populations."""
import argparse
from types import SimpleNamespace

import numpy as np

from check_r4_negative_population import ROOT, auc_credit, check_scores, replay
from research_score import HERE, digest, mean, read_json, write_json


OUT = HERE / "evidence/table4-v20"
TENSORS = OUT / "fig4b-population"
DATA = ROOT / "data/v2.0.npz"
HISTORY = ROOT / "results_r4/v2.0_triplet_none_s1234.json"
COMMON = OUT / "fig4b-cl-common-epoch.json"


def load_reference(direct_hgt_bypass):
    if not direct_hgt_bypass:
        return dict(**read_json(COMMON), common_epoch_sha256=digest(COMMON))
    seeds, hashes = {}, {}
    for seed, suffix in (("1234", ""), ("42", "-train42")):
        path = OUT / f"fig4b-hgt-paired{suffix}-common.json"
        report = read_json(path)
        assert report["training_seed"] == f"{seed} + fold" and report["split_seed"] == 1234
        folds = []
        for row in report["folds"]:
            epoch = min(row["original_epochs"].values())
            assert row["epochs"] == {"full": epoch, "direct": epoch}
            folds.append(dict(fold=row["fold"], common_epoch=epoch, score_files=row["archives"],
                              thresholds=row["thresholds"]))
        seeds[seed] = dict(folds=folds, mean=dict(delta=report["mean"]["direct_minus_full"]))
        hashes[seed] = digest(path)
        if seed == "1234":
            common = dict(positive_triplets=report["positive_triplets"], figure_delta=report["published_delta"])
        assert common["positive_triplets"] == report["positive_triplets"]
        assert common["figure_delta"] == report["published_delta"]
    return dict(**common, seeds=seeds, common_epoch_sha256=hashes)


def tensor_path(archive, fold):
    if archive.name == f"r4-fold{fold}-seed1234.npz":
        return OUT / f"r4-fold{fold}-population.npy"
    return TENSORS / (archive.stem + ".npy")


def build(seed, row):
    TENSORS.mkdir(exist_ok=True)
    for arm, name in row["score_files"].items():
        archive = OUT / name
        path = tensor_path(archive, row["fold"])
        if path.exists():
            print(f"Found {path.name}", flush=True)
            continue
        replay(row["fold"], archive.with_suffix(""), path, DATA, HISTORY, common_arm=arm, train_seed=seed)


def negative_pools(ids, labels, args):
    from check_table4_test_draw_mask import sample_pairs
    _, fit_neg = sample_pairs(ids, labels.shape[:2], args)
    protected = np.ones(labels.shape[:2], dtype=bool)
    protected[tuple(fit_neg.T)] = False
    assert protected.sum() + len(fit_neg) == protected.size and not labels[~protected].any()
    typed = labels.any(axis=2, keepdims=True)
    unknown = ~labels
    masks = dict(unknown_triplet=unknown, untyped_pair=unknown & ~typed,
                 unknown_triplet_excluding_fit=unknown & protected[:, :, None],
                 untyped_pair_excluding_fit=unknown & ~typed & protected[:, :, None],
                 unknown_type_on_typed_pair=unknown & typed)
    return masks, len(fit_neg)


def score_fold(seed, row, labels, args, hashes, other_arm):
    from sklearn.metrics import roc_auc_score

    fold = row["fold"]
    with np.load(OUT / row["score_files"]["full"]) as split:
        ids = dict(split)
    masks, n_fit = negative_pools(ids, labels, args)
    test = ids["test"]
    n = len(test)
    assert labels[tuple(test.T)].all()
    credits, sources = {}, {}
    for arm, name in row["score_files"].items():
        archive = OUT / name
        meta = read_json(archive.with_suffix(".json"))
        assert all(meta[k] == h for k, h in hashes.items())
        assert meta["selected_epoch"] == row["common_epoch"]
        assert meta.get("training_seed", 1234 + fold) == seed + fold
        assert meta.get("ablation", "none") == {"full": "none", "matched": "no_cl", "direct": "no_hgt"}[arm]
        if arm == "direct":
            assert meta["predictor_input"] == "direct" and meta["bypass_code_sha256"] == digest(HERE / "r4_hgt_bypass.py")
        assert digest(archive) == meta["scores_sha256"]
        path = tensor_path(archive, fold)
        tensor_hash = digest(path)
        if path.parent == OUT:
            cached = read_json(path.with_suffix(".json"))
            assert cached["tensor_sha256"] == tensor_hash and cached["archived_sha256"] == meta["scores_sha256"]
        scores = np.load(path, allow_pickle=False)
        assert scores.shape == labels.shape and np.isfinite(scores).all()
        with np.load(archive) as stored:
            for key in ("train", "val", "test", "val_neg", "test_neg", "test_negs"):
                np.testing.assert_array_equal(stored[key], ids[key])
            check_scores(scores, stored)
            val = np.vstack((ids["val"], ids["val_neg"]))
            np.testing.assert_array_equal(scores[tuple(val.T)], stored["best_val_scores"])
        pos = scores[tuple(test.T)]
        credits[arm] = auc_credit(pos, scores)
        sources[arm] = dict(archive=name, archive_sha256=meta["scores_sha256"],
                            tensor=path.relative_to(OUT).as_posix(), tensor_sha256=tensor_hash)
        for mask in masks.values():
            neg = scores[mask]
            test_labels = np.r_[np.ones(n, dtype=bool), np.zeros(len(neg), dtype=bool)]
            np.testing.assert_allclose(credits[arm][mask].mean(), roc_auc_score(test_labels, np.r_[pos, neg]),
                                       rtol=0, atol=1e-12)
    pools = {}
    for key, mask in masks.items():
        a, b = credits["full"][mask], credits[other_arm][mask]
        diff = b - a
        size = len(diff)
        pools[key] = dict(candidates=size, full=float(a.mean()), **{other_arm: float(b.mean())}, delta=float(diff.mean()),
                          paired_draw_variance=float((1 - n / size) * diff.var(ddof=1) / n),
                          min_paired_draw=float(np.partition(diff, n - 1)[:n].mean()),
                          max_paired_draw=float(np.partition(diff, size - n)[-n:].mean()))
    for base in ("unknown_triplet", "unknown_triplet_excluding_fit"):
        other = pools[base.replace("unknown_triplet", "untyped_pair")]
        typed_only = pools["unknown_type_on_typed_pair"]
        total = pools[base]
        assert other["candidates"] + typed_only["candidates"] == total["candidates"]
        np.testing.assert_allclose(total["delta"], (other["candidates"] * other["delta"]
                                   + typed_only["candidates"] * typed_only["delta"]) / total["candidates"],
                                   rtol=0, atol=1e-12)
    return dict(fold=fold, common_epoch=row["common_epoch"], n_test=n, fit_negative_pairs=n_fit,
                sources=sources, pools=pools)


def score(common, other_arm="matched"):
    with np.load(DATA) as data:
        labels = data["Y"].astype(bool)
    assert int(labels.sum()) == common["positive_triplets"]
    hashes = dict(input_sha256=digest(DATA), historical_sha256=digest(HISTORY),
                  code_sha256=digest(ROOT / "code/faithful_r4.py"))
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    seeds = {}
    for seed, reference in common["seeds"].items():
        rows = [score_fold(int(seed), row, labels, args, hashes, other_arm) for row in reference["folds"]]
        assert [row["fold"] for row in rows] == list(range(5))
        assert sum(row["n_test"] for row in rows) == common["positive_triplets"]
        summary = {}
        for key in rows[0]["pools"]:
            values = [row["pools"][key] for row in rows]
            summary[key] = mean([{k: x[k] for k in ("full", other_arm, "delta", "min_paired_draw", "max_paired_draw")}
                                 for x in values])
            summary[key]["sd_one_uniform_paired_draw_per_fold"] = float(
                np.sqrt(sum(x["paired_draw_variance"] for x in values)) / len(rows))
        # A shared mixture weight within a fold makes its contrast linear in the weight.
        # Allow each fold its own weight to give the broadest range for these two strata.
        mixture_bounds = {}
        for base in ("untyped_pair", "untyped_pair_excluding_fit"):
            ends = np.array([[r["pools"][k]["delta"] for k in (base, "unknown_type_on_typed_pair")]
                             for r in rows])
            mixture_bounds[base] = [float(ends.min(1).mean()), float(ends.max(1).mean())]
        seeds[seed] = dict(folds=rows, mean=summary, foldwise_mixture_delta_range=mixture_bounds,
                           archived_draw_delta=reference["mean"]["delta"]["auc"])
    prefix = "fig4b-hgt" if other_arm == "direct" else "fig4b"
    write_json(OUT / f"{prefix}-common-negative-populations.json", dict(
        common_epoch_sha256=common["common_epoch_sha256"],
        figure_auc_delta=common["figure_delta"]["auc"],
        split_seed=args.seed, positive_triplets=int(labels.sum()), typed_pairs=int(labels.any(2).sum()),
        seeds=seeds))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "score"])
    parser.add_argument("--seed", choices=[1234, 42], type=int, default=1234)
    parser.add_argument("--fold", choices=range(5), type=int, default=0)
    parser.add_argument("--direct-hgt-bypass", action="store_true", help="Compare direct no-HGT with full R4")
    options = parser.parse_args()
    common = load_reference(options.direct_hgt_bypass)
    if options.action == "build":
        build(options.seed, common["seeds"][str(options.seed)]["folds"][options.fold])
    else:
        score(common, "direct" if options.direct_hgt_bypass else "matched")
