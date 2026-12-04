"""Bound the change in scalar K*/T* recall from correcting the unconfirmed MISIM pairs."""
import io
import json
from fractions import Fraction

import numpy as np

from check_v32_view_lineage import confirmed_misim_pairs, misim_source_pairs, snapshot, spld
from v32_runs import top1_five_types


def run():
    mirnas, diseases, tensor = spld()
    source, _, source_pairs = misim_source_pairs()
    _, confirmed = confirmed_misim_pairs(mirnas, diseases, tensor.any(axis=2), source, source_pairs)
    result = {}
    for profile in ("K_star", "T_star"):
        base = f"paper_repro/evidence/cpu-plan/v32-{profile}-1234-cpu/"
        rows = []
        seen = set()
        for fold in range(1, 6):
            with np.load(io.BytesIO(snapshot(base + f"fold_{fold}.npz"))) as ref:
                ids = list(map(tuple, ref["test_pos"]))
                assert seen.isdisjoint(ids) and len(ids) == len(set(ids)) == 1571
                seen.update(ids)
                known = np.array([pair in confirmed for pair in ids])
                y = ref["truth_pos"].astype(int).ravel()
                scores = ref["score_pos"]
                hit = (1 + scores[:,1:].argmax(axis=1)) == y
                def counts(mask):
                    return np.bincount(y[mask], minlength=6)[1:]
                support = counts(np.ones(len(y), dtype=bool))
                tp = counts(hit)
                repair = counts(~known & ~hit)
                def macro(hits):
                    return sum(Fraction(int(n), int(d)) for n,d in zip(hits, support))/len(support)
                archived = float(macro(tp))
                assert abs(archived - top1_five_types(y, scores)["top1_recall"]) < 1e-12
                ceiling = float(macro(tp + repair))
                oracle_scores = scores.copy()
                oracle_scores[~known,1:] = np.eye(5)[y[~known]-1]
                assert abs(ceiling - top1_five_types(y, oracle_scores)["top1_recall"]) < 1e-12
                rows.append(dict(fold=fold, confirmed=int(known.sum()), support=support.tolist(),
                    confirmed_support=counts(known).tolist(), confirmed_hits=counts(known & hit).tolist(),
                    total_hits=tp.tolist(), recoverable_errors=repair.tolist(), recall=archived,
                    recall_correcting_all_unconfirmed=ceiling))
        completion = json.loads(snapshot(base+"completion.json"))
        avg = sum(r["recall"] for r in rows)/len(rows)
        assert abs(avg - completion["top1_five_types"]["top1_recall"]) < 1e-12
        assert len(seen) == 7855 and len(seen & confirmed) == 7029
        result[profile] = dict(folds=rows, mean_recall=avg, mean_ceiling=sum(
            r["recall_correcting_all_unconfirmed"] for r in rows)/len(rows))
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
