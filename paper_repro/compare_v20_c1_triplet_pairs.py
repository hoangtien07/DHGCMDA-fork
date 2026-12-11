"""Compare frozen C1 and triplet existence heads on the intersection of held-out pairs."""

import numpy as np
from check_case_rank_bounds import binary_pairs
from check_v20_release_triplet import CV, archive_path, array_hash, inputs, sample_pairs, supervision
from check_v20_view_routing import folder
from research_score import digest, read_json, write_json
from score_v20_release_population import evaluate
from trace_release_fit_negatives import C1, OUT as TRACE


MASK = C1.parent.parent / "v20-pair-mask"
METRICS = ("expected_auc", "expected_draw_aupr", "expected_draw_f1")


def pair_ids(rows, shape):
    return np.ravel_multi_index((rows[..., 0], rows[..., 1]), shape).ravel()


def c1_inputs(full):
    archives = []
    for i in range(5):
        with np.load(C1 / f"fold_{i + 1}.npz") as saved:
            archives.append(dict(saved))
    loss_path = TRACE / "v20-fit-loss-ids.npz"
    assert digest(loss_path) == read_json(TRACE / "v20-fit-loss-trace.json")["ids_zero_based_sha256"]
    results = []
    for i, a in enumerate(archives):
        record = read_json(folder(i + 1) / "release.json")
        assert {k: array_hash(v) for k, v in a.items()} == record["output_sha256"]
        assert array_hash(full) == record["fold_inputs"][4]
        pos, neg = [pair_ids(a[k], full.shape) for k in ("test_pos", "test_neg")]
        for col, (name, held) in enumerate((("test_pos", pos), ("test_neg", neg))):
            train = np.concatenate([f[name] for j, f in enumerate(archives) if j != i])
            assert record["fold_inputs"][2][col] == array_hash(train)
            train_ids = pair_ids(train, full.shape)
            assert not np.intersect1d(held, train_ids).size
            if name == "test_neg":
                with np.load(loss_path) as traced:
                    sampled = pair_ids(traced[f"fold{i}_loss_negatives"], full.shape)
                assert np.isin(sampled, train_ids).all()
        np.testing.assert_array_equal(full.ravel()[pos], a["truth_pos"].ravel())
        assert (full.ravel()[pos] > 0).all() and not full.ravel()[neg].any()
        masked = full.copy()
        masked.ravel()[pos] = 0
        edge = np.argwhere(masked > 0).astype(np.int64).T
        guard = read_json(MASK / f"fold-{i + 1}-guard.json")["edges"]
        assert array_hash(edge) == guard["('miRNA', 'associates', 'disease')"]
        assert array_hash(edge[::-1]) == guard["('disease', 'associates', 'miRNA')"]
        scores, hashes = {}, {}
        for arm in ("A", "B", "C"):
            path = C1 / f"fold_{i + 1}.npz" if arm == "A" else MASK / f"fold-{i + 1}-{arm}.npz"
            with np.load(path) as z:
                for k in ("test_pos", "test_neg", "truth_pos", "truth_neg"):
                    np.testing.assert_array_equal(z[k], a[k])
                values = np.full(full.size, np.nan, dtype=np.float32)
                values[pos], values[neg] = z["score_pos"][:, 0], z["score_neg"][:, 0]
                scores[arm] = values
            hashes[arm] = digest(path)
        results.append(dict(pos=pos, neg=neg, scores=scores, hashes=hashes))
    return results


def balanced_cut(pos, neg):
    # F1 on validation with equal total weight for each class; highest threshold wins a tie.
    cuts = np.unique(np.r_[pos, neg])[::-1]
    tp = len(pos) - np.searchsorted(np.sort(pos), cuts)
    fp = len(neg) - np.searchsorted(np.sort(neg), cuts)
    f1 = 2 * tp * len(neg) / ((len(pos) + tp) * len(neg) + fp * len(pos))
    return float(cuts[np.argmax(f1)])


def common_cells():
    known = binary_pairs()
    data, _, _, _ = inputs(0)
    full, _, _ = supervision(data["Y"], np.argwhere(data["Y"]))
    c1 = c1_inputs(full.numpy())
    cells, all_pos = [], []
    unseen_by_fold = []
    for j in range(5):
        data, args, fold, split = inputs(j)
        target, _, fit = supervision(data["Y"], fold["train"])
        fit_pos = np.flatnonzero(target.numpy())
        _, sampled = sample_pairs(fold, known.shape, args)
        fit_neg = pair_ids(sampled, known.shape)
        ref = read_json(archive_path("bundled", j).with_suffix(".json"))
        path = CV / f"bundled-fold{j}-population.npy"
        meta = read_json(path.with_suffix(".json"))
        assert ref["fit"] == fit and array_hash(sampled) == ref["negative_ids"]
        assert meta["split_sha256"] == split["scores_sha256"] == ref["split_sha256"]
        assert digest(path) == meta["tensor_sha256"] and meta["epoch"] == ref["selected_epoch"]
        ex = np.load(path, mmap_mode="r")[:, :, 0].ravel()
        ids = {k: np.unique(pair_ids(fold[k], known.shape)) for k in ("test", "val", "val_neg", "test_negs")}
        unseen = np.setdiff1d(ids["test"], np.r_[fit_pos, ids["val"]])
        unseen_by_fold.extend(unseen)
        held_pos = np.setdiff1d(unseen, ids["val_neg"])
        val_pos = np.setdiff1d(ids["val"], np.r_[fit_pos, ids["test"]])
        for i, old in enumerate(c1):
            pos = np.intersect1d(held_pos, old["pos"])
            neg = np.setdiff1d(old["neg"][~known.ravel()[old["neg"]]], np.r_[fit_neg, ids["val_neg"]])
            drawn = np.intersect1d(neg, ids["test_negs"])
            vp = np.intersect1d(val_pos, old["pos"])
            vn = np.intersect1d(ids["val_neg"], old["neg"])
            vn = np.setdiff1d(vn[~known.ravel()[vn]], fit_neg)
            assert not np.intersect1d(np.r_[pos, neg], np.r_[vp, vn, fit_pos, fit_neg]).size
            assert min(len(pos), len(vp), len(vn)) > 0 and len(drawn) >= len(pos)
            row = dict(c1_fold=i + 1, triplet_fold=j, triplet_epoch=meta["epoch"], positives=len(pos),
                       calibration_positives=len(vp), calibration_negatives=len(vn),
                       drawn_candidates=len(drawn), broad_candidates=len(neg),
                       id_hashes={k: array_hash(v) for k, v in (("pos", pos), ("drawn", drawn), ("broad", neg),
                                                                ("val_pos", vp), ("val_neg", vn))},
                       triplet_tensor_sha256=meta["tensor_sha256"], arms={})
            all_pos.extend(pos)
            cells.append((row, {**old["scores"], "triplet": ex}, pos, drawn, neg, vp, vn))
    assert len(all_pos) == len(np.unique(all_pos))
    c1_held = np.concatenate([o["pos"] for o in c1])
    assert len(np.unique(c1_held)) == len(c1_held) == 1340
    assert len(np.unique(unseen_by_fold)) == len(unseen_by_fold) == 1367
    intersect = np.intersect1d(c1_held, unseen_by_fold)
    assert np.isin(all_pos, intersect).all()
    coverage = dict(positives=len(all_pos), c1_test_pairs=len(c1_held), triplet_unseen_pairs=len(unseen_by_fold),
                    common_before_validation_negative_exclusion=len(intersect))
    return cells, coverage, [o["hashes"] for o in c1]


def summarize():
    cells, broad_ids, drawn_ids = [], [], []
    matched, coverage, hashes = common_cells()
    for row, scores, pos, drawn, neg, vp, vn in matched:
        for name, values in scores.items():
            threshold = balanced_cut(values[vp], values[vn])
            result = dict(threshold=threshold)
            for pool, candidates in (("drawn", drawn), ("broad", neg)):
                measures = evaluate(values[pos], values[candidates], threshold)
                result[pool] = {k: measures[k] for k in METRICS}
            row["arms"][name] = result
        broad_ids.extend(neg)
        drawn_ids.extend(drawn)
        cells.append(row)
    assert len(cells) == 25
    summary = {}
    weights = [r["positives"] for r in cells]
    for pool in ("drawn", "broad"):
        summary[pool] = {
            arm: {k: float(np.average([r["arms"][arm][pool][k] for r in cells], weights=weights)) for k in METRICS}
            for arm in cells[0]["arms"]
        }
    write_json(CV / "c1-common-pair-comparison.json", dict(
        **coverage,
        unique_drawn_negatives=len(np.unique(drawn_ids)),
        unique_broad_negatives=len(np.unique(broad_ids)), c1_hashes=hashes,
        summary=summary, cells=cells))


if __name__ == "__main__":
    summarize()
