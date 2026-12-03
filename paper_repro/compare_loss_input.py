"""Isolate the training type-loss input on the first SPLD four-type fold."""
import argparse
import hashlib
import inspect
import sys
import tempfile
import textwrap
from unittest.mock import patch

import run_scalar_four as runner
import hetero_model
import numpy as np
import torch
from research_score import read_json, write_json

OUT = runner.OUT.parent / "loss-input"
BASE = runner.OUT / "fold1.npz"
BASE_SHA = "6db3b7a808c1418c43da8e76c1799296a60109907f6e589ed33e6d9b9c2a91c7"


def digest_tensors(tensors):
    h = hashlib.sha256()
    for t in tensors:
        a = t.detach().contiguous().numpy()
        h.update(str((a.shape,a.dtype)).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def verify_scores():
    assert runner.sha(BASE) == BASE_SHA
    summary = read_json(OUT/"results.json")
    assert len(summary["folds"]) == summary["pilot_fold_limit"] == 1
    with np.load(BASE) as base, np.load(OUT/"fold1.npz") as trial:
        assert runner.sha(OUT/"fold1.npz") == summary["folds"][0]["sha256"]
        for key in ("ids","truth","optimizer_steps"):
            np.testing.assert_array_equal(base[key],trial[key])
        y = trial["truth"].astype(int)-1
        records = {}
        calls = []
        for arm,z in (("release",base),("logits",trial)):
            s = z["scores"][:,1:]
            np.testing.assert_allclose(s.sum(1),1,atol=2e-7,rtol=0)
            assert np.all(s>=0) and np.isfinite(s).all()
            pred = s.argmax(1)
            calls.append(pred)
            cm = np.bincount(4*y+pred,minlength=16).reshape(4,4)
            expected = read_json(runner.OUT/"results.json") if arm=="release" else summary
            assert cm.tolist() == expected["folds"][0]["confusion"]
            records[arm] = dict(confusion=cm.tolist(),predicted=cm.sum(0).tolist(),
                                recall_by_class=(cm.diagonal()/cm.sum(1)).tolist(),
                                metrics=expected["folds"][0]["metrics"],mean_target=float(s[:,2].mean()))
        old,new = calls
        return dict(fold=1,pairs=len(y),optimizer_steps=int(trial["optimizer_steps"]),
                    gained=int(((old!=y)&(new==y)).sum()),lost=int(((old==y)&(new!=y)).sum()),
                    changed=int((old!=new).sum()),arms=records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--probe-release",action="store_true")
    mode.add_argument("--probe-logits",action="store_true")
    mode.add_argument("--check-gradient",action="store_true")
    mode.add_argument("--verify",action="store_true")
    opt = parser.parse_args()
    sys.argv = [sys.argv[0],"--out",str(OUT)]
    if opt.verify:
        sys.argv.append("--verify")
        runner.main(fold_limit=1)
        assert verify_scores() == read_json(OUT/"paired.json")
        return
    assert runner.sha(BASE) == BASE_SHA
    first = {}
    z_first = None
    def output(model,z):
        nonlocal z_first
        if model.training and "gradient_norm" not in first:
            z_first = z
        if model.training and not opt.probe_release:
            return z
        return torch.softmax(z,dim=2)

    predictor = hetero_model.SimplifiedTypePredictor
    source = textwrap.dedent(inspect.getsource(predictor.forward))
    original = "F.softmax(type_logits / temperature, dim=2)"
    assert source.count(original) == 1
    scope = dict(vars(hetero_model), comparison_output=output)
    exec(compile(source.replace(original,"comparison_output(self, type_logits / temperature)"),
                 "<pinned decoder with training output probe>","exec"),scope)
    loss_cls = runner.author.SimplifiedMultiTypeAssociationLoss
    criterion = loss_cls._compute_type_loss
    train = runner.author.train_epoch_optimized

    class ProbeComplete(Exception):
        pass

    def traced_train(model,data,optimizer,args):
        first["initial_parameters"] = digest_tensors(model.parameters())
        first["initial_torch_rng"] = digest_tensors([torch.get_rng_state()])
        return train(model,data,optimizer,args)

    def traced_loss(loss,ids,pred,target):
        nonlocal z_first
        value = criterion(loss,ids,pred,target)
        if "gradient_norm" not in first:
            first["fit_inputs"] = digest_tensors([ids,target,loss.class_weights])
            first["first_logits"] = digest_tensors([z_first])
            first["type_loss"] = value.item()
            gradient, = torch.autograd.grad(value,z_first,retain_graph=True)
            first["gradient_norm"] = gradient.norm().item()
            first["gradient_hash"] = digest_tensors([gradient])
            if opt.check_gradient:
                # Compare both losses on precisely the same pre-update logits.
                # The weighted mean with smoothed labels divides by sum(w[y]).
                i,j = ids.T
                labels = target[i,j].long()-1
                onehot = torch.nn.functional.one_hot(labels,4)
                w = loss.class_weights
                mass = w*((1-loss.label_smoothing)*onehot + loss.label_smoothing/4)
                denom = w[labels].sum()
                with torch.no_grad():
                    p = z_first[i,j].softmax(1)
                    g_direct = (mass.sum(1,keepdim=True)*p-mass)/denom
                    g_out = (mass.sum(1,keepdim=True)*p.softmax(1)-mass)/denom
                    g_release = p*(g_out-(p*g_out).sum(1,keepdim=True))
                torch.testing.assert_close(gradient[i,j],g_direct,rtol=2e-5,atol=1e-9)
                loss_release = criterion(loss,ids,z_first.softmax(2),target)
                g_actual, = torch.autograd.grad(loss_release,z_first)
                torch.testing.assert_close(g_actual[i,j],g_release,rtol=2e-5,atol=1e-9)
                base_first = read_json(OUT/"first-release.json")
                assert digest_tensors([g_actual]) == base_first["gradient_hash"]
                assert first == read_json(OUT/"first-logits.json")
                flat_release, flat_direct = g_release.double().flatten(), g_direct.double().flatten()
                cos = torch.nn.functional.cosine_similarity(flat_release,flat_direct,dim=0).item()
                changes = torch.nn.functional.cosine_similarity(g_release.double(),g_direct.double(),dim=1)
                comparison = dict(n_fit=len(labels), global_cosine=cos,
                    norm_ratio=(flat_direct.norm()/flat_release.norm()).item(),
                    minimum_pair_cosine=changes.min().item(),median_pair_cosine=changes.median().item(),
                    class_fit_counts=torch.bincount(labels,minlength=4).tolist(),
                    norm_ratio_by_true_class=[
                        (g_direct[labels==k].double().norm()/g_release[labels==k].double().norm()).item()
                        for k in range(4)])
                write_json(OUT/"gradient-check.json",comparison)
                raise ProbeComplete
            z_first = None
            if not opt.probe_release:
                control = read_json(OUT/"first-release.json")
                for key in ("initial_parameters","initial_torch_rng","fit_inputs","first_logits"):
                    assert first[key] == control[key], key
            path = OUT/("first-release.json" if opt.probe_release else "first-logits.json")
            if path.exists():
                assert read_json(path) == first
            else:
                write_json(path,first)
            if opt.probe_release or opt.probe_logits:
                raise ProbeComplete
        return value

    with (patch.object(predictor,"forward",scope["forward"]),
          patch.object(loss_cls,"_compute_type_loss",traced_loss),
          patch.object(runner.author,"train_epoch_optimized",traced_train)):
        try:
            if opt.probe_release or opt.probe_logits or opt.check_gradient:
                with tempfile.TemporaryDirectory() as probe_dir:
                    sys.argv = [sys.argv[0],"--out",probe_dir]
                    runner.main(fold_limit=1)
                raise RuntimeError("First-step probe unexpectedly reached the fold endpoint")
            runner.main(fold_limit=1)
        except ProbeComplete:
            return
    write_json(OUT/"paired.json",verify_scores())


if __name__ == "__main__":
    main()
