"""Trace the selected split-42 target to named HMDD records and bound local scoring effects."""
import hashlib
from io import BytesIO
from itertools import permutations

import numpy as np

from audit_release import REVISION, git
from check_table4_pooled_folds import POOLS, load_fold
from check_v32_label_order_lineage import FORK, collapse, counts, raw_hmdd_orders
from check_v32_native_triplet import OUT, array_hash, inputs, prep
from check_v32_negative_population import paths
from check_v32_release_r4_contract import definition, read_scalar
from research_score import digest, read_json, write_json


def local_f1(pos, neg, touched_pos, touched_neg, threshold):
    # The ideal intervention calls every touched positive and rejects every touched negative.
    p = len(pos)
    untouched_pos = np.sort(pos[~touched_pos])
    untouched_neg = np.sort(neg[~touched_neg])

    def score(cut):
        tp = p - np.searchsorted(untouched_pos, cut)
        fp = len(untouched_neg) - np.searchsorted(untouched_neg, cut)
        return 2 * tp / (p + tp + fp)

    fixed = float(score(threshold))
    best = float(np.max(score(np.r_[np.inf, np.unique(untouched_pos)])))
    raw_tp = int((pos >= threshold).sum())
    raw_fp = int((neg >= threshold).sum())
    gained = int((touched_pos & (pos < threshold)).sum())
    removed = int((touched_neg & (neg >= threshold)).sum())
    assert fixed == 2 * (raw_tp + gained) / (p + raw_tp + gained + raw_fp - removed)
    assert fixed <= best
    return dict(baseline=2 * raw_tp / (p + raw_tp + raw_fp), fixed=fixed, best=best,
                rescued_fn=gained, removed_fp=removed)


def score_touched(score, touched):
    touched_pos = touched.ravel()[score["ids"] // 5]
    pools = {}
    for name in POOLS:
        group = score["draws"][name]
        rows = [local_f1(score["pos"], s, touched_pos, touched.ravel()[ids // 5], score["threshold"])
                for s, ids in zip(group["scores"], group["ids"], strict=True)]
        np.testing.assert_allclose(np.mean([r["baseline"] for r in rows]), score["reference"][name]["f1_validation"],
                                   rtol=0, atol=1e-12)
        pools[name] = rows
    return dict(changed_fit_pairs=int(touched.sum()), test_positives_on_changed_pairs=int(touched_pos.sum()), pools=pools)


def main():
    prior = read_json(OUT / "scalar-label-order-lineage.json")

    def source(rev, name):
        raw = git("show", f"{rev}:{name}")
        assert hashlib.sha256(raw).hexdigest() == prior["source_sha256"][f"{rev}:{name}"]
        return raw

    loader = definition(source(REVISION, "prepareData.py"), "read_association_csv")
    _, labels, *_ = inputs(0, 42)
    to_port = np.array([prep.RELEASE_TYPES.index(n) for n in prep.SOURCE_TYPES])
    records = raw_hmdd_orders(source, labels[:, :, np.argsort(to_port)])
    csvs = dict(local_csv=np.loadtxt(BytesIO(source(FORK, "v3.2_spld_paper/triplets.csv")),
                                     delimiter=",", skiprows=1, dtype=int),
                early_pipeline_csv=np.loadtxt(BytesIO(source(FORK, "v3.2_spld_paper_pipeline/" + prep.ASSOCIATIONS)),
                                              delimiter=",", dtype=int) - 1)
    csvs["local_csv"][:, 2] = to_port[csvs["local_csv"][:, 2]]
    orders = {k: [prep.RELEASE_TYPES.index(n) for n in names] for k, names in
              prior["v32"]["orders_first_to_last"].items()}
    order = orders["historical_names_tissue_5"]
    full = collapse(labels[:, :, np.argsort(to_port)], order)
    all_orders = list(permutations(range(5)))
    folds = []
    all_test = []
    for i in range(5):
        _, _, fold, _, expected, _, _, _, contract = inputs(i, 42)
        score, full_ids = load_fold("v32", i)
        archive, _ = paths(i)
        meta = read_json(archive.with_suffix(".json"))
        assert meta["scores_sha256"] == score["source"] == digest(archive)
        assert meta["split_sha256"] == score["split"] == contract["split_sha256"]
        fit = np.zeros_like(labels)
        m, d, k = fold["train"].T
        fit[m, d, to_port[k]] = True
        target = collapse(fit, order)
        for variants in records.values():
            for rows in variants.values():
                train = rows[fit[tuple(rows.T)]]
                assert len(train) == len(fold["train"])
                np.testing.assert_array_equal(read_scalar(loader, train, labels.shape[:2]), target)
        np.testing.assert_array_equal(target, expected.numpy())
        assert array_hash(target.astype(np.float32)) == meta["fit_target_sha256"]
        scalar_counts = counts(target, 5)
        raw_counts = fit.sum((0, 1)).tolist()
        assert scalar_counts == meta["fit_counts"] and raw_counts == meta["type_loss_counts"]
        same_counts = [o for o in all_orders if counts(collapse(fit, o), 5) == scalar_counts]
        assert same_counts == [tuple(order)]
        masks = {}
        for name, rows in csvs.items():
            train_rows = rows[fit[tuple(rows.T)]]
            assert len(train_rows) == len(fold["train"])
            other = read_scalar(loader, train_rows, labels.shape[:2])
            np.testing.assert_array_equal(other, collapse(fit, orders[name]))
            masks[name] = target != other
        premature = np.where(fit.any(2), full, 0)
        touched = premature != target
        m, d = np.where(touched)
        assert not fit[m, d, premature[m, d] - 1].any()
        origins = {}
        for name in ("val", "test"):
            m, d, k = fold[name].T
            origins[name] = int((touched[m, d] & (to_port[k] + 1 == premature[m, d])).sum())
        assert sum(origins.values()) == int(touched.sum())
        test = fold["test"]
        np.testing.assert_array_equal(score["ids"], np.ravel_multi_index(test.T, labels.shape))
        all_test.extend(score["ids"])
        touched_pos = touched[test[:, 0], test[:, 1]]
        assert np.array_equal(touched.ravel()[score["ids"] // 5], touched_pos)
        masks["collapse_before_split"] = touched
        folds.append(dict(fold=i, split=score["split"], scores=score["source"], target=meta["fit_target_sha256"],
                          scalar_counts=scalar_counts, type_loss_counts=raw_counts, exposed_label_from=origins,
                          variants={name: score_touched(score, mask) for name, mask in masks.items()}))
    np.testing.assert_array_equal(np.sort(all_test), full_ids)
    summary = {}
    for variant in folds[0]["variants"]:
        by_fold = [f["variants"][variant]["pools"] for f in folds]
        summary[variant] = {}
        for metric in ("baseline", "fixed", "best"):
            means = {p: float(np.mean([r[metric] for fold in by_fold for r in fold[p]])) for p in POOLS}
            means["best_of_twenty"] = float(np.mean([
                max(r[metric] for p in POOLS for r in fold[p]) for fold in by_fold
            ]))
            summary[variant][metric] = means
    write_json(OUT / "split42-training-label-order.json",
               dict(split_seed=42, type_names=prep.RELEASE_TYPES, priority_low_to_high=[prep.RELEASE_TYPES[k] for k in order],
                    hmdd_sources={k: v for k, v in prior["source_sha256"].items() if "cuilab_old/" in k},
                    folds=folds, summary=summary))


if __name__ == "__main__":
    main()
