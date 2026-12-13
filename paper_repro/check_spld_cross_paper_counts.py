"""Test the two printed SPLD rows with exact hit arithmetic on the recovered five folds."""
from fractions import Fraction as F
from math import ceil, floor, lcm

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from audit_table3_baselines import TABLE
from research_score import BUNDLE, HERE, digest, read_json, read_npz, write_json


def interval(text):
    half = F(1, 2*10**len(text.split(".")[1]))
    return F(text)-half, F(text)+half


def metrics(hits, sizes, supports):
    n = sum(sizes)
    h = [sum(row) for row in hits]
    return {
        "precision": F(sum(h), n),
        "micro_recall_by_fold": sum(F(count, t) for count, t in zip(h, supports)) / 5,
        "pair_recall": sum(F(v, k) for row in hits for k, v in enumerate(row, 1)) / n,
        "pair_f1": sum(F(2*v, k+1) for row in hits for k, v in enumerate(row, 1)) / n,
        "harmonic_by_fold": sum(F(2*count, s+t) for count, s, t in zip(h, sizes, supports)) / 5,
    }


def run():
    data = BUNDLE / "v32-labels.npz"
    audit = read_json(HERE / "evidence/table3-v32/baselines.json")
    assert digest(data) == audit["sources"][data.relative_to(HERE.parent).as_posix()]
    y = read_npz(data)["labels"]
    ids = np.argwhere(y.any(2))
    np.random.RandomState(0).shuffle(ids)
    folds = np.split(ids, 5)
    counts = [np.bincount(y[tuple(f.T)].sum(1).astype(int), minlength=6)[1:].tolist() for f in folds]
    assert counts == audit["pair_counts_by_fold_and_multiplicity"]
    sizes = [sum(row) for row in counts]
    supports = [sum(k*v for k, v in enumerate(row, 1)) for row in counts]
    n = sum(sizes)
    assert sizes == [1747]*5 and supports == audit["true_types"]
    original = ["0.621637", "0.462275", "0.506836"]
    lines = TABLE.read_text(encoding="utf-8").splitlines()
    index = lines.index("SPLDHyperAWNTF")+1
    later = lines[index:index+3]
    assert later == ["0.6219", "0.4624", "0.5304"]
    totals = []
    for precision in (original[0], later[0]):
        lo, hi = interval(precision)
        assert ceil(n*lo) == floor(n*hi)
        totals.append(ceil(n*lo))
    extra = totals[1] - totals[0]
    assert extra == 2

    # Pair-F1 values are integer multiples of 1/(30*n), even before fixing the
    # all-five-label hits. Check the article's printed interval, not just its center.
    divisor = lcm(*(F(2, k+1).denominator for k in range(1, 6)))
    lo, hi = interval(original[2])
    unit = divisor*n
    nearest = [int(floor(F(original[2])*unit)), int(ceil(F(original[2])*unit))]
    assert ceil(lo*unit) > floor(hi*unit)
    # Both rows interpreted as pair-recall: every five-label pair always hits.
    # With g added hits and l removed hits, g=l+2, net credit gain <= g-l/4.
    required_gain = n*(interval(later[2])[0] - interval(original[2])[1])
    losses = ceil((required_gain-extra)/F(3,4))
    # Sharpen using the finite numbers of 4-, 3-, 2-, and 1-label pairs.
    capacities = np.sum(counts, axis=0).tolist()
    def least_lost_credit(number):
        lost = F(0)
        for k in (4, 3, 2, 1):
            take = min(number, capacities[k-1])
            lost += F(take, k)
            number -= take
        assert number == 0
        return lost
    while losses+extra-least_lost_credit(losses) < required_gain:
        losses += 1

    # Construct two nested hit sets. Choose two extra single-label hits in
    # one fold, then search for the first paper's compatible hit counts.
    for added_fold in range(5):
        later_hits = np.zeros((5, 5), dtype=int)
        later_hits[added_fold, 0] = extra
        keys = ["precision", "micro_recall_by_fold", "pair_recall", "micro_recall_by_fold", "harmonic_by_fold"]
        coeff = []
        for j in range(25):
            basis = np.zeros((5,5), int)
            basis.flat[j] = 1
            m = metrics(basis.tolist(), sizes, supports)
            coeff.append([float(m[key]) for key in keys])
        offset = metrics(later_hits.tolist(), sizes, supports)
        limits = [interval(x) for x in [*original, *later[1:]]]
        shifts = [0, 0, 0, offset[keys[3]], offset[keys[4]]]
        low = np.zeros((5,5), dtype=int)
        low[:,4] = np.array(counts)[:,4]
        fit = milp(np.zeros(25), integrality=np.ones(25),
                   bounds=Bounds(low.ravel(), (counts-later_hits).ravel()),
                   constraints=[LinearConstraint(np.kron(np.eye(5), np.ones(5)), totals[0]/5-50, totals[0]/5+50),
                                LinearConstraint(np.array(coeff).T*1e6,
                       [float(a-c)*1e6 for (a,b),c in zip(limits, shifts)],
                       [float(b-c)*1e6 for (a,b),c in zip(limits, shifts)])])
        if fit.status == 2:
            continue
        assert fit.success, fit.message
        old = np.rint(fit.x).astype(int).reshape(5,5)
        new = old + later_hits
        assert (low <= old).all() and (new <= counts).all()
        m1, m2 = [metrics(h.tolist(), sizes, supports) for h in (old,new)]
        values = [m1[k] for k in keys[:3]] + [m2["precision"], m2[keys[3]], m2[keys[4]]]
        assert all(interval(x)[0] < value < interval(x)[1] for x,value in zip(original+later, values))
        break
    else:
        raise ValueError("No nested hit-set witness found")
    # Construct actual Top-1 calls on the labelled IDs. Groups share the same
    # deterministic ordering so nested hit counts translate to exactly two changes.
    realised, changes = [], 0
    for f, ids in enumerate(folds):
        labels = y[tuple(ids.T)].astype(bool)
        multiplicity = labels.sum(1)
        predictions = []
        for h in (old, new):
            hit = np.zeros(len(ids), dtype=bool)
            for k, successes in enumerate(h[f], 1):
                hit[np.flatnonzero(multiplicity == k)[:successes]] = True
            pred = np.where(hit, labels.argmax(1), (~labels).argmax(1))
            np.testing.assert_array_equal(labels[np.arange(len(ids)), pred], hit)
            predictions.append(pred)
        changes += int((predictions[0] != predictions[1]).sum())
        row = []
        for i, pred in enumerate(predictions):
            hit = labels[np.arange(len(ids)), pred]
            row.extend([hit.mean(), hit.sum()/multiplicity.sum(),
                        (hit/multiplicity).mean() if i == 0 else 2*hit.sum()/(len(hit)+multiplicity.sum())])
        realised.append(row)
    np.testing.assert_allclose(np.mean(realised, axis=0), list(map(float, values)), atol=1e-14, rtol=0)
    assert changes == extra
    return dict(tensor_sha256=digest(data), fold_sizes=sizes, fold_labels=supports, counts=counts,
                original_printed=original, later_printed=later, hit_totals=totals,
                original_pair_f1_neighbours=[str(F(i,unit)) for i in nearest],
                both_pair_recall_minimum_changes_lower_bound=2*losses+extra,
                original_hits_by_fold_and_label_count=old.tolist(), later_hits_by_fold_and_label_count=new.tolist(),
                changed_hit_status=int((new-old).sum()), witness_values=[str(v) for v in values],
                witness_decimals=list(map(float,values)))


if __name__ == "__main__":
    write_json(HERE / "evidence/table3-v32/spld-cross-paper-counts.json", run())
