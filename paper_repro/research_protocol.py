"""Build corrected v2.0 splits and audit v3.2 fit-only inputs."""

import argparse
import hashlib
from pathlib import Path

import numpy as np

from clean_protocol import fit_class_weights, fit_views, load_module
from research_score import BUNDLE, HERE, SEEDS, read_npz, verify_manifest, write_json

ROOT = HERE.parent


def corrected_splits(labels, known):
    typed = labels.any(2)
    states = known.astype(np.uint8) + typed
    assert np.bincount(states.ravel()).tolist() == [184155, 3932, 1498]
    results, saved = {}, {"states": states}
    for seed, historical_count in zip(SEEDS, (33, 19, 32)):
        folds = [read_npz(BUNDLE / f"v20-{seed}-{fold}.npz") for fold in range(1, 6)]
        test_ids = np.concatenate([fold["test_neg"] for fold in folds])
        bank = np.ravel_multi_index(test_ids.T, known.shape)
        assert len(np.unique(bank)) == len(bank) == 1498
        contaminated = known.ravel()[bank]
        assert contaminated.sum() == historical_count
        pool = np.setdiff1d(np.flatnonzero(~known.ravel()), bank)
        rng = np.random.default_rng(seed)
        replacements = rng.choice(pool, historical_count, replace=False)
        remap = np.arange(known.size)
        remap[bank[contaminated]] = replacements
        for index, fold in enumerate(folds, 1):
            split = {}
            for key in ("fit_pos", "fit_neg", "val_pos", "val_neg", "test_pos", "test_neg"):
                rows = fold[key]
                if key.endswith("_neg"):
                    rows = np.stack(np.unravel_index(remap[np.ravel_multi_index(rows.T, known.shape)],
                                                     known.shape), axis=1)
                    assert not known[tuple(rows.T)].any()
                split[key] = rows
                saved[f"{seed}_{index}_{key}"] = rows
            all_rows = np.concatenate(list(split.values()))
            assert len(np.unique(all_rows, axis=0)) == len(all_rows)
        results[seed] = dict(historical_known_in_test=historical_count, new_known_in_test=0)
    return dict(state_counts=np.bincount(states.ravel()).tolist(), seeds=results), saved


def array_digest(value):
    value = np.ascontiguousarray(value)
    return hashlib.sha256(f"{value.dtype.str}:{value.shape}:".encode() + value.tobytes()).hexdigest()


def fit_signature(labels, semantic, split, baseline):
    views = fit_views(labels, split["fit_pos"], semantic)
    masked = views["masked_labels"]
    fit = np.r_[split["fit_pos"], split["fit_neg"]]
    val = split["val_pos"]
    truth = masked[tuple(fit.T)].astype(np.int8)
    counts = baseline.fit_counts(masked)
    sims = (views["mirna_functional"], views["disease_semantic"])
    named = dict(views, weights=fit_class_weights(masked, True),
                 scalar_weights=fit_class_weights(masked, False),
                 graph_association=(masked * np.arange(1, masked.shape[-1] + 1)).max(2),
                 fit_pairs=fit, fit_truth=truth,
                 logistic_fit=baseline.pair_features(*counts, fit, *sims, y_own=truth),
                 logistic_validation_features=baseline.pair_features(*counts, val, *sims),
                 count_mirna=counts[0], count_disease=counts[1],
                 prior_global=masked.sum((0, 1)),
                 prior_entity=baseline.prior_scores(split["fit_pos"], masked[tuple(split["fit_pos"].T)],
                                                    val, *masked.shape[:2])["product_laplace1"])
    return {name: array_digest(value) for name, value in named.items()}


def audit_fit_only():
    labels = read_npz(BUNDLE / "v32-labels.npz")["labels"]
    baseline = load_module(ROOT / "faithful_repro/track_n/baselines.py", "post_review_baselines")
    semantic = np.load(ROOT / "v3.2_spld_paper/D_MESH.npy", allow_pickle=False)
    signatures = {}
    for seed in SEEDS:
        for fold in range(1, 6):
            name = f"v32-{seed}-{fold}"
            split = read_npz(BUNDLE / f"{name}.npz")
            fitted = np.zeros(labels.shape[:2], dtype=bool)
            fitted[tuple(split["fit_pos"].T)] = True
            outside_fit = labels.copy()
            outside_fit[~fitted] = ~outside_fit[~fitted]
            signatures[name] = fit_signature(labels, semantic, split, baseline)
            assert signatures[name] == fit_signature(outside_fit, semantic, split, baseline), name
            # Positive control: eliminate one fit label column while holding pair presence fixed.
            altered_fit = labels.copy()
            altered_fit[fitted] = np.roll(altered_fit[fitted], 1, axis=1)
            altered_signature = fit_signature(altered_fit, semantic, split, baseline)
            assert signatures[name]["weights"] != altered_signature["weights"], name
            assert signatures[name]["mirna_gip"] == altered_signature["mirna_gip"], name
    return signatures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    verify_manifest()
    data = read_npz(BUNDLE / "v20-labels.npz")
    counts, splits = corrected_splits(data["labels"], data["known"])
    write_json(args.output_dir / "protocol-audit.json",
               dict(v20=counts, v32_fit_only=audit_fit_only()))
    np.savez_compressed(args.output_dir / "v20-corrected-splits.npz", **splits)


if __name__ == "__main__":
    main()
