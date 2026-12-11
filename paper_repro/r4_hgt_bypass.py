"""Run R4 without HGT and check the two proposed predictor inputs on real embeddings."""
from contextlib import contextmanager
from unittest.mock import patch

import torch


@contextmanager
def bypass(r4, route, audit):
    constructor = r4.DHGCMDA

    def build(*args):
        model = constructor(*args)
        assert model.a.ablation == "no_hgt"
        projections = dict(model.inp.items())
        first_layers = {}
        for node, head in (("miRNA", model.pred.pm), ("disease", model.pred.pd)):
            first = projections[node]
            second = head[0]
            first_layers[node] = (second.weight.detach().clone(), second.bias.detach().clone())
            if route == "direct":
                with torch.no_grad():
                    bias = second.weight @ first.bias + second.bias
                    weight = second.weight @ first.weight
                    second.weight.copy_(weight)
                    second.bias.copy_(bias)
                model.inp[node] = torch.nn.Identity()

        def unexpected_hgt(*_):
            raise AssertionError("HGT executed in bypass")

        for block in model.hgt:
            block.register_forward_pre_hook(unexpected_hgt)
        fused = {}
        handles = [model.avf_m.register_forward_hook(lambda m, x, z: fused.update(miRNA=z)),
                   model.avf_d.register_forward_hook(lambda m, x, z: fused.update(disease=z))]

        def verify(predictor, inputs):
            with torch.no_grad():
                for (node, head), received in zip((("miRNA", predictor.pm), ("disease", predictor.pd)), inputs, strict=True):
                    z = fused[node]
                    projected = projections[node](z)
                    if route == "direct":
                        assert received is z
                    else:
                        torch.testing.assert_close(received, projected, atol=0, rtol=0)
                    target = torch.nn.functional.linear(projected, *first_layers[node])
                    actual = head[0](received)
                    torch.testing.assert_close(actual, target, atol=1e-5, rtol=1e-5)
                    audit[node] = dict(input_shape=list(received.shape),
                                       initial_affine_max_error=float((actual - target).abs().max()))
            fused.clear()
            for handle in handles:
                handle.remove()

        handles.append(model.pred.register_forward_pre_hook(verify))
        return model

    with patch.object(r4, "DHGCMDA", build):
        yield
