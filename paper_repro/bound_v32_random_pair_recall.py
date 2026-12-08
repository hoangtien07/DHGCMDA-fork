"""Finite-population certificate for multilabel Top-1 recall under uniform equal pair folds."""
from fractions import Fraction
from itertools import permutations, product
from math import comb

import numpy as np
from scipy.stats import hypergeom

from research_score import BUNDLE, HERE, digest, read_json, write_json

FOLDS = 5
N = 8735
SIZE = N // FOLDS
TAIL = Fraction(1, 10**11)
THRESHOLD = Fraction("0.84205")


def lower_tail(marked, last):
    """Exact hypergeometric probability of at most last marked pairs in one fold."""
    first = max(0, SIZE - (N - marked))
    if last < first:
        return Fraction(0)
    ways = comb(marked, first) * comb(N-marked, SIZE-first)
    total = ways
    for k in range(first, last):
        ways, remainder = divmod(ways * (marked-k) * (SIZE-k),
                                 (k+1) * (N-marked-SIZE+k+1))
        assert remainder == 0
        total += ways
    return Fraction(total, comb(N, SIZE))


def interval(total):
    # SciPy proposes endpoints; only exact integer counts certify the tails.
    lo = int(hypergeom.ppf(float(TAIL), N, total, SIZE))
    hi = int(hypergeom.isf(float(TAIL), N, total, SIZE))
    low = lower_tail(total, lo-1)
    high = lower_tail(N-total, SIZE-hi-1)
    assert low <= TAIL and high <= TAIL and FOLDS*lo <= total <= FOLDS*hi
    # Every vertex of the box with fixed sum is a permutation of this vector.
    spread = hi-lo
    extreme = [lo+max(0, min(spread, total-FOLDS*lo-j*spread)) for j in range(FOLDS)]
    assert sum(extreme) == total
    return dict(total=total, lo=lo, hi=hi, extreme=extreme,
                lower_tail=float(low), upper_tail=float(high)), low+high


def dot(left, right):
    return sum(x*y for x,y in zip(left, right, strict=True))


def certificate():
    path = BUNDLE / "v32-labels.npz"
    assert digest(path) == read_json(BUNDLE/"manifest.json")["files"][path.relative_to(HERE.parent).as_posix()]
    with np.load(path) as data:
        labels = data["labels"]
        truth = labels[labels.any(axis=2)].astype(bool)
        order = truth.sum(0).argsort()
        names = data["channels"][order].tolist()
    truth = truth[:, order]
    totals = truth.sum(0)
    assert truth.shape == (N, 5) and names == ["epigenetics","genetics","circulation","tissue","target"]
    ambiguous = truth[:, :3].sum(1) == 0
    ambiguous &= truth[:, 3:].all(1)
    fixed = truth[~ambiguous]
    misses = fixed.sum(0) - np.bincount(fixed.argmax(1), minlength=5)
    counts = dict(zip(names, map(int,totals)))
    for cls, missed in zip(names, misses):
        if missed:
            counts["miss_"+cls] = int(missed)
    counts["tissue_target_only"] = int(ambiguous.sum())
    assert sum(misses)+ambiguous.sum() == truth.sum()-N == 3013
    bounds = {}
    fail = Fraction(0)
    for key, total in counts.items():
        bounds[key], prob = interval(total)
        fail += FOLDS * prob
    for a, b in zip(names[:2],names[1:3]):
        assert bounds[a]["hi"] < bounds[b]["lo"]
    assert bounds[names[2]]["hi"] < min(bounds[k]["lo"] for k in names[3:])
    assert bounds[names[0]]["lo"] > 0

    penalties = {}
    for cls, missed in zip(names, misses):
        if missed:
            m = int(missed)
            max_dot = dot(bounds["miss_"+cls]["extreme"], bounds[cls]["extreme"])
            penalties[cls] = Fraction(m*m, max_dot)
    shared = bounds["tissue_target_only"]
    ceiling = 0
    for perm in set(permutations(bounds["tissue"]["extreme"])):
        maxima = sorted(map(max, perm, bounds["target"]["extreme"]), reverse=True)
        ceiling = max(ceiling, dot(shared["extreme"], maxima))
    # Select which class supplies the larger denominator in each fold first.
    # Each support vector can then be optimized independently by rearrangement.
    independent = 0
    for mask in product((False, True), repeat=FOLDS):
        combined = 0
        for cls, side in (("tissue", True), ("target", False)):
            weights = sorted((w if take == side else 0 for w, take in zip(shared["extreme"], mask)),
                             reverse=True)
            combined += dot(weights, bounds[cls]["extreme"])
        independent = max(independent, combined)
    assert independent == ceiling
    penalties["tissue_target_only"] = Fraction(shared["total"]**2, ceiling)
    cap = 1 - sum(penalties.values()) / (FOLDS * len(names))
    assert cap < THRESHOLD and fail <= 2*FOLDS*len(counts)*TAIL

    # Verify the forced-miss identity against an independent rowwise oracle.
    rng = np.random.default_rng(1234)
    for _ in range(20):
        exact_score = Fraction(0)
        for ids in np.split(rng.permutation(N), FOLDS):
            fold = truth[ids]
            s = list(map(int,fold.sum(0)))
            assert s[0] < s[1] < s[2] < min(s[3:])
            rest = fold[~ambiguous[ids]]
            lost = rest.sum(0) - np.bincount(rest.argmax(1), minlength=5)
            cost = sum(Fraction(int(v),den) for v,den in zip(lost,s))
            cost += Fraction(int(ambiguous[ids].sum()), max(s[3:]))
            chosen = np.where(fold, np.array(s), SIZE+1).argmin(1)
            assert fold[np.arange(SIZE), chosen].all()
            tp = np.bincount(chosen, minlength=5)
            gain = sum(Fraction(int(v),den) for v,den in zip(tp,s))
            assert cost + gain == 5
            exact_score += gain/25
        assert exact_score <= cap
    precision_hits = [h for h in range(N+1) if Fraction("0.79145") <= Fraction(h,N) <= Fraction("0.79155")]
    assert precision_hits == [6914]
    minimum_missed = int(truth.sum()) - precision_hits[0]
    joint_upper = 1 - Fraction(minimum_missed, FOLDS * len(names) * SIZE)
    return dict(population=N, fold_size=SIZE, draws_without_replacement=True, folds=FOLDS,
                label_sha256=digest(path), threshold=float(THRESHOLD), tail_budget=str(TAIL),
                bounds=bounds, penalties={k:str(v) for k,v in penalties.items()},
                cap_fraction=str(cap), cap=float(cap), union_bound=float(fail),
                conservative_probability_bound=str(2*FOLDS*len(counts)*TAIL),
                if_pair_precision_rounds_to_paper=dict(hits=precision_hits[0], missed=minimum_missed,
                                                       recall_upper=str(joint_upper), value=float(joint_upper)))


if __name__ == "__main__":
    write_json(HERE / "evidence/table3-v32/split-review/random-recall-certificate.json", certificate())
