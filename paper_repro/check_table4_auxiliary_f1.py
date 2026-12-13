"""Trace the release's auxiliary multiclass F1 on the frozen triplet predictions."""
from itertools import product

import numpy as np
from sklearn.metrics import f1_score

from audit_release import RELEASE, REVISION, git
from check_table4_pooled_folds import load_fold
from clean_protocol import load_module
from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES
from research_score import HERE, digest, write_json


def f1_for_maps(counts, maps):
    # Rows index the actual type, columns the winning channel before decoding.
    support = counts.sum(axis=1)
    assert (support > 0).all()
    allocation = maps[:, :, None] == np.arange(len(support))[None, None, :]
    predicted = (allocation * counts.sum(axis=0)[None, :, None]).sum(axis=1)
    correct = (allocation * counts.T[None, :, :]).sum(axis=1)
    f1 = 2*correct / (support + predicted)
    return np.column_stack((f1.mean(axis=1), (f1 @ support) / support.sum()))


def analyze(version, scorer):
    names = list(RELEASE_TYPES[:4] if version == "v20" else RELEASE_TYPES)
    source_names = names if version == "v20" else list(SOURCE_TYPES)
    native_columns = [source_names.index(k)+1 for k in names]
    n = len(names)
    identity = np.arange(n)
    historical = np.where(identity < 4, identity, 0)
    maps = np.array(list(product(range(n), repeat=n)))
    rows, values, test_ids = [], [], []
    for fold in range(5):
        data, all_positive_ids = load_fold(version, fold, include_channels=True)
        test_ids.append(data["ids"])
        y = np.array([names.index(source_names[i]) for i in data["types"]])
        raw = data["channels"][:, [0, *native_columns]]
        winners = raw[:, 1:].argmax(axis=1)
        counts = np.zeros((n, n), dtype=int)
        np.add.at(counts, (y, winners), 1)
        result = scorer(y + 1, raw)
        official = [float(result[key]) for key in ("f1_macro", "f1_weighted")]
        # The actual auxiliary scorer ignores zero-labelled examples, even when the
        # associated channel vectors contain varied type predictions.
        negative = data["draws"]["native_draws"]["channels"][0][:, [0, *native_columns]]
        augmented = scorer(np.r_[y+1, np.zeros(len(negative))], np.vstack([raw, negative]))
        np.testing.assert_array_equal(official, [augmented[k] for k in ("f1_macro", "f1_weighted")])
        remapped = f1_for_maps(counts, maps)

        def check(mapping):
            row = remapped[np.flatnonzero((maps == mapping).all(axis=1)).item()]
            decoded = mapping[winners]
            expected = [f1_score(y, decoded, average=avg, zero_division=0) for avg in ("macro", "weighted")]
            np.testing.assert_allclose(row, expected, rtol=0, atol=1e-12)
            return row.tolist()

        np.testing.assert_allclose(check(historical), official, atol=1e-12, rtol=0)
        for idx in remapped.argmax(axis=0):
            check(maps[idx])
        values.append(remapped)
        rows.append(dict(fold=fold, positives=len(y), source_sha256=data["source"], split_sha256=data["split"],
                         ties=int(((raw[:, 1:] == raw[:, 1:].max(axis=1, keepdims=True)).sum(axis=1)>1).sum()),
                         confusion=counts.tolist(), official=official, identity=check(identity)))
    np.testing.assert_array_equal(np.sort(np.concatenate(test_ids)), all_positive_ids)
    values = np.array(values)
    means = values.mean(axis=0)
    return dict(types_in_release_order=names, metrics=["macro_f1","support_weighted_f1"], folds=rows,
                official=np.mean([r["official"] for r in rows], axis=0).tolist(),
                identity=np.mean([r["identity"] for r in rows], axis=0).tolist(),
                maps_tested=len(maps), best_single_map=means.max(axis=0).tolist(),
                best_single_maps=maps[means.argmax(axis=0)].tolist(),
                best_separate_maps=values.max(axis=1).mean(axis=0).tolist())


if __name__ == "__main__":
    path = RELEASE / "Calculate_Metrics.py"
    assert path.read_bytes() == git("show", f"{REVISION}:Calculate_Metrics.py")
    scorer = load_module(path, "published_auxiliary_calculator").Metric_fun().get_multiclass_metrics
    write_json(HERE / "evidence/table4-auxiliary-f1.json", dict(revision=REVISION, scorer_sha256=digest(path),
               **{version: analyze(version, scorer) for version in ("v20","v32")}))
