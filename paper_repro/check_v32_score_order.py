"""Certify Table 3 limits from disjoint opposite-class score inversions on K*/T*."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from sklearn.metrics import roc_auc_score

from research_score import HERE, HISTORY, digest, read_json, write_json

OUT = HERE / "evidence/table3-v32"
IDENTITY = tuple(range(5))
ORDERS = list(permutations(IDENTITY))
METRICS = ("precision", "recall", "f1")


def certificate(q, y, n, order):
    used = np.zeros(len(y), dtype=bool)
    pairs = []
    # Rare-class errors weigh more in macro-recall. Any disjoint matching is valid.
    priority = sorted(combinations(IDENTITY, 2), key=lambda ab: (max(n[list(ab)]), -min(n[list(ab)]), ab))
    for a, b in priority:
        left = np.flatnonzero((y == a) & ~used)
        right = np.flatnonzero((y == b) & ~used)
        if not (left.size and right.size):
            continue
        ca, cb = order[a], order[b]
        conflicts = (q[left, ca, None] < q[right, ca]) & (q[left, cb, None] > q[right, cb])
        match = maximum_bipartite_matching(csr_matrix(conflicts), perm_type="column")
        paired = match >= 0
        i, j = left[paired], right[match[paired]]
        pairs.extend(zip(i, j))
        used[i] = used[j] = True

    witness = np.asarray(pairs, dtype=int).reshape(-1, 2)
    i, j = witness.T
    assert len(np.unique(witness)) == witness.size
    a, b = np.array(order)[y[i]], np.array(order)[y[j]]
    assert np.all(a != b) and np.all(q[i,a] < q[j,a]) and np.all(q[i,b] > q[j,b])
    max_support = np.maximum(n[y[i]], n[y[j]])
    loss = sum(Fraction(count, 5 * int(support)) for support, count in Counter(max_support).items())
    r = 1 - loss
    p = 1 - Fraction(len(i), len(y))
    f1 = 2*p*r/(p+r)
    return witness, (p, r, f1)


def run():
    witnesses, report, anchor = {}, {}, {}
    for profile in ("K", "T"):
        folder = HISTORY / f"v32-{profile}_star-1234-cpu"
        rows, bounds, unique_ids = [], [], set()
        for fold in range(1, 6):
            path = folder / f"fold_{fold}.npz"
            with np.load(path) as raw:
                ids, y = raw["test_pos"], raw["truth_pos"].astype(int) - 1
                q = raw["score_pos"][:, 1:]
            keys = set(map(tuple, ids))
            assert keys.isdisjoint(unique_ids) and len(keys) == len(y) == 1571
            unique_ids.update(keys)
            if profile == "K":
                anchor[fold] = ids, y
            else:
                np.testing.assert_array_equal(ids, anchor[fold][0])
                np.testing.assert_array_equal(y, anchor[fold][1])
            n = np.bincount(y, minlength=5)
            assert q.shape == (len(ids), 5) and len(n) == 5 and n.min() > 0 and np.isfinite(q).all()
            np.testing.assert_allclose(q.sum(1), 1, atol=1e-6, rtol=0)
            pred = q.argmax(1)
            p = np.mean(pred == y)
            r = np.mean([(pred[y == a] == a).mean() for a in IDENTITY])
            fold_bounds, matchings = [], []
            for order in ORDERS:
                pairs, limit = certificate(q, y, n, order)
                matchings.append(pairs)
                fold_bounds.append(list(map(float, limit)))
            b = np.array(fold_bounds)
            worst = int(b[:, 1].argmax())
            for name, pos in (("identity", 0), ("largest_recall_bound", worst)):
                witnesses[f"{profile}{fold}_{name}"] = matchings[pos]
            rows.append(dict(fold=fold, sha256=digest(path), support=n.tolist(), raw=[p,r,2*p*r/(p+r)],
                             auc_one_vs_rest=[roc_auc_score(y == a, q[:,a]) for a in IDENTITY],
                             identity_conflicts=len(matchings[0]), identity_upper=b[0].tolist(),
                             largest_recall_bound_mapping=[k+1 for k in ORDERS[worst]],
                             any_mapping_upper=b.max(axis=0).tolist()))
            bounds.append(b)
        bounds = np.asarray(bounds)
        raw_mean = np.mean([r["raw"] for r in rows], axis=0)
        completion = read_json(folder / "completion.json")["top1_five_types"]
        np.testing.assert_allclose(raw_mean, [completion[f"top1_{k}"] for k in METRICS], rtol=0, atol=1e-14)
        def metrics(arr):
            return dict(zip(METRICS, arr.tolist(), strict=True))
        report[profile] = dict(pairs=len(unique_ids), observed=metrics(raw_mean),
                               identity_upper=metrics(bounds[:,0].mean(axis=0)),
                               per_fold_permutation_upper=metrics(bounds.max(axis=1).mean(axis=0)),
                               shared_permutation_upper=metrics(bounds.mean(axis=0).max(axis=0)),
                               mean_auc_by_type=np.mean([r["auc_one_vs_rest"] for r in rows], axis=0).tolist(),
                               folds=rows)
    np.savez_compressed(OUT / "score-order-witnesses.npz", **witnesses)
    write_json(OUT / "score-order-bounds.json", dict(metric_order=METRICS, mappings_per_fold=len(ORDERS),
               witness_indices="zero-based rows in the corresponding archived test_pos", profiles=report))


if __name__ == "__main__":
    run()
