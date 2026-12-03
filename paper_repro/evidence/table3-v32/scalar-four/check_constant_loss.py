"""Check the constant-distribution optimum of the unchanged release type loss."""
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

import numpy as np
import torch
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax

OUT = Path(__file__).resolve().parent
HERE = OUT.parents[2]
sys.path.insert(0, str(HERE))
from run_scalar_four import ASSOCIATIONS, RELEASE, author, prepareData
from prepare_v32 import sha
from research_score import BUNDLE, HISTORY, read_json, write_json


def audit_fold(matrix, split, ids, truth, scores, loss):
    np.testing.assert_array_equal(ids, split["test"][0].numpy())
    np.testing.assert_array_equal(truth, matrix[tuple(ids.T)])
    np.testing.assert_allclose(scores.sum(1), 1, atol=2e-7, rtol=0)
    assert scores.shape == (len(ids),4) and np.isfinite(scores).all() and np.all(scores>=0)
    fit = split["train"][0].numpy()
    y = matrix[tuple(fit.T)].astype(int)-1
    counts = np.bincount(y, minlength=4)
    w = loss.class_weights.detach().cpu().numpy().astype(float)
    smooth = loss.label_smoothing
    smoothed = (1-smooth)*counts + smooth*len(y)/4
    mass = w*smoothed
    effective = mass/mass.sum()
    scale = mass.sum()/(counts@w)
    eye = np.eye(4)
    target = 2
    # Any feasible direction from the target vertex combines e_j - e_target.
    def slopes(a):
        grad = softmax(eye[target])-a
        return np.delete(grad-grad[target],target)

    def objective(p):
        return scale*(logsumexp(p)-effective@p)

    fit_constant = minimize(objective, np.full(4,.25),
        jac=lambda p: scale*(softmax(p)-effective), bounds=[(0.,1.)]*4,
        constraints=[dict(type="eq",fun=lambda p:p.sum()-1, jac=lambda p:np.ones(4))],
        method="SLSQP", options=dict(ftol=1e-13,maxiter=200))
    assert fit_constant.success
    p = fit_constant.x
    # For a linearized objective on the simplex, min_i grad_i is the
    # best directional endpoint. This gap bounds numerical suboptimality.
    grad = scale*(softmax(p)-effective)
    assert grad@p - grad.min() < 1e-6

    def release_loss(probabilities, labels):
        values = torch.tensor(np.array(probabilities),dtype=torch.float32)[:,None,:]
        index = torch.stack([torch.arange(len(labels)),torch.zeros(len(labels),dtype=torch.long)],dim=1)
        labels_t = torch.tensor(labels+1,dtype=torch.float32)[:,None]
        return loss._compute_type_loss(index,values,labels_t).item()

    for prob in [np.full(4,.25),eye[target],p]:
        np.testing.assert_allclose(release_loss(np.broadcast_to(prob,(len(y),4)),y),
                                   objective(prob),atol=2e-6,rtol=0)
    # Test the actual release gradient at the vertex on every fit pair.
    vertex = torch.tensor(eye[target],dtype=torch.float32,requires_grad=True)
    idx = torch.stack([torch.arange(len(y)),torch.zeros(len(y),dtype=torch.long)],dim=1)
    value = loss._compute_type_loss(idx,vertex.expand(len(y),1,4),torch.tensor(y+1)[:,None])
    dv, = torch.autograd.grad(value,vertex)
    np.testing.assert_allclose(np.delete((dv-dv[target]).numpy(),target),
                               scale*slopes(effective),rtol=0,atol=2e-6)
    # Eq. 33 read directly on the same one-hot labels, with sum(p)=1.
    # Eq. 34 leaves the split on which counts were measured unspecified.
    direct_fixed = w*counts
    fit_weights = (1-.99999)/(-np.expm1(counts*np.log(.99999)))
    direct_fit = fit_weights*counts
    test_y = truth.astype(int)-1
    calls = scores.argmax(1)
    conditional = release_loss(eye[y], y)
    assert conditional < fit_constant.fun
    result = dict(fit_counts=counts.tolist(), effective_distribution=effective.tolist(),
                  slopes_from_target=slopes(effective).tolist(),
                  uniform_weight_slopes=slopes(smoothed/smoothed.sum()).tolist(),
                  eq33_constant_fixed_weights=(direct_fixed/direct_fixed.sum()).tolist(),
                  eq33_constant_fit_weights=(direct_fit/direct_fit.sum()).tolist(),
                  best_constant=p.tolist(), best_constant_fit_loss=fit_constant.fun,
                  label_oracle_fit_loss=conditional,
                  test_constant_loss=release_loss(np.broadcast_to(p,(len(ids),4)),test_y),
                  test_model_loss=release_loss(scores,test_y),predicted_counts=np.bincount(calls,minlength=4).tolist(),
                  test_mean_target=float(scores[:,target].mean()),
                  test_median_target=float(np.median(scores[:,target])))
    return result


def main():
    manifest = read_json(HERE/"release_manifest.json")
    for entry in manifest["files"]:
        assert sha(RELEASE/entry["path"]) == entry["sha256"]
    loss = author.SimplifiedMultiTypeAssociationLoss(SimpleNamespace(alpha=.5))
    assert author.device.type == "cpu"
    torch.set_num_threads(1)
    label_path = HERE.parent/"v3.2_spld_paper/Y_multilabel.npy"
    assert sha(label_path) == read_json(HERE/"data/manifest.json")["data"]["source_sha256"][label_path.name]
    four = np.load(label_path).astype(bool)[..., [2,1,3,0]]
    v32 = np.where(four,np.arange(1,5),0).max(2)
    v20 = prepareData.read_association_csv(RELEASE/"v2.0_495m383D"/ASSOCIATIONS).numpy()
    archive = read_json(BUNDLE/"manifest.json")["files"]
    scalar_report = read_json(OUT/"results.json")
    result = dict(revision=manifest["commit"], channels=["circulation","epigenetics","target","genetics"],
                  weights=loss.class_weights.tolist(), label_smoothing=loss.label_smoothing, folds={})
    for name, matrix in [("v32",v32),("v20",v20)]:
        with tempfile.TemporaryDirectory() as cache:
            splits = prepareData.OptimizedDataPreprocessor(cache).preprocess_indices(matrix.astype("float32"),5)
        records = []
        for i, split in enumerate(splits["cv_data"]):
            if name == "v32":
                if i >= len(scalar_report["folds"]):
                    break
                path = OUT/f"fold{i+1}.npz"
                expected = scalar_report["folds"][i]["sha256"]
                keys = ("ids","truth","scores")
            else:
                path = HISTORY/"c1-cpu"/f"fold_{i+1}.npz"
                expected = archive[path.relative_to(HERE.parent).as_posix()]
                keys = ("test_pos","truth_pos","score_pos")
            assert sha(path) == expected
            with np.load(path) as data:
                ids, truth, scores = (data[k] for k in keys)
                record = audit_fold(matrix,split,ids,truth,scores[:,1:],loss)
            records.append(dict(fold=i+1,score_sha256=expected,**record))
        result["folds"][name] = records
    write_json(OUT/"constant-loss.json",result)


if __name__ == "__main__":
    main()
