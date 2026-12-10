"""Compare zeroed and bypassed CL at the first masked fork update."""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zipfile

from replay_v20_fork_anchor import OUT, ROOT, SOURCE, capture


class StepComplete(Exception):
    pass


def compare():
    sys.path.insert(0, str(Path.cwd()))
    import main_experiments_hetero1 as fork
    import numpy as np
    import torch

    native_train = fork.train_epoch_optimized
    reference = {}
    states = {}
    report = {}
    with np.load(OUT/"fork-fit-only-no-cl-seed1234-fold1.npz") as fold:
        expected_initial = fold["initial_parameters_sha256"].item()
        fit, test = fold["fit"], fold["test"]

    def run(model, data, optimizer, args):
        assert model.ablation_mode == "no_cl" and model.enable_inter_view_cl
        np.testing.assert_array_equal(data[2][0].numpy(), fit)
        np.testing.assert_array_equal(data[3][0].numpy(), test)
        assert (data[4] != 0).sum() == len(fit) == 1072 and len(test) == 268
        initial = hashlib.sha256()
        for parameter in model.parameters():
            initial.update(parameter.detach().numpy().tobytes())
        assert initial.hexdigest() == expected_initial
        differences = {}
        rng = {}
        counts = dict(projections=0, inter=0, type_logits=0)
        visited = set()

        def record(name, tensor):
            assert name not in visited
            visited.add(name)
            tensor = tensor.detach()
            assert torch.isfinite(tensor).all()
            if arm == "native":
                reference[name] = tensor.clone()
            else:
                delta = float((reference[name] - tensor).abs().max())
                differences[name] = delta

        def rng_at(name):
            current = torch.get_rng_state()
            if arm == "native":
                states[name] = current.clone()
            rng[name] = torch.equal(states[name], current)

        def bypass(encoder):
            def encode(x1, g1, x2, g2):
                return encoder.hgcn1(x1, g1), encoder.hgcn2(x2, g2), x1.new_zeros(())
            return encode

        def count_projection(module, inputs, output):
            counts["projections"] += 1

        for domain, encoder in (("mi", model.CL_HGCN_mi), ("dis", model.CL_HGCN_dis)):
            encoder.fc1.register_forward_hook(count_projection)
            for i, layer in enumerate((encoder.hgcn1, encoder.hgcn2), 1):
                layer.register_forward_hook(lambda m, x, y, name=f"{domain}_view{i}": record(name, y))
            if arm != "native":
                encoder.forward = bypass(encoder)
        for name, layer in (("mi_fused", model.AM_mi), ("dis_fused", model.AM_dis)):
            layer.register_forward_hook(lambda m, x, y, label=name: record(label, y))
        model.register_forward_pre_hook(lambda m, x: rng_at("forward_start"))
        model.AM_dis.register_forward_hook(lambda m, x, y: rng_at("after_fusion"))

        def inter_done(module, inputs, output):
            counts["inter"] += 1
        model.inter_view_cl.register_forward_hook(inter_done)
        if arm != "native":
            model.enable_inter_view_cl = False

        def decoder_start(module, inputs):
            rng_at("before_decoder")
            if arm == "synced":
                torch.set_rng_state(states["before_decoder"])
            rng_at("decoder_entry")
        model.miRNA_decoder.register_forward_pre_hook(decoder_start)
        for i, layer in enumerate(model.miRNA_decoder.projection):
            layer.register_forward_hook(lambda m, x, y, label=f"decoder_layer_{i}_{type(layer).__name__}": record(label, y))

        def forward_done(module, inputs, output):
            assert all(loss.is_leaf and loss.item() == 0 for loss in output[1:3])
            for label, tensor in zip(("scores", "mi_recon", "dis_recon"), (output[0], *output[3:]), strict=True):
                record(label, tensor)
            rng_at("forward_end")
        model.register_forward_hook(forward_done)

        native_softmax = fork.F.softmax
        def softmax(value, *args, **kwargs):
            if tuple(value.shape) == (495, 383, 4):
                record("type_logits_after_temperature", value)
                counts["type_logits"] += 1
            return native_softmax(value, *args, **kwargs)

        def gradients(module, epoch):
            assert epoch == 1
            for name, p in module.named_parameters():
                if p.grad is not None:
                    record("grad/" + name, p.grad)

        def finish(opt, args, kwargs):
            for name, p in model.named_parameters():
                record("param/" + name, p)
            assert counts == dict(projections=4 if arm == "native" else 0,
                                  inter=int(arm == "native"), type_logits=1)
            assert visited == set(reference)
            deltas = {k:v for k,v in differences.items() if "/" not in k}
            result = dict(calls=counts, rng_matches_native=rng, max_abs_tensor_delta=deltas)
            for prefix in ("grad", "param"):
                keys = [k for k in visited if k.startswith(prefix + "/")]
                changed = [differences.get(k, 0) for k in keys]
                result[prefix] = dict(tensors=len(keys), changed=sum(d > 0 for d in changed), max_abs=max(changed))
            report[arm] = result
            raise StepComplete
        optimizer.register_step_post_hook(finish)
        with patch.object(fork.F, "softmax", softmax), patch.object(fork, "check_gradients", gradients):
            native_train(model, data, optimizer, args)
        raise RuntimeError("No optimizer update observed")

    for arm in ("native", "natural", "synced"):
        with patch.object(fork, "train_epoch_optimized", run):
            try:
                capture(True, fold_index=1, train_seed=1234)
            except StepComplete:
                pass
            else:
                raise RuntimeError("Expected first-step stop")
    # The pinned inter-view forward draws one permutation over all unknown pairs.
    generator = torch.Generator().set_state(states["after_fusion"])
    torch.randperm(495*383-len(fit), generator=generator)
    assert torch.equal(generator.get_state(), states["before_decoder"])
    for arm in ("natural", "synced"):
        r = report[arm]
        assert r["rng_matches_native"]["forward_start"] and r["rng_matches_native"]["after_fusion"]
        assert not r["rng_matches_native"]["before_decoder"]
        assert r["rng_matches_native"]["decoder_entry"] == (arm == "synced")
    output = dict(fork=SOURCE, split_seed=1, training_seed=1234, fold=1, fit=len(fit), test=len(test),
                  initial_sha256=expected_initial, matched_inter_randperm_length=495*383-len(fit), arms=report)
    (OUT/"cl-first-step.json").write_text(json.dumps(output, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    if "--device" in sys.argv:
        compare()
    else:
        archive = subprocess.check_output(["git","archive","--format=zip",SOURCE,"*.py","v2.0_495m383D"], cwd=ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(io.BytesIO(archive)) as files:
                files.extractall(tmp)
            subprocess.run([sys.executable,"-B",__file__,"--device","cpu","--seed","1","--K_neigs","7",
                            "--ablation","no_cl"], cwd=tmp, check=True,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8", DHGCMDA_N_THREADS="14"))
