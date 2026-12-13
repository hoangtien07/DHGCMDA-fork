"""Check negative-ID reuse across folds with fixed scores and both class ratios."""
import numpy as np
from sklearn.metrics import auc, precision_recall_curve, roc_auc_score

from check_table4_pooled_folds import POOLS, load_fold
from research_score import HERE, digest, mean, read_json, write_json


def metrics(pos, tp, neg, called, negative_mass):
    weight = negative_mass / len(neg)
    y = np.arange(len(pos) + len(neg)) < len(pos)
    scores = np.r_[pos, neg]
    weights = np.where(y, 1., weight)
    precision, recall, _ = precision_recall_curve(y, scores, sample_weight=weights)
    return dict(auc=float(roc_auc_score(y, scores, sample_weight=weights)), aupr=float(auc(recall, precision)),
                f1_validation=float(2 * tp / (len(pos) + tp + weight * called.sum())))


def disjoint(pool, draw, folds):
    """Rotate the archived draws, then replace collisions with unused same-type IDs."""
    used = set()
    chosen = {}
    replacements = 0
    for step in range(len(folds)):
        i = (draw + step) % len(folds)
        rows = folds[i]["draws"][pool]
        ids, types = rows["ids"], rows["types"]
        j = (draw + i) % len(ids)
        slots = np.arange(ids.shape[1]) + j * ids.shape[1]
        current, kinds = ids[j], types[j]
        assert np.unique(current).size == len(current)
        collisions = np.array([int(v) in used for v in current])
        used.update(current[~collisions].tolist())
        replacements += int(collisions.sum())
        for k in np.unique(kinds[collisions]):
            missing = np.flatnonzero(collisions & (kinds == k))
            remaining = iter(missing)
            slot = next(remaining)
            for offset in range(1, len(ids)):
                backup = (j + offset) % len(ids)
                for col in np.flatnonzero(types[backup] == k):
                    candidate = int(ids[backup, col])
                    if candidate in used:
                        continue
                    used.add(candidate)
                    slots[slot] = backup * ids.shape[1] + col
                    slot = next(remaining, None)
                    if slot is None:
                        break
                if slot is None:
                    break
            assert slot is None, "Archived draws cannot fill the same-type slots"
        np.testing.assert_array_equal(types.ravel()[slots], kinds)
        chosen[i] = slots
    return [chosen[i] for i in range(len(folds))], replacements


def gather(folds, pool, slots):
    ids, scores, called = [], [], []
    for fold, indices in zip(folds, slots, strict=True):
        rows = fold["draws"][pool]
        ids.append(rows["ids"].ravel()[indices])
        s = rows["scores"].ravel()[indices]
        scores.append(s)
        called.append(s >= fold["threshold"])
    return tuple(np.concatenate(values) for values in (ids, scores, called))


def representative_summary(rows, auc_exact, f1_exact):
    expected = dict(auc=auc_exact, f1_validation=f1_exact)
    for k, value in expected.items():
        sampled = np.array([row[k] for row in rows])
        se = sampled.std(ddof=1) / np.sqrt(len(rows))
        np.testing.assert_allclose(sampled.mean(), value, rtol=0, atol=7 * se + 1e-12)
    areas = np.array([row["aupr"] for row in rows])
    return dict(**expected, aupr=float(areas.mean()), aupr_mc_se=float(areas.std(ddof=1) / np.sqrt(len(rows))))


def audit(version, ref):
    folds = []
    for i, source in enumerate(ref["sources"]):
        fold, positives = load_fold(version, i)
        assert fold["source"] == source["scores"] and fold["split"] == source["split"]
        folds.append(fold)
    np.testing.assert_array_equal(np.sort(np.concatenate([f["ids"] for f in folds])), positives)
    pos = np.concatenate([f["pos"] for f in folds])
    tp = sum(int((f["pos"] >= f["threshold"]).sum()) for f in folds)
    n = len(pos)
    results = {}
    for pool in POOLS:
        draws = []
        for draw in range(10):
            indices = [np.arange(len(f["pos"])) for f in folds]
            synced = [idx + draw * len(idx) for idx in indices]
            ids, scores, called = gather(folds, pool, synced)
            distinct, counts = np.unique(ids, return_counts=True)
            previous = ref["pools"][pool]["pooled_draws"][draw]
            assert previous["distinct_negative_ids"] == len(distinct)
            baseline = metrics(pos, tp, scores, called, n)
            for k, value in baseline.items():
                np.testing.assert_allclose(value, previous[k], atol=1e-12, rtol=0)

            # Pick one scored occurrence uniformly per negative ID. Both ratios
            # below use exactly the same representatives and validation calls.
            order = np.argsort(ids, kind="stable")
            starts = counts.cumsum() - counts
            rng = np.random.default_rng(1234 + draw)
            # Conditional expected AUC and F1 over independent draws of one
            # occurrence per ID. Each uncertain ID adds one Bernoulli FP call.
            ordered_pos = np.sort(pos)
            beaten = (2*n - ordered_pos.searchsorted(scores, "left") - ordered_pos.searchsorted(scores, "right")) / (2*n)
            expected_auc = float(np.mean(np.add.reduceat(beaten[order], starts) / counts))
            rates = np.add.reduceat(called[order].astype(int), starts) / counts
            mass = np.array([1.])
            for chance in rates[(rates > 0) & (rates < 1)]:
                mass = np.convolve(mass, [1 - chance, chance])
            np.testing.assert_allclose(mass.sum(), 1., rtol=0, atol=1e-12)
            fp = np.count_nonzero(rates == 1) + np.arange(len(mass))
            raw_f1 = float(mass @ (2 * tp / (n + tp + fp)))
            balanced_f1 = float(mass @ (2 * tp / (n + tp + n / len(distinct) * fp)))
            raw, balanced = [], []
            for _ in range(32):
                pick = order[starts + rng.integers(counts)]
                np.testing.assert_array_equal(ids[pick], distinct)
                a = metrics(pos, tp, scores[pick], called[pick], len(distinct))
                b = metrics(pos, tp, scores[pick], called[pick], n)
                np.testing.assert_allclose(a["auc"], b["auc"], rtol=0, atol=1e-12)
                raw.append(a)
                balanced.append(b)
            staggered = [idx + ((draw + i) % 10) * len(idx) for i, idx in enumerate(indices)]
            base_ids, base_neg, base_calls = gather(folds, pool, staggered)
            slots, replacements = disjoint(pool, draw, folds)
            new_ids, new_neg, new_calls = gather(folds, pool, slots)
            assert len(np.unique(new_ids)) == len(new_ids) == n
            assert not np.isin(new_ids, positives).any()
            assert replacements == int((new_ids != base_ids).sum())
            draws.append(dict(negative_ids=len(distinct), positive_fraction=n / (n + len(distinct)),
                              all_positive_f1=2*n / (2*n + len(distinct)), baseline=baseline,
                              unique_raw=representative_summary(raw, expected_auc, raw_f1),
                              unique_standardized=representative_summary(balanced, expected_auc, balanced_f1),
                              staggered=metrics(pos, tp, base_neg, base_calls, n),
                              disjoint=metrics(pos, tp, new_neg, new_calls, n), replacements=replacements))
        summary = {k: mean([d[k] for d in draws]) for k in
                   ("baseline", "unique_raw", "unique_standardized", "staggered", "disjoint")}
        for method in ("unique_raw", "unique_standardized"):
            errors = [d[method]["aupr_mc_se"] for d in draws]
            summary[method]["aupr_mc_se"] = float(np.linalg.norm(errors) / len(errors))
        summary.update(mean([dict(negative_ids=d["negative_ids"], positive_fraction=d["positive_fraction"],
                                  all_positive_f1=d["all_positive_f1"], replacements=d["replacements"]) for d in draws]))
        results[pool] = dict(summary=summary, draws=draws)
    return dict(positives=n, pools=results)


if __name__ == "__main__":
    path = HERE / "evidence/table4-pooled-folds.json"
    baseline = read_json(path)
    versions = {v: audit(v, baseline[v]) for v in ("v20", "v32")}
    write_json(HERE / "evidence/table4-unique-negatives.json",
               dict(reference_sha256=digest(path), representatives_per_draw=32, versions=versions))
