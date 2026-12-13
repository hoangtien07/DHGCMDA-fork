"""Pair the Table 4 calls before and after adding validation positives to fit."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import check_v32_native_triplet as port
from check_v32_outer_refit_matched_negatives import stem
from research_score import digest, read_json, write_json
from summarize_v32_native_triplet import POOLS


GROUPS = ("absent_from_added_pairs", "already_fit_pair", "new_fit_pair")


def verify_generated_code(counts, expected):
    prep = port.prep
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "release_manifest.json").write_bytes((prep.HERE / "release_manifest.json").read_bytes())
        with patch.multiple(prep, HERE=root, PORT=root / "port"):
            hashes = prep.materialize_port(counts)
        main = root / "port" / "main_experiments_hetero1.py"
        port.fixed_hgt_cadence(main)
        src = prep.replace_once(main.read_text(encoding="utf8"), "self.label_smoothing = 0.1",
                                "self.label_smoothing = 0.0")
        line = "                last_mi_sim_recon = mi_sim_recon.clone()"
        update = ("                G_mi_view1, G_mi_view2, G_dis_view1, G_dis_view2 = refresh_knn("
                  "epoch, association_matrix, mi_sim_recon, dis_sim_recon, hypergraph_construct_KNN)")
        main.write_text(prep.replace_once(port.direct_log_source(src), line, update + "\n" + line), encoding="utf8")
        hashes[main.name] = prep.sha(main)
        assert hashes == expected


def counts(old, new, groups):
    # Within each group: both below, only new passes, only old passes, both pass.
    table = np.bincount(4 * groups + 2 * old.astype(int) + new, minlength=12)
    return table.reshape(3, 4)


def metrics(pos, neg):
    p, n = pos.sum(0), neg.sum(0)
    assert p.sum() == n.sum()
    def f1(tp, fp):
        return 2 * tp / (p.sum() + tp + fp)
    return dict(inner=f1(p[2] + p[3], n[2] + n[3]), outer=f1(p[1] + p[3], n[1] + n[3]),
                best_per_id=f1(p.sum() - p[0], n[3]))


def evaluate():
    previous = read_json(port.OUT / "native-triplet-matched-negatives-cv.json")
    refit = read_json(port.OUT / "native-triplet-outer-refit-cv.json")
    channels = 1 + np.array([port.prep.RELEASE_TYPES.index(k) for k in port.prep.SOURCE_TYPES])
    folds, ids = [], []
    for i, ref in enumerate(refit["folds"]):
        _, labels, split, _, _, native, pairs, lookup, contract = port.inputs(i, 42)
        full = np.vstack((split["train"], split["val"]))
        test = split["test"]
        assert labels[tuple(test.T)].all()
        ids.extend(np.ravel_multi_index(test.T, labels.shape))
        assert not np.intersect1d(np.ravel_multi_index(full.T, labels.shape),
                                  np.ravel_multi_index(test.T, labels.shape)).size
        prior_pairs = np.zeros(labels.shape[:2], bool)
        prior_pairs[tuple(split["train"][:, :2].T)] = True
        group = np.zeros(prior_pairs.shape, int)
        val_ix = tuple(split["val"][:, :2].T)
        group[val_ix] = np.where(prior_pairs[val_ix], 1, 2)
        heads, metadata = [], []
        for arm in ("inner", "outer"):
            path = stem(i, arm).with_suffix(".npz")
            meta = read_json(path.with_suffix(".json"))
            assert meta["scores_sha256"] == digest(path)
            assert meta["split_sha256"] == contract["split_sha256"] and meta["epoch"] == ref["epoch"]
            with np.load(path) as arch:
                np.testing.assert_array_equal(arch["pairs"], pairs)
                heads.append(arch["heads"])
            metadata.append(meta)
        inner, outer = metadata
        for k in ("seed", "epoch", "fit_negative_ids", "fit_negatives", "split_sha256"):
            assert inner[k] == outer[k], k
        full_contract = port.inputs(i, 42, include_validation=True)[-1]
        verify_generated_code(contract["fit_counts"], inner["code_sha256"])
        verify_generated_code(full_contract["fit_counts"], outer["code_sha256"])
        assert inner["fit_triplets"] == len(split["train"]) and outer["fit_triplets"] == len(full)
        assert outer["fit_pairs"] - inner["fit_pairs"] == int((group == 2).sum())
        cut = ref["threshold"]

        def transitions(triples):
            m, d, k = triples.T
            ix = lookup[m, d]
            assert ix.min() >= 0
            old, new = [h[ix, 0] * h[ix, channels[k]] >= cut for h in heads]
            return counts(old, new, group[m, d])

        pos = transitions(test)
        pools = {}
        for pool, draws in zip(POOLS, (native, split["test_negs"]), strict=True):
            assert draws.shape == (10, len(test), 3)
            assert not labels[tuple(draws.transpose(2, 0, 1))].any()
            tables = np.stack([transitions(x) for x in draws])
            rows = [metrics(pos, t) for t in tables]
            means = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
            for arm in ("inner", "outer"):
                np.testing.assert_allclose(means[arm], previous["folds"][i][pool]["matched_" + arm]["f1_validation"],
                                           rtol=0, atol=1e-12)
            pools[pool] = dict(negative_counts_by_draw=tables.tolist(), mean_f1=means)
        folds.append(dict(fold=i, seed=inner["seed"], epoch=inner["epoch"], threshold=cut,
                          added_positive_triplets=len(split["val"]), fit_negative_ids=inner["fit_negative_ids"],
                          scores_sha256=[m["scores_sha256"] for m in metadata],
                          positive_counts=pos.tolist(), pools=pools))
    np.testing.assert_array_equal(np.sort(ids), np.flatnonzero(labels))
    summary = {}
    for pool in POOLS:
        rows = [f["pools"][pool] for f in folds]
        summary[pool] = dict(negative_counts=np.sum([r["negative_counts_by_draw"] for r in rows],
                                                    axis=(0, 1)).tolist(),
                             mean_f1={k: float(np.mean([r["mean_f1"][k] for r in rows]))
                                      for k in rows[0]["mean_f1"]})
    return dict(groups=GROUPS, columns=["both_below", "only_outer_passes", "only_inner_passes", "both_pass"],
                positive_counts=np.sum([f["positive_counts"] for f in folds], axis=0).tolist(),
                pools=summary, folds=folds)


if __name__ == "__main__":
    result = evaluate()
    write_json(port.OUT / "split42-refit-decision-transitions.json", result)
    print(result["positive_counts"], result["pools"])
