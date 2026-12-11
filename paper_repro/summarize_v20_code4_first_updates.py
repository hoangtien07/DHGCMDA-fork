"""Summarize matched early updates and the overlap of their validation triples."""

from itertools import combinations
from pathlib import Path

import numpy as np
from research_score import digest, read_json, write_json


ROOT = Path(__file__).resolve().parent / "evidence/table4-v20"
ARMS = ("release", "release_no_smoothing", "unit_weights", "unit_weights_no_smoothing")


def later_validation(archive, metadata, val):
    assert digest(archive) == metadata["scores_sha256"]
    results = {}
    with np.load(archive) as saved:
        lookup = {tuple(pair): i for i, pair in enumerate(saved["pairs"])}
        rows = [lookup[tuple(pair)] for pair in val[:, :2]]
        for checkpoint in ("selected", "fixed"):
            heads = saved[checkpoint][rows, 1:]
            code4 = heads[val[:, 2] == 3].astype(np.float64)
            counts = np.bincount(code4.argmax(axis=1), minlength=4)
            results[checkpoint] = dict(
                epoch=metadata[checkpoint + "_epoch"],
                gap=float(np.mean(np.log(code4[:, 3]) - np.log(code4[:, 1]))),
                code4_top1=counts.tolist(),
            )
    return results


def summarize():
    folds, populations = [], []
    for index in range(5):
        folder = ROOT / ("release-triplet-cv" if index else "release-triplet-fold0")
        prefix = f"bundled-fold{index}" if index else "bundled"
        data = read_json(folder / f"{prefix}-code4-first-updates.json")
        split = ROOT / f"r4-fold{index}-seed1234.npz"
        with np.load(split) as archive:
            val = archive["val"]
        population = set(map(tuple, val.tolist()))
        assert len(population) == len(val)
        populations.append(population)
        support = np.bincount(val[:, 2], minlength=4)
        assert data["fold"] == index and data["validation_code4"] == support[3]
        assert data["seed"] == 1234 + index and set(data["arms"]) == set(ARMS)
        native = data["arms"]["release"]
        reference = folder / (f"{prefix}.json" if index else "bundled-code4-gradient.json")
        assert data["reference_sha256"] == digest(reference)
        original = read_json(folder / f"{prefix}.json")
        assert original["split_sha256"] == digest(split)
        later = later_validation(folder / f"{prefix}.npz", original, val)
        if index:
            np.testing.assert_allclose(native["trajectory"][-1]["validation_aupr"],
                                       original["validation_aupr"]["10"], rtol=0, atol=1e-12)
        arms = {}
        for name in ARMS:
            arm = data["arms"][name]
            trajectory = arm["trajectory"]
            assert [t["step"] for t in trajectory] == list(range(11))
            assert trajectory[0] == native["trajectory"][0]
            assert arm["training_rng"] == native["training_rng"] and len(arm["training_rng"]) == 11
            for row in trajectory:
                confusion = np.array(row["validation_confusion"])
                np.testing.assert_array_equal(confusion.sum(axis=1), support)
                np.testing.assert_array_equal(confusion[3], row["code4_validation_top1"])
            gaps = [row["code4_validation_mean_gap"] for row in trajectory]
            recall = confusion.diagonal() / support
            arms[name] = dict(gap10=gaps[-1], change=gaps[-1] - gaps[0],
                              first_negative=next((s for s, gap in enumerate(gaps) if gap < 0), None),
                              correct4=int(confusion[3, 3]), predicted=confusion.sum(axis=0).tolist(),
                              recall=recall.tolist(), macro_recall=float(recall.mean()))
        release, no_smoothing, unit, unit_no_smoothing = (arms[n]["gap10"] for n in ARMS)
        effects = dict(
            unit_at_smoothing=unit - release,
            unit_at_zero=unit_no_smoothing - no_smoothing,
            remove_smoothing_at_release=no_smoothing - release,
            remove_smoothing_at_unit=unit_no_smoothing - unit,
        )
        folds.append(dict(fold=index, seed=data["seed"], support=support.tolist(),
                          gap0=native["trajectory"][0]["code4_validation_mean_gap"],
                          arms=arms, effects=effects, later_release_validation=later))

    unique = set.union(*populations)
    return dict(folds=folds, unique_positive_triples=len(unique),
                distinct_positive_sets=len(set(map(frozenset, populations))),
                unique_code4=sum(row[2] == 3 for row in unique),
                overlap=[dict(folds=[a, b], shared=len(populations[a] & populations[b]))
                         for a, b in combinations(range(5), 2)],
                mean_fold_macro_recall={n: float(np.mean([f["arms"][n]["macro_recall"] for f in folds]))
                                        for n in ARMS})


if __name__ == "__main__":
    write_json(ROOT / "release-triplet-cv/code4-first-updates-summary.json", summarize())
