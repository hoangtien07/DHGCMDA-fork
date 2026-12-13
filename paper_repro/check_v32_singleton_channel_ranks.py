"""Rank singly annotated held-out pairs by each frozen v3.2 type channel."""
import numpy as np
from sklearn.metrics import roc_auc_score

from check_table4_test_draw_mask import sample_pairs
from check_v32_native_triplet import inputs, prep, array_hash
from check_v32_negative_population import paths
from research_score import HERE, digest, read_json, write_json


MATCHES = ("equal_fraction", "equal_counts", "equal_fraction_no_fit_negative",
           "within_1_percentage_point", "within_5_percentage_points")


def count_wins(a, b):
    # Count twice the concordance numerator, so ties contribute exactly one.
    b = np.sort(b)
    return int((b.searchsorted(a, "left") + b.searchsorted(a, "right")).sum())


def compare(y, scores, frequency, group):
    contributions = {}
    for g in np.unique(group):
        i = group == g
        p, q = i & y, i & ~y
        size = int(p.sum() * q.sum())
        if not size:
            continue
        credit = count_wins(scores[p], scores[q])
        baseline = count_wins(frequency[p], frequency[q])
        assert credit == round(2*size*roc_auc_score(y[i], scores[i]))
        assert baseline == round(2*size*roc_auc_score(y[i], frequency[i]))
        contributions[int(g)] = np.array([credit, baseline, size, int(p.sum()), 1])
    return contributions


def matched_frequencies(actual, channels, diseases, counts, exposed, names):
    """Count paired ordering outcomes inside each disease, before any pooling across folds."""
    totals = np.zeros((len(names), 3, 3), dtype=int)
    matched = np.zeros((len(names), len(MATCHES), 3, 3), dtype=int)
    diseases_with_ties = [set() for _ in names]
    denominators = counts.sum(axis=1) + len(names)
    for disease in np.unique(diseases):
        rows = np.flatnonzero(diseases == disease)
        for k in range(len(names)):
            a, b = rows[actual[rows] == k], rows[actual[rows] != k]
            if not len(a) or not len(b):
                continue
            numerator = counts[:, k] + 1
            # Compare the smoothed fractions by integer cross-multiplication.
            cross = numerator[a, None]*denominators[b] - numerator[b]*denominators[a, None]
            prior_order = 1 + np.sign(cross)
            model_order = 1 + np.sign(channels[a, None, k] - channels[b, k]).astype(int)
            table = np.bincount((3*prior_order + model_order).ravel(), minlength=9).reshape(3, 3)
            totals[k] += table
            if table[1].sum():
                diseases_with_ties[k].add(int(disease))
            equal_fraction = cross == 0
            equal_counts = equal_fraction & (denominators[a, None] == denominators[b])
            clean = ~exposed[a, None] & ~exposed[b]
            scale = denominators[a, None] * denominators[b]
            masks = (equal_fraction, equal_counts, equal_fraction & clean,
                     100*np.abs(cross) <= scale, 20*np.abs(cross) <= scale)
            for j, mask in enumerate(masks):
                matched[k, j] += np.bincount((3*prior_order + model_order)[mask], minlength=9).reshape(3, 3)
    np.testing.assert_array_equal(matched[:, 0, 1], totals[:, 1])
    return totals, matched, diseases_with_ties


def run():
    names = list(prep.RELEASE_TYPES)
    seen, records = [], []
    by_disease = {name: {} for name in names}
    frequency_ties = {name: set() for name in names}
    cohorts = np.zeros((len(names), len(MATCHES), 3, 3), dtype=int)
    for f in range(5):
        args, labels, fold, _, scalar, _, pairs, lookup, contract = inputs(f, 42)
        archive, _ = paths(f)
        meta = read_json(archive.with_suffix(".json"))
        assert digest(archive) == meta["scores_sha256"] and contract["split_sha256"] == meta["split_sha256"]
        with np.load(archive) as saved:
            np.testing.assert_array_equal(saved["pairs"], pairs)
            heads = saved["selected"]
        target = scalar.numpy().astype(int)
        neg = sample_pairs({"train": fold["train"]}, target.shape, args, fit_only=True)[1]
        assert array_hash(neg) == meta["fit_negative_ids"]
        exposed = np.zeros(target.shape, dtype=bool)
        exposed[tuple(neg.T)] = True
        m, d, t = fold["test"].T
        single = labels[m, d].sum(axis=1) == 1
        m, d, t = m[single], d[single], t[single]
        assert (target[m,d] == 0).all()
        pair_ids = np.ravel_multi_index((m,d), target.shape)
        assert not np.isin(pair_ids, np.ravel_multi_index(fold["val"][:, :2].T, target.shape)).any()
        seen.extend(pair_ids)
        actual = np.array([names.index(prep.SOURCE_TYPES[k]) for k in t])
        channels = heads[lookup[m,d], 1:]
        np.testing.assert_allclose(channels.sum(1), 1, rtol=0, atol=2e-6)
        winner = channels.argmax(1)
        is_exposed = exposed[m,d]
        train_types = target[:, :, None] == np.arange(1, len(names)+1)
        def frequencies(axis):
            counts = train_types.sum(axis=axis)
            return (counts + 1) / (counts.sum(1, keepdims=True) + len(names))
        by_m, by_d = frequencies(1)[m], frequencies(0)[d]
        all_pairs = np.ones(len(m), dtype=bool)
        settings = {
            "within_disease": (all_pairs, d, by_m),
            "within_mirna": (all_pairs, m, by_d),
            "within_disease_winner_fit_status": (all_pairs, (d*len(names)+winner)*2+is_exposed, by_m),
            "within_disease_excluding_fit_negatives": (~is_exposed, d, by_m),
        }
        results = {}
        for group, (mask, ids, prior) in settings.items():
            results[group] = []
            for k, name in enumerate(names):
                strata = compare(actual[mask] == k, channels[mask, k], prior[mask, k], ids[mask])
                results[group].append(sum(strata.values(), np.zeros(5, dtype=int)).tolist())
                if group == "within_disease":
                    for disease, counts in strata.items():
                        by_disease[name][disease] = by_disease[name].get(disease, 0) + counts
        ordering, matched, tie_diseases = matched_frequencies(actual, channels, d, train_types.sum(axis=1)[m],
                                                             is_exposed, names)
        cohorts += matched
        for k, name in enumerate(names):
            frequency_ties[name].update(tie_diseases[k])
            twice_channel, twice_prior, number = results["within_disease"][k][:3]
            table = ordering[k]
            assert table.sum() == number and table[:, 1].sum() + 2*table[:, 2].sum() == twice_channel
            assert table[1].sum() + 2*table[2].sum() == twice_prior
        records.append(dict(fold=f, sha256=meta["scores_sha256"], fit_negative=int(is_exposed.sum()),
                            ordering=ordering.tolist(),
                            support=np.bincount(actual, minlength=len(names)).tolist(),
                            winners=np.bincount(winner,minlength=len(names)).tolist(), counts=results))
    expected = np.flatnonzero(labels.sum(axis=2).ravel() == 1)
    np.testing.assert_array_equal(np.sort(seen), expected)
    summary = {}
    for group in records[0]["counts"]:
        by_fold = np.array([r["counts"][group] for r in records])
        summary[group] = {}
        for k, name in enumerate(names):
            w, b, n, p, s = by_fold[:, k].sum(axis=0).tolist()
            assert n
            summary[group][name] = dict(channel_auc=w/(2*n), frequency_auc=b/(2*n), comparisons=n,
                                        supported_positives=p, contributing_strata=s,
                                        folds_above_half=int((by_fold[:,k,0] > by_fold[:,k,2]).sum()),
                                        folds_with_comparisons=int((by_fold[:,k,2] > 0).sum()))
    for name, disease_counts in by_disease.items():
        counts = np.array(list(disease_counts.values()))
        total = counts.sum(axis=0)
        row = summary["within_disease"][name]
        assert total[2] == row["comparisons"] and len(counts) >= 2
        deleted = total - counts
        auc = deleted[:, 0] / (2 * deleted[:, 2])
        delta = (deleted[:, 0] - deleted[:, 1]) / (2 * deleted[:, 2])
        row["disease_sensitivity"] = dict(
            contributing_diseases=len(counts), largest_comparison_share=float(counts[:, 2].max()/total[2]),
            equal_disease_channel_auc=float(np.mean(counts[:, 0]/(2*counts[:, 2]))),
            equal_disease_frequency_auc=float(np.mean(counts[:, 1]/(2*counts[:, 2]))),
            leave_one_disease_out_auc_range=[float(auc.min()), float(auc.max())],
            leave_one_disease_out_paired_difference_range=[float(delta.min()), float(delta.max())])
    tables = np.sum([r["ordering"] for r in records], axis=0)
    for k, name in enumerate(names):
        entry = {"diseases_with_ties": len(frequency_ties[name]), "ordering": tables[k].tolist()}
        for label, table in zip(MATCHES, cohorts[k], strict=True):
            lost, tied, won = table.sum(axis=0)
            n = int(lost + tied + won)
            entry[label] = dict(comparisons=n, wins=int(won), ties=int(tied),
                                frequency_auc=float((table[2].sum()+table[1].sum()/2)/n) if n else None,
                                auc=float((won+tied/2)/n) if n else None)
        summary["within_disease"][name]["matched_frequency"] = entry
    return dict(names=names, singleton_pairs=len(seen),
                ordering_axes="frequency then channel, each loss/tie/win for the positive",
                count_columns=["twice_channel_wins", "twice_frequency_wins",
                "comparisons", "supported_positives", "contributing_strata"], folds=records, summary=summary)


if __name__ == "__main__":
    write_json(HERE / "evidence/table4-v32/singleton-channel-ranks.json", run())
