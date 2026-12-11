"""Compare Table 4 triplet populations at fixed v2 R4 scores and shared test positives."""
from collections import defaultdict
from itertools import product
from types import SimpleNamespace
from zipfile import ZipFile

import numpy as np
from sklearn.metrics import roc_auc_score

from audit_release import REVISION
from check_historical_case_labels import disease_key
from check_r4_negative_population import auc_credit, check_scores
from check_release_anchors import names_by_id, triplets
from check_table4_test_draw_mask import sample_pairs
from figure4b_v20_population import DATA, HISTORY, OUT
from research_score import HERE, digest, read_json, write_json


def align(dictionary, names, key):
    by_name = defaultdict(list)
    for index, name in dictionary.items():
        by_name[key(name)].append(index - 1)
    normalized = [key(n) for n in names]
    assert len(normalized) == len(set(normalized))
    pairs, excluded = [], {}
    for j, name in enumerate(normalized):
        ids = by_name[name]
        if len(ids) == 1:
            pairs.append((ids[0], j))
        else:
            excluded[name] = ids
    return np.array(pairs).T, excluded


def load_tdrc_axes():
    archive = HERE.parent / "faithful_repro/lit/TDRC/datav2.zip"
    assert digest(archive) == read_json(OUT / "tdrc-datav2-zero.json")["archive_sha256"]
    with ZipFile(archive) as z:
        base = "datav2.0/datav2.0/"
        def names(axis):
            return z.read(base + axis + "_name_of_type_data.txt").decode().splitlines()
        (m, tm), unmapped_m = align(names_by_id("miRNA name.xls"), names("miRNA"), str.lower)
        (d, td), unmapped_d = align(names_by_id("disease name.xls"), names("disease"), disease_key)
        # Previously determined TDRC Type1..4 correspond to release codes 4,1,2,3.
        types = [4, 1, 2, 3]
        matrices = [np.loadtxt(z.open(base + f"Type{i}_matrix.csv"), delimiter=",") for i in range(1, 5)]
    return archive, (m, tm), (d, td), types, np.stack(matrices, axis=2), unmapped_m, unmapped_d


def populations(labels):
    archive, (m, tm), (d, td), types, native, unmapped_m, unmapped_d = load_tdrc_axes()
    ty = native[:, :, np.argsort(types)]
    assert np.isin(ty, [0, 1]).all() and ty.sum() == 1675
    mm, dd = np.isin(np.arange(labels.shape[0]), m), np.isin(np.arange(labels.shape[1]), d)
    common = mm[:, None, None] & dd[None, :, None]
    projected = np.zeros_like(labels)
    projected[np.ix_(m,d)] = ty[np.ix_(tm,td)]
    retained = labels & projected
    eligible = ~(labels | projected)
    # Each cell belongs to exactly one axis combination.
    groups = {(a,b): eligible & ((mm == a)[:, None, None] & (dd == b)[None, :, None])
              for a,b in product((False, True), repeat=2)}
    assert sum(int(g.sum()) for g in groups.values()) == int(eligible.sum())
    info = dict(tdrc_sha256=digest(archive), type_order_tdrc_to_release=types,
                common_mirnas=len(m), common_diseases=len(d), excluded_tdrc_names_zero_based_release_ids=
                dict(mirna=unmapped_m, disease=unmapped_d), release_positives=int(labels.sum()),
                tdrc_positives=int(ty.sum()), shared_positives=int(retained.sum()),
                release_only_on_common=int((labels & common & ~projected).sum()),
                tdrc_only_on_common=int((projected & ~labels).sum()),
                release_positive_outside=int((labels & ~common).sum()), tdrc_positive_outside=int(ty.sum()-projected.sum()))
    return retained, eligible, groups, info


def run():
    with np.load(DATA) as source:
        labels = source["Y"].astype(bool)
    assert set(map(tuple, np.argwhere(labels) + 1)) == triplets("")
    retained, eligible, groups, info = populations(labels)
    return dict(release=REVISION, **score_axes(labels, retained, eligible, groups, info, DATA, HISTORY, OUT))


def score_axes(labels, retained, eligible, groups, info, data_path, history, out):
    args = SimpleNamespace(**read_json(history)["args"])
    rows, all_tests = [], []
    for fold in range(5):
        tensor = out / f"r4-fold{fold}-population.npy"
        archive = out / f"r4-fold{fold}-seed1234.npz"
        meta = read_json(tensor.with_suffix(".json"))
        assert digest(tensor) == meta["tensor_sha256"] and digest(archive) == meta["archived_sha256"]
        assert digest(data_path) == meta["dataset_sha256"]
        scores = np.load(tensor)
        assert scores.shape == labels.shape and np.isfinite(scores).all()
        with np.load(archive) as z:
            check_scores(scores, z)
            test = z["test"]
            train = z["train"]
            _, fit_neg = sample_pairs(z, labels.shape[:2], args)
        ix = tuple(test.T)
        all_tests.extend(map(tuple, test))
        pos = scores[ix][retained[ix]]
        assert len(pos)
        credit = auc_credit(pos, scores)
        protected = np.ones(labels.shape[:2], dtype=bool)
        protected[tuple(fit_neg.T)] = False
        seen_m = np.isin(np.arange(labels.shape[0]), train[:, 0])
        seen_d = np.isin(np.arange(labels.shape[1]), train[:, 1])
        seen = seen_m[:, None, None] & seen_d[None, :, None]
        pools = {}
        for policy, mask in (("all", eligible), ("exclude_fit_neg_pairs", eligible & protected[:, :, None]),
                             ("both_axes_seen_in_fit", eligible & seen)):
            summary = {}
            for name, population in [("full",mask), *((f"mi{int(a)}_dis{int(b)}",mask & g)
                                                       for (a,b),g in groups.items())]:
                n = int(population.sum())
                if n:
                    value = float(credit[population].mean())
                    truth = np.repeat([1,0],[len(pos),n])
                    np.testing.assert_allclose(value, roc_auc_score(truth, np.r_[pos,scores[population]]),
                                               atol=1e-12, rtol=0)
                    summary[name] = dict(n=n, auc=value)
            ref = summary["full"]
            parts = [v for k,v in summary.items() if k != "full"]
            assert sum(p["n"] for p in parts) == ref["n"]
            np.testing.assert_allclose(sum(p["n"]*p["auc"] for p in parts)/ref["n"],ref["auc"],atol=1e-12,rtol=0)
            pools[policy] = dict(groups=summary, delta_common_minus_full=summary["mi1_dis1"]["auc"]-ref["auc"])
        rows.append(dict(fold=fold, positives_original=len(test), positives_shared=len(pos),
                         fit_seen_mirnas=int(seen_m.sum()), fit_seen_diseases=int(seen_d.sum()),
                         shared_test_pos_both_seen=int((retained[ix] & seen_m[test[:,0]] & seen_d[test[:,1]]).sum()),
                         tensor_sha256=meta["tensor_sha256"], archive_sha256=meta["archived_sha256"], pools=pools))
    assert len(all_tests) == len(set(all_tests)) == int(labels.sum()) and set(all_tests) == set(map(tuple,np.argwhere(labels)))
    assert sum(r["positives_shared"] for r in rows) == info["shared_positives"]
    means = {}
    for policy in rows[0]["pools"]:
        entries = [r["pools"][policy] for r in rows]
        common_groups = set.intersection(*(set(v["groups"]) for v in entries))
        means[policy] = {k: float(np.mean([v["groups"][k]["auc"] for v in entries])) for k in sorted(common_groups)}
        means[policy]["delta_common_minus_full"] = float(np.mean([v["delta_common_minus_full"] for v in entries]))
    return dict(dataset_sha256=digest(data_path), mapping=info,
                scoring="joint R4; validation-selected epochs; mean of five fold AUCs; half credit for ties",
                folds=rows, mean=means)


if __name__ == "__main__":
    write_json(OUT / "r4-tdrc-candidate-axes.json", run())
