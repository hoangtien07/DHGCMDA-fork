"""Identify v2 scalar supervision from pinned CSV, loss counts, and recorded fit inputs."""
import ast
import hashlib
import types
from io import BytesIO
from itertools import permutations
from math import prod

import numpy as np
from scipy.optimize import linear_sum_assignment

from audit_release import DATASET, REVISION, git
from check_v20_release_triplet import archive_path, array_hash, inputs
from check_v32_release_r4_contract import definition, read_scalar
from research_score import HERE, digest, read_json, write_json


def priority_target(mask, order):
    target = np.zeros(mask.shape[:2], dtype=int)
    for k in order:
        target[mask[:, :, k]] = k + 1
    return target


def histogram(target):
    return np.bincount(target.ravel(), minlength=5)[1:].tolist()


def compare_graphs(kernel, view, matrices):
    baseline_h = baseline_g = None
    results = {}
    for name, matrix in matrices.items():
        features = np.hstack((matrix.astype(np.float32), view))
        h = kernel.construct_H_with_KNN(features, [13], False)
        g = kernel._generate_G_from_H(h).numpy()
        assert h.shape == g.shape == (len(matrix), len(matrix))
        assert (h.sum(0) == 13).all() and np.isfinite(g).all()
        if name == "release":
            baseline_h, baseline_g = h, g
        changed = (h != baseline_h)
        results[name] = dict(changed_centers=int(changed.any(axis=0).sum()),
                             replaced_members=int(changed.sum() // 2),
                             propagation_changed_cells=int((g != baseline_g).sum()),
                             propagation_max_delta=float(np.abs(g - baseline_g).max()))
    return results


def main():
    def blob(name):
        return git("show", f"{REVISION}:{name}")

    raw = blob(f"{DATASET}/multi_all_mirna_disease_pairs_without_negative.csv")
    rows = np.loadtxt(BytesIO(raw), delimiter=",", dtype=int) - 1
    loader = definition(blob("prepareData.py"), "read_association_csv")
    trainer = ast.parse(blob("main_experiments_hetero1.py"))
    criterion, = [n for n in trainer.body if getattr(n, "name", None) == "SimplifiedMultiTypeAssociationLoss"]
    counts, = [ast.literal_eval(n.value) for n in ast.walk(criterion)
               if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "counts" for t in n.targets)]
    data, _, _, _ = inputs(0)
    labels = data["Y"].astype(bool)
    assert len(rows) == len(np.unique(rows, axis=0)) == int(labels.sum()) and labels[tuple(rows.T)].all()
    full = read_scalar(loader, rows, labels.shape[:2])
    assert histogram(full) == counts
    orders = list(permutations(range(4)))
    candidates = {}
    matching = []
    for order in orders:
        target = priority_target(labels, order)
        hist = histogram(target)
        key = "".join(str(k + 1) for k in order)
        candidates[key] = dict(full_counts=hist, changed_full_pairs=int(np.count_nonzero(target != full)))
        if hist == counts:
            np.testing.assert_array_equal(target, full)
            matching.append(order)
    assert matching
    # For each pair the released label maximizes this strictly ordered utility.
    # Matching the class counts fixes total utility, hence every pair must retain its maximizer.
    utility = np.zeros(5, dtype=int)
    utility[np.array(matching[0]) + 1] = np.arange(1, 5)
    maximum = np.where(labels, utility[1:], 0).max(axis=2)
    np.testing.assert_array_equal(maximum, utility[full])
    assert int(maximum.sum()) == int(utility[1:] @ counts)
    # Independent check allowing different priorities on every multitype pair.
    multi = labels.sum(axis=2) > 1
    slots = np.repeat(np.arange(4), np.asarray(counts) - np.asarray(histogram(full[~multi])))
    cost = np.where(labels[multi][:, slots], (full[multi, None] == slots + 1).astype(int), len(slots) + 1)
    row, col = linear_sum_assignment(cost)
    assert len(row) == int(multi.sum()) == len(slots) and np.all(cost[row, col] == 1)
    bundled_m1 = np.loadtxt(BytesIO(blob(f"{DATASET}/M_GSM.txt"))).astype(np.float32)
    kernel = types.ModuleType("v20_pinned_knn")
    exec(compile(blob("hypergraph_construct_KNN.py"), "pinned_knn", "exec"), kernel.__dict__)
    csv_hash = hashlib.sha256(raw).hexdigest()
    folds = []
    for i in range(5):
        data, _, split, source = inputs(i)
        path = archive_path("bundled", i)
        saved = read_json(path.with_suffix(".json"))
        assert saved["split_sha256"] == source["scores_sha256"] and saved["scores_sha256"] == digest(path)
        assert saved["release"] == REVISION and saved["fit"]["release_csv_sha256"] == csv_hash
        fit = np.zeros_like(labels)
        fit[tuple(split["train"].T)] = True
        train_rows = rows[fit[tuple(rows.T)]]
        target = read_scalar(loader, train_rows, full.shape)
        assert histogram(target) == saved["fit"]["scalar_fit_counts"]
        swap = np.array([0, 1, 2, 4, 3])
        alternate_priority = priority_target(fit, (0, 1, 3, 2))
        matrices = dict(release=target, priority_only=alternate_priority,
                        code_only=swap[target], both=swap[alternate_priority])
        graph_changes = {}
        hashes = []
        for name in ("sim_m1", "sim_m2", "sim_d1", "sim_d2"):
            view = bundled_m1 if name == "sim_m1" else data[name]
            view = np.asarray(view, dtype=np.float32)
            assert array_hash(view) == saved["views"][name]["bundled"]
            assoc = target if name.startswith("sim_m") else target.T
            hashes.append(array_hash(np.concatenate((assoc.astype(np.float32), view), axis=1)))
            graph_changes[name] = compare_graphs(
                kernel, view, {key: mat if name.startswith("sim_m") else mat.T for key, mat in matrices.items()}
            )
        assert hashes == saved["knn_input_hashes"]
        changed = {}
        for order in orders:
            alternate = priority_target(fit, order)
            key = "".join(str(k + 1) for k in order)
            changed[key] = int(np.count_nonzero(alternate != target))
            if order in matching:
                assert changed[key] == 0
            # A bijection of numeric labels preserves the winning row if rows stay in order.
            renamed = train_rows.copy()
            renamed[:, 2] = np.asarray(order)[train_rows[:, 2]]
            coded = read_scalar(loader, renamed, full.shape)
            decode = np.r_[0, 1 + np.argsort(order)]
            np.testing.assert_array_equal(decode[coded], target)
        fit_size = fit.sum(2)
        present = fit.any(2)
        winner_kept = (fit & (np.arange(1, 5) == full[:, :, None])).any(2)
        ambiguous = (~winner_kept) & (fit_size > 1)
        lost = present & ~winner_kept
        assert int(lost.sum()) == saved["fit"]["scalar_changed_if_collapse_before_split"]
        folds.append(dict(fold=i, split_sha256=saved["split_sha256"], scores_sha256=saved["scores_sha256"],
                          scalar_sha256=array_hash(target.astype(np.float32)), knn_input_sha256=hashes,
                          fit_pairs=int(present.sum()), fit_multitype_pairs=int((fit_size > 1).sum()),
                          full_winner_absent=int(lost.sum()), ambiguous_without_csv=int(ambiguous.sum()),
                          possible_fit_targets_without_csv=prod(map(int, fit_size[ambiguous])),
                          changed_fit_pairs_by_priority=changed,
                          graphs_swapping_codes_3_4=graph_changes))
    write_json(HERE / "evidence/table4-v20/training-label-order.json",
               dict(release=REVISION, csv_sha256=csv_hash, codes=["circulation", "epigenetics", "target", "genetics"],
                    release_loss_counts=counts, raw_counts=labels.sum(axis=(0, 1)).tolist(),
                    full_pairs=int((full != 0).sum()), utility_by_code=utility[1:].tolist(),
                    full_multitype_pairs=int(multi.sum()), max_changed_pairs_at_fixed_counts=0,
                    maximum_total_utility=int(maximum.sum()), priority_orders_low_to_high=candidates, folds=folds))


if __name__ == "__main__":
    main()
