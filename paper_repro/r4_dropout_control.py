"""Match native R4's CPU dropout stream and verify it against a full-CL replay."""
from contextlib import contextmanager
from copy import copy
from hashlib import sha256
from unittest.mock import patch

import numpy as np
import torch


@contextmanager
def trace_training(r4, *, consume_permutation=0):
    """Hash the ordered dropout site, input shape, probability and CPU RNG state each epoch."""
    epochs = []
    forward = r4.DHGCMDA.forward
    dropout = torch.nn.Dropout.forward
    sites = {}
    counts = []

    def trace_dropout(module, x):
        if module.training:
            assert x.device.type == "cpu"
            state.update(repr((sites[module], tuple(x.shape), x.dtype, module.p)).encode())
            state.update(torch.get_rng_state().numpy().tobytes())
            counts[-1] += 1
        return dropout(module, x)

    def train_forward(model, *inputs):
        nonlocal state
        if not model.training:
            return forward(model, *inputs)
        if not sites:
            sites.update((m, name) for name, m in model.named_modules() if isinstance(m, torch.nn.Dropout))
        state = sha256()
        counts.append(0)
        result = forward(model, *inputs)
        assert counts[-1] == 2 * model.a.nlayer + 2
        epochs.append(state.digest())
        if consume_permutation:
            torch.randperm(consume_permutation, device="cpu")
        return result

    state = None
    with patch.object(torch.nn.Dropout, "forward", trace_dropout), patch.object(r4.DHGCMDA, "forward", train_forward):
        yield epochs


def verify_full_stream(r4, data, fold, args, seed, observed, reference_scores, reference_epoch):
    full = copy(args)
    full.ablation = "none"
    full.epochs = len(observed)
    # Cover the diagnostic's whole trajectory, including epochs after native early stopping if needed.
    full.patience = full.epochs + 1
    r4.seed_all(seed)
    validation_calls = 0
    binary = r4.binary

    def check_validation(y, scores):
        nonlocal validation_calls
        if len(y) == 2 * len(fold["val"]):
            validation_calls += 1
            if validation_calls * full.eval_every == reference_epoch:
                np.testing.assert_array_equal(scores, reference_scores)
        return binary(y, scores)

    assert len(fold["val"]) != len(fold["test"])
    with trace_training(r4) as expected, patch.object(r4, "binary", check_validation):
        r4.run_fold(data, fold, full, torch.device("cpu"), print)
    assert validation_calls == full.epochs // full.eval_every
    assert expected == observed, "Dropout RNG, site, shape or probability differed from full CL"
    return dict(epochs=len(expected), dropout_calls=len(expected) * (2 * full.nlayer + 2),
                trace_sha256=sha256(b"".join(expected)).hexdigest(),
                archived_full_val_scores_matched=reference_epoch <= full.epochs)
