"""Apply the native TDRC draws and scorer to the fixed R4 and B7 test predictions."""
from types import SimpleNamespace

import numpy as np
from sklearn.metrics import roc_auc_score

from check_r4_tdrc_v32_axes import DATA, HISTORY, OUT
from check_table4_test_draw_mask import sample_pairs
from check_tdrc_table4_v20 import Experiments, KEYS
from research_score import digest, mean, read_json, write_json


def run():
    ref = read_json(OUT / "tdrc-triplet-v32.json")
    args = SimpleNamespace(**read_json(HISTORY)["args"])
    with np.load(DATA) as z:
        shape = z["Y"].shape
    assert digest(DATA) == ref["dataset_sha256"]
    saved = OUT / "tdrc-triplet-v32-scores.npz"
    assert digest(saved) == ref["scores_sha256"]
    evaluator = Experiments.__new__(Experiments)
    rows = []
    with np.load(saved) as baseline:
        for fold in range(5):
            stem = f"b7_{fold}"
            pos, draws = baseline[stem+"_pos"], baseline[stem+"_native_neg"]
            tdrc_pos, tdrc_neg = baseline[stem+"_pos_scores"], baseline[stem+"_native_scores"]
            path = OUT / f"r4-fold{fold}-population.npy"
            split = OUT / f"r4-fold{fold}-seed1234.npz"
            meta = read_json(path.with_suffix(".json"))
            assert digest(path) == meta["tensor_sha256"] and digest(split) == meta["archived_sha256"]
            r4 = np.load(path).ravel()
            with np.load(split) as z:
                np.testing.assert_array_equal(np.ravel_multi_index(z["test"].T,shape),pos)
                _, neg = sample_pairs(z,shape[:2],args)
            protected = np.ones(shape[:2],dtype=bool)
            protected[tuple(neg.T)] = False
            truth = np.repeat([0,1],len(pos))
            both, removed = [], []
            for ids, tdrc in zip(draws,tdrc_neg,strict=True):
                keep = protected.ravel()[ids // shape[2]]
                removed.append(int((~keep).sum()))
                vals = {}
                for model, p, n in (("r4",r4[pos],r4[ids]),("tdrc",tdrc_pos,tdrc)):
                    scores = np.r_[n,p]
                    metrics = evaluator.get_metrics(np.asmatrix(truth),np.asmatrix(scores))
                    vals.update({model+"_"+k:float(v) for k,v in zip(KEYS,metrics[:3],strict=True)})
                    vals[model+"_exact_auc"] = float(roc_auc_score(truth,scores))
                    y = np.r_[np.zeros(keep.sum()),np.ones(len(pos))]
                    vals[model+"_protected_exact_auc"] = float(roc_auc_score(y,np.r_[n[keep],p]))
                both.append(vals)
            metrics = mean(both)
            previous = ref["folds"][fold]
            assert previous["split"] == "b7" and previous["fold"] == fold
            np.testing.assert_allclose([metrics["tdrc_"+k] for k in KEYS],
                                       [previous["metrics"]["native"]["native"][k] for k in KEYS], atol=1e-12, rtol=0)
            rows.append(dict(fold=fold, positives=len(pos), removed_by_draw=removed, means=metrics))
    return dict(means=mean([r["means"] for r in rows]), folds=rows, scores_sha256=ref["scores_sha256"],
                protected="Drop from both models' negatives the miRNA-disease pairs used as R4 fit negatives; keep all positives.",
                training="R4 selects checkpoint with validation held out; B7 fits all non-test positives.")


if __name__ == "__main__":
    write_json(OUT / "matched-native-draws.json", run())
