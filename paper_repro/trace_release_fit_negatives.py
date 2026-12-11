"""Observe the pinned v2.0 existence loss on each pair-CV fold before its first update."""
import hashlib
import sys
import tempfile
from contextlib import chdir
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from sklearn.metrics import roc_auc_score

from audit_release import HERE, RELEASE, prepare_release
from check_case_rank_bounds import binary_pairs
from research_score import digest, read_json, write_json


OUT = HERE / "evidence/release-reproduction"
C1 = HERE / "evidence/cpu-plan/c1-cpu"
# Ordered raw int64 bytes and first existence loss from the earlier v20-trace.json.
ANCHOR_IDS = "f9ccf4bd5a0d6ce9ce4a1709c492c28813b9082fcb8d04fc0776463e57dcdba8"
ANCHOR_LOSS = 0.749736487865448


class EndOfTrace(Exception):
    """The original focal loss has run and its input gradient has been measured."""


def trace_fold(author, cfg, batch, binary_only):
    author.seed_torch(cfg.seed)
    author.hypergraph_builder.cache.clear()
    author.hypergraph_builder.access_count.clear()
    model = author.HeterogenousGraphCLAMIR(cfg.mi_num, cfg.dis_num, [256, 256], 64, cfg)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0001, weight_decay=1e-5)
    criterion = author.SimplifiedMultiTypeAssociationLoss
    original = criterion._compute_existence_loss
    raw_pos, pool = (x.numpy() for x in batch[2])
    pool_mask = np.zeros(binary_only.shape, dtype=bool)
    pool_mask[tuple(pool.T)] = True
    assert pool_mask.sum() == len(pool) and not batch[4].numpy()[pool_mask].any()
    assert not pool_mask[tuple(batch[3][1].numpy().T)].any()
    record = {}
    selected = None

    def capture(self, pos, neg, predictions, targets):
        nonlocal selected
        loss = original(self, pos, neg, predictions, targets)
        valid = self._process_indices(neg, *predictions.shape)
        torch.testing.assert_close(valid, neg, atol=0, rtol=0)
        selected = valid.detach().cpu().numpy().copy()
        np.testing.assert_array_equal(pos.cpu().numpy(), raw_pos)
        assert len(selected) == len(np.unique(selected, axis=0)) == 10 * len(raw_pos)
        assert pool_mask[tuple(selected.T)].all()
        hit = binary_only[tuple(selected.T)]
        g, = torch.autograd.grad(loss, predictions)
        assert torch.isfinite(g).all() and (g[valid[hit, 0], valid[hit, 1]] > 0).all()
        scores = predictions.detach()[valid[:, 0], valid[:, 1]]
        terms = -self.alpha * scores.pow(self.focal_gamma) * torch.log(1 - scores + 1e-7)
        ps = predictions.detach()[pos[:, 0], pos[:, 1]]
        positive_loss = (-(1 - ps).pow(self.focal_gamma) * torch.log(ps + 1e-7)).sum()
        torch.testing.assert_close((positive_loss + terms.sum()) / (len(pos) + len(neg) + 1e-7), loss.detach())
        record.update(positive_pairs=len(pos), pool_pairs=len(pool), pool_binary_only=int(binary_only[pool_mask].sum()),
                      sampled_negatives=len(selected), sampled_binary_only=int(hit.sum()),
                      uniform_expected_hits=float(len(selected) * binary_only[pool_mask].mean()),
                      existence_loss=float(loss.detach()), binary_only_share_of_negative_loss=float(terms[hit].sum()/terms.sum()))
        raise EndOfTrace

    with patch.object(criterion, "_compute_existence_loss", capture):
        try:
            author.train_epoch_optimized(model, batch, optimizer, cfg)
        except EndOfTrace:
            pass
    assert selected is not None and record and not optimizer.state
    return record, selected


def main():
    revision = prepare_release()["commit"]
    sys.path.insert(0, str(RELEASE))
    import main_experiments_hetero1 as author

    assert author.device.type == "cpu"
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    config = read_json(C1 / "config.json")
    assert config["release"] == revision
    cfg = SimpleNamespace(**{**config["args"], "data_path": str(RELEASE), "epoch": 1})
    known = binary_pairs()
    arrays, rows = {}, []
    with tempfile.TemporaryDirectory(prefix="dhg-fit-trace-") as temp, chdir(temp):
        data = author.prepare_data(cfg)
        scalar = data["md_p"].numpy()
        binary_only = known & (scalar == 0)
        assert (scalar > 0).sum() == 1498 and known.sum() == 5430 and binary_only.sum() == 3932
        all_zeros = np.argwhere(scalar == 0)
        batches = author.Dataset(cfg, data)
        for i in range(cfg.validation):
            batch = batches[i]
            with np.load(C1 / f"fold_{i+1}.npz") as old:
                for k, ids in zip(("test_pos", "test_neg"), batch[3], strict=True):
                    np.testing.assert_array_equal(ids.numpy(), old[k])
                pos, neg = old["score_pos"][:, 0], old["score_neg"][:, 0]
                hit = binary_only[tuple(old["test_neg"].T)]
                assert hit.any() and not hit.all() and known[tuple(old["test_pos"].T)].all()
                eval_aucs = {}
                for k, group in (("all", neg), ("binary_only", neg[hit]), ("unrecorded", neg[~hit])):
                    truth = np.repeat([1, 0], [len(pos), len(group)])
                    eval_aucs[k] = float(roc_auc_score(truth, np.r_[pos, group]))
                np.testing.assert_allclose(eval_aucs["all"], hit.mean()*eval_aucs["binary_only"]
                                           + (1-hit.mean())*eval_aucs["unrecorded"], rtol=0, atol=1e-12)
            row, selected = trace_fold(author, cfg, batch, binary_only)
            if i == 0:
                assert hashlib.sha256(selected.tobytes()).hexdigest() == ANCHOR_IDS
                np.testing.assert_allclose(row["existence_loss"], ANCHOR_LOSS, atol=1e-6, rtol=0)
            rows.append(dict(fold=i, **row, c1_test_binary_only=int(hit.sum()), c1_test_negatives=len(neg),
                             c1_test_positives=len(pos), c1_existence_auc=eval_aucs))
            arrays[f"fold{i}_loss_negatives"] = selected
            arrays[f"fold{i}_binary_only"] = selected[binary_only[tuple(selected.T)]]
    ids_path = OUT / "v20-fit-loss-ids.npz"
    np.savez_compressed(ids_path, **arrays)
    union = np.unique(np.concatenate([arrays[f"fold{i}_binary_only"] for i in range(len(rows))]), axis=0)
    write_json(OUT / "v20-fit-loss-trace.json", dict(
        release=revision, dataset=config["args"]["dataset"], seed=cfg.seed, config_sha256=digest(C1 / "config.json"),
        protocol="Independent first loss call per release pair-CV fold; seed reset before model initialization",
        all_scalar_zeros=len(all_zeros), binary_only_pairs=int(binary_only.sum()), rows=rows,
        distinct_sampled_binary_only=len(union), ids_zero_based_sha256=digest(ids_path),
        c1_mean_test_auc={k: float(np.mean([r["c1_existence_auc"][k] for r in rows])) for k in eval_aucs}))


if __name__ == "__main__":
    main()
