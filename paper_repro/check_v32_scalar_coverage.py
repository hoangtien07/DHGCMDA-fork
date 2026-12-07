"""Bound K*/T* Table 3 metrics under scalar relabeling and optimistic fold completion."""
from fractions import Fraction
from itertools import permutations

import numpy as np

from check_r4_scalar_choices import enumerate_choices
from prepare_v32 import RELEASE_TYPES
from research_score import HERE, HISTORY, digest, read_json, write_json

ORDERS = np.array(list(permutations(range(5))))


def best_completion(tp, fn, extra):
    # For fixed FN, the gain of adding a correct label to a class decreases at each step.
    # Merge the five sorted sequences of exact marginal gains.
    support = tp + fn
    gains = [(Fraction(int(miss), (int(s)+i)*(int(s)+i+1)), k)
             for k, (s, miss) in enumerate(zip(support, fn)) for i in range(extra)]
    allocation = np.bincount([k for _, k in sorted(gains, reverse=True)[:extra]], minlength=5)
    recall = np.mean((tp + allocation) / (support + allocation))
    return recall, allocation


def run():
    source = HERE.parent / "faithful_repro/data/v3.2_ref_MDAv3.2-3.npz"
    with np.load(source) as data:
        axis = [data["type_names"].tolist().index(k) for k in RELEASE_TYPES]
        labels = data["Y"][:, :, axis].astype(bool)
    domain = set(map(tuple, np.argwhere(labels.any(2))))
    assert len(domain) == 8735 and labels.sum() == 11748
    target_n = len(domain) // 5
    profiles, fold_ids = {}, {}
    for name in ("K", "T"):
        folder = HISTORY / f"v32-{name}_star-1234-cpu"
        rows, fixed_orders, seen = [], [], set()
        for fold in range(1, 6):
            path = folder / f"fold_{fold}.npz"
            with np.load(path) as saved:
                ids = saved["test_pos"]
                truth = labels[tuple(ids.T)]
                pred = saved["score_pos"][:, 1:].argmax(1)
                archived = saved["truth_pos"].astype(int) - 1
            if name == "K":
                fold_ids[fold] = ids
            np.testing.assert_array_equal(ids, fold_ids[fold])
            members = set(map(tuple, ids))
            assert members <= domain and len(members) == len(ids) == 1571 and seen.isdisjoint(members)
            seen.update(members)
            np.testing.assert_array_equal(archived, 4 - truth[:, ::-1].argmax(1))
            hits = truth[np.arange(len(ids)), pred]
            tp = np.bincount(pred[hits], minlength=5)
            correct = int(hits.sum())
            extra = target_n - len(ids)
            regular, oracle = enumerate_choices(truth, pred, ORDERS)
            fixed_orders.append(regular)
            # For fixed added TP counts, an extremal allocation of existing FN can
            # be chosen by one priority order (the same convexity argument as R4).
            missed = truth[~hits]
            candidates = {}
            for order in ORDERS:
                fn = np.bincount(order[missed[:, order].argmax(1)], minlength=5)
                key = tuple(fn)
                if key not in candidates:
                    r, alloc = best_completion(tp, fn, extra)
                    candidates[key] = (r, alloc.tolist(), order.tolist())
            fn, (relaxed, alloc, priority) = max(candidates.items(), key=lambda item: item[1][0])
            p, r = correct/len(ids), float(oracle.max())
            pc = (correct + extra)/target_n
            single_errors = truth[(~hits) & (truth.sum(1) == 1)].sum(0)
            # A separate looser check grants all extra correct predictions to every class.
            simple_cap = float(np.mean((tp + extra) / (tp + extra + single_errors)))
            assert r <= relaxed + 1e-14 and relaxed <= simple_cap + 1e-14
            np.testing.assert_allclose(r, max(np.mean(tp/(tp+k)) for k in candidates), rtol=0, atol=1e-15)
            rows.append(dict(fold=fold, archive_sha256=digest(path), tested=len(ids),
                             ambiguous=int((truth.sum(1)>1).sum()), additional_slots=extra,
                             hits=correct, forced_errors=len(ids)-correct, tp=tp.tolist(),
                             observed_recall=float(np.mean([(pred[archived==k]==k).mean() for k in range(5)])),
                             oracle_precision=p, oracle_recall=r, oracle_f1=2*p*r/(p+r),
                             oracle_priority=ORDERS[oracle.argmax()].tolist(),
                             completion_precision=pc, completion_recall=relaxed,
                             completion_f1=2*pc*relaxed/(pc+relaxed), singleton_recall_cap=simple_cap,
                             completion_fn=list(map(int,fn)),
                             completion_priority=priority, completion_added_correct=alloc))
        assert len(seen) == 7855 and len(domain-seen) == 880
        common = np.mean(fixed_orders, axis=0)
        metrics = ("observed_recall", "oracle_precision", "oracle_recall", "oracle_f1",
                   "completion_precision", "completion_recall", "completion_f1", "singleton_recall_cap")
        means = {k: float(np.mean([row[k] for row in rows])) for k in metrics}
        np.testing.assert_allclose(means["observed_recall"], read_json(folder/"completion.json")["top1_five_types"]["top1_recall"])
        profiles[name] = dict(means=means, common_priority_range=[float(common.min()),float(common.max())],
                              forced_errors=sum(row["forced_errors"] for row in rows), folds=rows)
    write_json(HERE / "evidence/table3-v32/scalar-coverage.json",
               dict(label_sha256=digest(source), type_order=RELEASE_TYPES, profiles=profiles))


if __name__ == "__main__":
    run()
