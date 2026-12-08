"""Can one shared averaging rule recover all five F1 contrasts in Figure 4a?"""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from check_v20_ablations import LABELS, MODES, PANEL, ROOT, read_run


def minimax(matrix, offset, groups=1):
    """Minimize the largest row residual using a common probability vector over columns."""
    m, n = matrix.shape
    block_sums = np.kron(np.eye(groups),np.ones((1,n//groups)))
    mass = np.full(groups,1/groups)
    result = linprog(np.r_[np.zeros(n), 1], A_ub=np.c_[matrix,-np.ones(m)], b_ub=offset,
                     A_eq=np.c_[block_sums,np.zeros(groups)], b_eq=mass, bounds=[(0,None)]*n+[(None,None)])
    assert result.success
    weights = result.x[:-1]
    certificate = -result.ineqlin.marginals
    # Any probability vector on rows yields a lower bound, and any feasible set of
    # column weights yields an upper bound. Compare both independently of solver status.
    np.testing.assert_allclose([weights.sum(),certificate.sum()],1,rtol=0,atol=1e-11)
    assert min(weights.min(),certificate.min())>=-1e-12
    np.testing.assert_allclose(block_sums@weights,mass,rtol=0,atol=1e-11)
    lower = (certificate@matrix).reshape(groups,-1).min(1).mean() - certificate@offset
    upper = np.max(matrix@weights-offset)
    np.testing.assert_allclose([lower,upper],result.fun,rtol=0,atol=1e-11)
    return {"value":float(upper),"weights":weights.tolist(),"row_certificate":certificate.tolist()}


def evaluate(scores, paper_delta, groups=1):
    delta = scores[1:]-scores[0]
    uniform = delta.mean(1)
    sign = minimax(delta,np.zeros(len(delta)),groups)
    error = minimax(np.vstack([delta,-delta]),np.r_[paper_delta,-paper_delta],groups)
    return {"uniform_delta":uniform.tolist(),"n_negative":int((uniform<0).sum()),
            "uniform_max_gap":float(np.max(np.abs(uniform-paper_delta))),
            "minimum_largest_delta":sign, "minimum_max_gap":error,
            "deltas_at_sign_optimum":(delta@sign["weights"]).tolist()}


def main():
    here = Path(__file__).resolve().parent
    counts = json.loads((here/"v20-rescore-counts.json").read_bytes())
    paper = np.array(PANEL["v2.0"])[:,2]/10000
    paper_delta = paper[1:]-paper[0]
    rules = {}
    for method in ("r4","macro","micro","weighted"):
        f1 = np.array([[f["scores"][method][2] for f in counts[k]["folds"]] for k in LABELS])
        rules["folds_"+method] = evaluate(f1,paper_delta)
    fork = []
    for mode in MODES:
        stem = "k_sweep_K7_seed1" if mode=="baseline" else "fig4_verify_"+mode
        _,folds = read_run(ROOT/"logs"/(stem+".log"),1,mode,.3)
        fork.append(folds)
    rules["fork_logged_folds"] = evaluate(np.array(fork),paper_delta)
    per_class = np.array([[2*np.asarray(f["tp"])/(np.asarray(f["pred"])+f["support"])
                           for f in counts[k]["folds"]] for k in LABELS])
    rules["classes_after_equal_fold_mean"] = evaluate(per_class.mean(1),paper_delta)
    rules["class_weights_specific_to_each_equal_fold"] = evaluate(per_class.reshape(6,20),paper_delta,groups=5)
    rules["free_weights_fold_and_class"] = evaluate(per_class.reshape(6,20),paper_delta)
    full = counts[LABELS[0]]["sample_bounds"]["fold_mean"]["f1"]
    sample_intervals = {}
    for k in LABELS[1:]:
        lo,hi = counts[k]["sample_bounds"]["fold_mean"]["f1"]
        sample_intervals[k] = [lo-full[1],hi-full[0]]
    report = {"ablation_order":LABELS[1:],"paper_delta":paper_delta.tolist(),"rules":rules,
              "fold_mean_pair_f1_delta_bounds":sample_intervals,
              "drop_avf_per_class_equal_folds":(per_class[3]-per_class[0]).mean(0).tolist()}
    (here/"v20-ablation-order.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
