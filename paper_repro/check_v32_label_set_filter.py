"""Bound Top-1 recall under joint scalar label choice and multilabel pair exclusion."""
import hashlib
import json
from fractions import Fraction
from itertools import combinations

import numpy as np

from check_v32_recall_coverage import EVIDENCE, ROOT, crossing, deletion_curve


def pattern_ceiling(hits, size, blocks):
    # A block contributes iff its hit fraction exceeds the best attainable recall.
    h, n = hits, size
    assert n > 0
    for a, b in sorted(blocks, key=lambda block: Fraction(*block), reverse=True):
        if a*n <= h*b:
            break
        h, n = h+a, n+b
    # This surplus bound holds for every subset; the chosen subset attains equality.
    assert hits*n - size*h + sum(max(0, a*n-b*h) for a, b in blocks) == 0
    return Fraction(h, n)


def measure(folds, cols):
    fold_rows, pattern_rates = [], []
    for truth, scores in folds:
        call = scores[:, cols].argmax(axis=1)
        selected = truth[:, cols]
        hit = selected[np.arange(len(call)), call]
        single = truth.sum(axis=1) == 1
        tp = np.bincount(call[hit], minlength=len(cols))
        fn = selected[single & ~hit].sum(axis=0)
        # Construct the mask and scalar labels of an actual per-ID maximizer.
        mask = hit | (single & selected.any(axis=1))
        scalar = np.where(hit, call, selected.argmax(axis=1))
        assert selected[mask, scalar[mask]].all()
        np.testing.assert_array_equal(np.bincount(scalar[mask], minlength=len(cols)), tp+fn)
        np.testing.assert_array_equal(np.bincount(scalar[mask & (scalar==call)], minlength=len(cols)), tp)

        codes = truth @ (1 << np.arange(5))
        blocks = np.unique(codes[~single])
        rates = []
        for i, col in enumerate(cols):
            mandatory = codes == (1 << col)
            optional = [codes == b for b in blocks if int(b) & (1 << col)]
            rates.append(pattern_ceiling(int((mandatory & (call==i)).sum()), int(mandatory.sum()),
                                         [(int((m & (call==i)).sum()), int(m.sum())) for m in optional]))
        pattern_rates.extend(rates)
        fold_rows.append({"original_singletons_in_scope": int((single & selected.any(axis=1)).sum()),
                          "retained_at_per_id_max": int(mask.sum()), "tp": tp.tolist(),
                          "singleton_fn": fn.tolist(), "pattern_class_upper": [float(r) for r in rates]})
    h = np.array([f["tp"] for f in fold_rows])
    n = h + np.array([f["singleton_fn"] for f in fold_rows])
    missing = (5-len(folds))*len(cols)
    denominator = 5*len(cols)
    ceiling = (sum(Fraction(int(a),int(b)) for a,b in zip(h.flat,n.flat))+missing)/denominator
    grouped = (sum(pattern_rates)+missing)/denominator
    assert grouped <= ceiling
    result = {"folds": fold_rows, "per_id_recall_upper": float(ceiling),
              "label_set_recall_upper": float(grouped)}
    if len(cols) == 5:
        result["minimum_singleton_deletions_for_0.84205"] = crossing(
            h, n, missing, "0.84205", deletion_curve(h.ravel(), n.ravel()))
    return result


def main():
    known = json.loads((EVIDENCE/"scalar-joint.json").read_bytes())["sources"]
    bundle = EVIDENCE.parent/"post-review/v32-labels.npz"
    assert hashlib.sha256(bundle.read_bytes()).hexdigest() == known[bundle.relative_to(ROOT).as_posix()]
    with np.load(bundle) as z:
        labels, channels = z["labels"], z["channels"].tolist()
    assert channels == ["circulation", "epigenetics", "target", "genetics", "tissue"]
    runs = json.loads((EVIDENCE/"conditional-top1.json").read_bytes())["runs"]
    report = {"channels": channels, "label_tensor_sha256": known[bundle.relative_to(ROOT).as_posix()], "runs": {}}
    for name, run in runs.items():
        folds, ids = [], []
        for path, digest in run["sources"].items():
            archive = ROOT/path
            assert hashlib.sha256(archive.read_bytes()).hexdigest() == digest
            with np.load(archive) as z:
                pairs, scores = z["test_pos"], z["score_pos"][:,1:]
                y = labels[tuple(pairs.T)]
                assert scores.shape == y.shape == (1571,5) and np.isfinite(scores).all()
                assert y[np.arange(len(y)),z["truth_pos"].astype(int)-1].all()
                folds.append((y, scores))
                ids.extend(map(tuple, pairs.tolist()))
        assert len(set(ids)) == len(ids) and len(folds) in (2,5)
        all_cols = tuple(range(5))
        four = {channels[next(i for i in all_cols if i not in cols)]: measure(folds, cols)
                for cols in combinations(all_cols, 4)}
        report["runs"][name] = {"sources": run["sources"], "five": measure(folds, all_cols),
                                "omitted_channel": four}
    (EVIDENCE/"label-set-filter.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
