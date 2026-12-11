"""Rank each held-out type against unrecorded types of the very same v3.2 pair."""
import numpy as np

from check_r4_tdrc_v32_axes import DATA, OUT, SOURCE_TYPES
from check_tdrc_on_r4_fit import fit_tdrc
from research_score import digest, read_json, write_json


def win_rate(scores, test_types, unknown):
    pos = scores[np.arange(len(scores)), test_types, None]
    credit = (scores < pos).astype(float) + 0.5 * (scores == pos)
    count = unknown.sum(axis=1)
    # An all-positive pair has no eligible comparison and is omitted downstream.
    return (credit * unknown).sum(axis=1) / np.maximum(1, count)


def run():
    ref = read_json(OUT / "tdrc-r4-fit.json")
    saved_path = OUT / "tdrc-r4-fit-scores.npz"
    assert digest(saved_path) == ref["score_archive_sha256"] and digest(DATA) == ref["input_sha256"]
    with np.load(DATA) as z:
        labels, disease = z["Y"].astype(bool), z["sim_d2"].astype(float)
    folds, channels = [], {}
    with np.load(saved_path) as saved:
        for row in ref["folds"]:
            fold = row["fold"]
            split = OUT / f"r4-fold{fold}-seed1234.npz"
            path = OUT / f"r4-fold{fold}-population.npy"
            assert digest(split) == row["split_archive_sha256"]
            assert digest(path) == read_json(path.with_suffix(".json"))["tensor_sha256"]
            with np.load(split) as z:
                train, test, draws = z["train"], z["test"], z["test_negs"]
                val = np.vstack([z["val"], z["val_neg"]])
            train_y = np.zeros(labels.shape)
            train_y[tuple(train.T)] = 1
            tdrc, stats, params = fit_tdrc(train_y, disease)
            assert stats["converged"] and stats["iterations"] == row["iterations"] and params == ref["params"]
            for name, ix in (("pos", test.T), ("val", val.T), ("neg", draws.transpose(2,0,1))):
                np.testing.assert_array_equal(tdrc[tuple(ix)], saved[f"fold{fold}_{name}"])
            m, d, kind = test.T
            assert labels[m,d,kind].all() and not train_y[m,d,kind].any()
            unknown = ~labels[m,d]
            eligible = unknown.any(axis=1)
            seen = train_y[m,d].any(axis=1)
            channels[f"fold{fold}"] = tdrc[m,d]
            r4 = win_rate(np.load(path)[m,d], kind, unknown)
            baseline = win_rate(channels[f"fold{fold}"], kind, unknown)
            type_counts = train_y.sum(axis=(0, 1))
            frequency = win_rate(np.broadcast_to(type_counts, unknown.shape), kind, unknown)
            groups = {}
            for k, name in [(None,"all"), *enumerate(SOURCE_TYPES)]:
                for status, suffix in ((None,"all"), (False,"new"), (True,"seen")):
                    mask = eligible.copy()
                    if k is not None:
                        mask &= kind == k
                    if status is not None:
                        mask &= seen == status
                    assert mask.any()
                    groups[f"{name}/{suffix}"] = dict(positives=int(mask.sum()), comparisons=int(unknown[mask].sum()),
                                                     r4=float(r4[mask].mean()), tdrc=float(baseline[mask].mean()),
                                                     fit_type_frequency=float(frequency[mask].mean()))
            folds.append(dict(fold=fold, excluded=int((~eligible).sum()), fit_type_counts=type_counts.astype(int).tolist(),
                              groups=groups))
    results = {}
    for key in folds[0]["groups"]:
        group = [f["groups"][key] for f in folds]
        results[key] = {k: int(sum(r[k] for r in group)) for k in ("positives","comparisons")}
        results[key].update({k: float(np.mean([r[k] for r in group])) for k in ("r4","tdrc","fit_type_frequency")})
    score_path = OUT / "tdrc-r4-fit-test-channels.npz"
    np.savez_compressed(score_path, **channels)
    return dict(types=list(SOURCE_TYPES), tdrc_test_channels_sha256=digest(score_path),
                channel_row_order="test IDs in each hashed R4 fold archive in tdrc-r4-fit.json",
                scoring="half credit for ties; mean over unrecorded types per test triple, then triples in subgroup, then folds",
                excluded=sum(f["excluded"] for f in folds), results=results, folds=folds)


if __name__ == "__main__":
    write_json(OUT / "matched-within-pair.json", run())
