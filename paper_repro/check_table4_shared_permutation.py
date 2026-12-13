"""Replay the comparator's shared permutation of zero triplets on locked checkpoints."""
from itertools import permutations

import numpy as np

from check_r4_negative_population import auc_credit
from check_table4_pooled_folds import load_fold
from check_v32_negative_population import paths, prep
from research_score import HERE, digest, read_json, write_json
from summarize_v32_native_triplet import rank_metrics


def covariance(credit, sizes):
    # Two nested prefixes of a uniform permutation share min(n_i,n_j) positions.
    # Distinct positions have covariance -S_ij/N, with S using divisor N-1.
    return np.cov(credit) * (1 / np.maximum.outer(sizes, sizes) - 1 / credit.shape[1])


def check_formula():
    credit = np.array([[0., .5, 1., .5, 1.], [1., .5, 0., .5, 1.], [.5, 1., 0., 1., 1.]])
    sizes = [2, 3, 2]
    values = [[row[list(p[:n])].mean() for row, n in zip(credit, sizes)] for p in permutations(range(5))]
    np.testing.assert_allclose(np.cov(values, rowvar=False, ddof=0), covariance(credit, sizes), atol=1e-15)


def analyze(version):
    directory = HERE / "evidence" / f"table4-{version}"
    if version == "v20":
        population = directory / "release-triplet-cv/population-sampling.json"
        shape = (495, 383, 4)
        channels = np.arange(1, 5)
    else:
        population = directory / "native-fit-only-negative-population.json"
        shape = (411, 271, 5)
        channels = [1 + prep.RELEASE_TYPES.index(k) for k in prep.SOURCE_TYPES]
    references = read_json(population)["folds"]
    folds, credits, archives = [], [], []
    for i, reference in enumerate(references):
        fold, known = load_fold(version, i)
        path = directory / f"release-triplet-cv/bundled-fold{i}-population.npy" if version == "v20" else paths(i)[1]
        archives.append(digest(path))
        assert archives[-1] == reference.get("tensor_sha256", reference.get("population_sha256"))
        heads = np.load(path, mmap_mode="r")
        assert heads.shape == (*shape[:2], shape[2]+1)
        tensor = (heads[:, :, :1] * heads[:, :, channels]).ravel()
        np.testing.assert_array_equal(tensor[fold["ids"]], fold["pos"])
        if i == 0:
            original_known = known
            unknown = np.setdiff1d(np.arange(tensor.size), known, assume_unique=True)
        else:
            np.testing.assert_array_equal(known, original_known)
        assert len(unknown) == reference["pools"]["all_unknown"]["candidates"]
        credit = auc_credit(fold["pos"], tensor[unknown])
        np.testing.assert_allclose(credit.mean(), reference["pools"]["all_unknown"]["expected_auc"], atol=1e-12, rtol=0)
        credits.append(credit)
        folds.append((fold, tensor))
    np.testing.assert_array_equal(np.sort(np.concatenate([f["ids"] for f, _ in folds])), original_known)
    sizes = np.array([len(f["ids"]) for f, _ in folds])
    cov = covariance(np.array(credits), sizes)
    np.testing.assert_allclose(np.sqrt(cov.diagonal()), [r["pools"]["all_unknown"]["auc_draw_sd"] for r in references],
                               rtol=0, atol=1e-12)
    metrics = ("aupr", "auc", "f1_validation")
    per_seed = []
    for seed in range(20):
        order = np.random.RandomState(seed).permutation(len(unknown))[:max(sizes)]
        rows = []
        for i, (fold, tensor) in enumerate(folds):
            selected = order[:sizes[i]]
            ids = unknown[selected]
            if seed < 10:
                np.testing.assert_array_equal(ids, fold["draws"]["native_draws"]["ids"][seed])
            measured = rank_metrics(fold["pos"], tensor[ids], fold["threshold"])
            np.testing.assert_allclose(measured["auc"], credits[i][selected].mean(), rtol=0, atol=1e-12)
            rows.append([measured[k] for k in metrics])
        per_seed.append(np.mean(rows, axis=0))
    per_seed = np.asarray(per_seed)
    first, second = np.split(per_seed, 2)
    expected_first = np.mean([[f["reference"]["native_draws"][k] for k in metrics] for f, _ in folds], axis=0)
    np.testing.assert_allclose(first.mean(axis=0), expected_first, rtol=0, atol=1e-12)
    expectation = np.mean([[r["pools"]["all_unknown"][k] for k in
                            ("expected_draw_aupr", "expected_auc", "expected_draw_f1")] for r in references], axis=0)
    return dict(metrics=metrics, sizes=sizes.tolist(), candidates=len(unknown), population_sha256=archives,
                covariance_auc=cov.tolist(), sd_shared_one_draw=float(np.sqrt(cov.mean())),
                sd_independent_one_draw=float(np.sqrt(cov.trace()) / len(folds)), expectation=expectation.tolist(),
                mean_seeds_0_9=first.mean(axis=0).tolist(), mean_seeds_10_19=second.mean(axis=0).tolist(),
                per_seed=per_seed.tolist())


if __name__ == "__main__":
    check_formula()
    write_json(HERE / "evidence/table4-shared-permutation.json", {v: analyze(v) for v in ("v20", "v32")})
