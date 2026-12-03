"""Rescore immutable C1 predictions without importing the trainer or its evaluator."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def harmonic(p, r):
    return 2*p*r/(p+r) if p+r else 0.


def audit(root):
    base = root / "paper_repro"
    evidence = base / "evidence/table3-v20-coverage"
    manifest = json.loads((base / "release_manifest.json").read_text())
    raw = base / "release/v2.0_495m383D/multi_all_mirna_disease_pairs_without_negative.csv"
    for item in manifest["files"]:
        assert hashlib.sha256((base / "release" / item["path"]).read_bytes()).hexdigest() == item["sha256"]
    labels, multi = {}, {}
    for i, j, k in np.loadtxt(raw, dtype=int, delimiter=","):
        key = (i-1, j-1)
        labels[key] = k
        multi.setdefault(key, set()).add(k)
    target = np.array([.5842, .6341, .5970])
    seen = set()
    rows = []
    shared = added = 0
    with np.load(evidence / "split.npz") as locked:
        for f in range(1, 6):
            with np.load(evidence / f"fold{f}.npz") as new, np.load(base / f"evidence/cpu-plan/c1-cpu/fold_{f}.npz") as old:
                ids = list(map(tuple, new["ids"]))
                np.testing.assert_array_equal(new["ids"][:268], old["test_pos"])
                np.testing.assert_array_equal(new["ids"], locked[f"test{f}"])
                assert len(set(ids)) == len(ids) and seen.isdisjoint(ids)
                seen.update(ids)
                train = locked[f"train{f}"]
                assert len(train) == len(labels)-len(ids) and set(map(tuple, train)) == labels.keys()-set(ids)
                y = np.array([labels[key] for key in ids])
                np.testing.assert_array_equal(new["truth"], y)
                s = new["scores"][:, 1:]
                assert s.shape == (len(ids), 4) and np.isfinite(s).all() and int(new["steps"]) == 650
                c = s.argmax(1)+1
                # Confirm the recovered SPLD argsort uses the same call on these data.
                np.testing.assert_array_equal(c, s.argsort(axis=1)[:, -1]+1)
            cm = np.zeros((4, 4), dtype=int)
            np.add.at(cm, (y-1, c-1), 1)
            saved = json.loads((evidence/f"fold{f}.json").read_text())
            np.testing.assert_array_equal(cm, saved["all"]["confusion"])
            hits = c == y
            shared += int(hits[:268].sum())
            added += int(hits[268:].sum())
            t, n, predicted = cm.diagonal(), cm.sum(1), cm.sum(0)
            assert n.min() > 0
            p, mp, r = hits.mean(), (t/np.maximum(predicted, 1)).mean(), (t/n).mean()
            # Each entry supplies the denominator for SPLD's pair-level recall.
            by_size = []
            for size in range(1, 5):
                group = [k for k, key in enumerate(ids) if len(multi[key]) == size]
                by_size.append([len(group), sum(int(c[k] in multi[ids[k]]) for k in group)])
            tot = sum(h for _, h in by_size)
            positive = sum(size*num for size, (num, _) in enumerate(by_size, 1))
            sp, sr = tot/len(ids), tot/positive
            pair_r = sum(h/size for size, (_, h) in enumerate(by_size, 1))/len(ids)
            rows.append(dict(fold=f, confusion=cm.tolist(), pairs_hits_by_label_count=by_size,
                             metrics=dict(release=[p,r,harmonic(p,r)], macro_harmonic=[mp,r,harmonic(mp,r)],
                                          macro_class_f1=[mp,r,(2*t/(n+predicted)).mean()],
                                          spld_harmonic=[sp,sr,harmonic(sp,sr)], spld_native=[sp,sr,pair_r])))
    assert seen == labels.keys() and len(seen) == 1498 and (shared, added) == (685, 85)
    summary = {}
    for name in rows[0]["metrics"]:
        avg = np.mean([row["metrics"][name] for row in rows], axis=0)
        summary[name] = dict(mean=avg.tolist())
        if name != "spld_native":
            summary[name].update(within_01=(abs(avg-target)<=.1).tolist(),
                                 printed_match=(np.round(avg, 4)==target).tolist())
    np.testing.assert_allclose(summary["release"]["mean"], [.51404459,.59609435,.55179148], rtol=0, atol=1e-8)
    # Retain counts behind the historical five-channel comparisons, using identical IDs.
    files = json.loads((base/"evidence/post-review/manifest.json").read_text())["files"]
    def archived(path):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == files[path.relative_to(root).as_posix()]
        return np.load(path, allow_pickle=False)

    with archived(base/"evidence/post-review/v32-labels.npz") as z:
        assert z["channels"].tolist() == ["circulation", "epigenetics", "target", "genetics", "tissue"]
        truth5 = z["labels"].astype(bool)
    counts5, reference_ids = {}, []
    for name in ("K_star", "T_star"):
        counts5[name] = []
        tested = set()
        for f in range(1, 6):
            with archived(base/f"evidence/cpu-plan/v32-{name}-1234-cpu/fold_{f}.npz") as z:
                ids = z["test_pos"]
                if name == "K_star":
                    reference_ids.append(ids)
                else:
                    np.testing.assert_array_equal(ids, reference_ids[f-1])
                tested.update(map(tuple, ids))
                truth = truth5[tuple(ids.T)]
                y = (truth*np.arange(1, 6)).max(1)
                np.testing.assert_array_equal(y, z["truth_pos"])
                s = z["score_pos"][:, 1:]
                assert s.shape == (1571, 5) and np.isfinite(s).all()
                call = s.argmax(1)
                np.testing.assert_array_equal(call, s.argsort(axis=1)[:, -1])
                cm = np.bincount((y-1)*5+call, minlength=25).reshape(5, 5)
                hit = truth[np.arange(len(ids)), call]
                size = truth.sum(1)
                by_size = [[int((size == k).sum()), int(hit[size == k].sum())] for k in range(1, 6)]
                counts5[name].append(dict(fold=f, confusion=cm.tolist(), pairs_hits_by_label_count=by_size))
        assert len(tested) == 7855
    return dict(shared_hits=shared, added_hits=added, pairs=len(seen), folds=rows, summary=summary,
                archived_v32_counts=counts5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.checkout), indent=2, allow_nan=False))
