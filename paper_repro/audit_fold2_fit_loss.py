"""Replay the first fold-2 forward pass and compare type losses on fit IDs."""
import sys
import tempfile
from unittest.mock import patch

from run_loss_cv import OUT, digest_tensors, np, read_json, restore, runner, torch, write_json


def audit(args, dataset):
    batch = runner.author.Dataset(args, dataset)[1]
    ids = batch[2][0]
    first = read_json(OUT / "logits/fold2.json")["first"]
    assert digest_tensors([*batch[2], batch[4]]) == first["fit_inputs"]
    with np.load(OUT / "logits/fold2.npz") as archive:
        np.testing.assert_array_equal(batch[3][0].numpy(), archive["ids"])
        assert len(np.unique(np.vstack([ids.numpy(), archive["ids"]]), axis=0)) == 5705
    source = runner.HERE.parent / "v3.2_spld_paper/Y_multilabel.npy"
    assert runner.sha(source) == read_json(runner.DATA / "manifest.json")["data"]["source_sha256"][source.name]
    i, j = ids.T
    multi = torch.tensor(np.load(source)[i.numpy(), j.numpy()][:, [2, 1, 3, 0]], dtype=torch.float64)
    labels = batch[4][i, j].long() - 1
    scalar = torch.nn.functional.one_hot(labels, 4).double()
    assert len(ids) == 4564 and torch.all((multi == 0) | (multi == 1))
    assert torch.equal((multi * torch.arange(1, 5)).max(1).values, labels + 1)
    checkpoint = OUT / "logits/rng1.npz"
    assert runner.sha(checkpoint) == read_json(OUT / "logits/fold1.json")["rng_sha256"]
    restore(checkpoint)
    model = runner.author.HeterogenousGraphCLAMIR(args.mi_num, args.dis_num, [256, 256], 64, args).float()
    assert digest_tensors(model.parameters()) == first["initial_parameters"]
    assert digest_tensors([torch.get_rng_state()]) == first["initial_torch_rng"]
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0001, weight_decay=1e-5)
    torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min", factor=.8, patience=50)
    original = torch.nn.functional.softmax
    fit_logits = []

    class Captured(Exception):
        pass

    def intercept(value, *args, **kwargs):
        if value.shape == (*batch[4].shape, 4) and kwargs.get("dim") == 2:
            assert digest_tensors([value]) == first["first_logits"]
            fit_logits.append(value[i, j].detach().double())
        return original(value, *args, **kwargs)

    def stop_at_loss(criterion, actual_ids, pred, target):
        torch.testing.assert_close(actual_ids, ids)
        torch.testing.assert_close(target[i, j].long(), labels + 1)
        assert len(fit_logits) == 1
        torch.testing.assert_close(pred[i, j], fit_logits[0].float().softmax(1))
        raise Captured

    with patch.object(torch.nn.functional, "softmax", intercept), patch.object(
        runner.author.SimplifiedMultiTypeAssociationLoss, "_compute_type_loss", stop_at_loss
    ), patch.object(
        optimizer, "step", side_effect=AssertionError("Missed pre-update fit probe")
    ):
        try:
            runner.author.train_epoch_optimized(model, batch, optimizer, args)
        except Captured:
            logits = fit_logits[0].requires_grad_()
        else:
            raise RuntimeError("Missing fold-2 decoder logits")

    criterion = runner.author.SimplifiedMultiTypeAssociationLoss(args)
    weights = criterion.class_weights.double()
    reference = torch.nn.functional.cross_entropy(
        logits, labels, weight=weights, label_smoothing=criterion.label_smoothing
    )
    reference_grad, = torch.autograd.grad(reference, logits)
    rows = []
    beta = .99999
    for name, truth in (("scalar", scalar), ("multilabel", multi)):
        counts = truth.sum(0)
        fit_weights = (1 - beta) / -torch.expm1(counts * np.log(beta))
        for weight_source, w in (("release", weights), ("fit_raw_eq34", fit_weights)):
            for smoothing in (0., criterion.label_smoothing):
                mass = w * ((1 - smoothing) * truth + smoothing * truth.sum(1, keepdim=True) / 4)
                loss = -(mass * logits.log_softmax(1)).sum()
                gradient, = torch.autograd.grad(loss, logits)
                torch.testing.assert_close(gradient, mass.sum(1, keepdim=True) * logits.detach().softmax(1) - mass)
                if name == "scalar" and weight_source == "release" and smoothing == criterion.label_smoothing:
                    denom = weights[labels].sum()
                    torch.testing.assert_close(reference, loss / denom)
                    torch.testing.assert_close(reference_grad, gradient / denom)
                cosine = torch.nn.functional.cosine_similarity(reference_grad.flatten(), gradient.flatten(), dim=0)
                rows.append(dict(labels=name, weights=weight_source, smoothing=smoothing,
                                 counts=counts.int().tolist(), class_weights=w.tolist(), loss_sum=loss.item(),
                                 gradient_norm_sum=gradient.norm().item(), cosine_to_logits_control=cosine.item()))
    return dict(fold=2, optimizer_steps=0, fit_pairs=len(ids), fit_ids_hash=digest_tensors([ids]),
                first_logits_hash=first["first_logits"], beta=beta, control_type_loss=reference.item(),
                rows=rows)


if __name__ == "__main__":
    dest = OUT / "fit-equations.json"
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        sys.argv = [sys.argv[0], "--out", tmp]
        runner.main(dataset_action=lambda args, data: results.append(audit(args, data)))
    if dest.exists():
        assert read_json(dest) == results[0]
    else:
        write_json(dest, results[0])
