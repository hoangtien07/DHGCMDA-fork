"""Test how exact ties at the KNN cutoff affect the first round-2 loss."""
from unittest.mock import patch

import numpy as np
import torch

from trace_v20_avf import EPOCH, fingerprint, load_experiment, trainer


class FirstEpochLogged(Exception):
    pass


def probe(data, split, args, fold, policy):
    sort, graph = np.argsort, trainer.knn_G
    counts, hashes, messages = [], [], []

    def rank(values, axis):
        assert axis == 1
        native = sort(values, axis=1)
        k = args.K + 1  # Includes the center.
        node = {495: "miRNA", 383: "disease"}[len(values)]
        if policy in ("ascending", f"ascending_{node}"):
            order = sort(values, axis=1, kind="stable")
        elif policy == "descending":
            order = values.shape[1] - 1 - sort(values[:, ::-1], axis=1, kind="stable")
        else:
            order = native.copy()
            if policy == "same_set":
                order[:, :k] = native[:, :k][:, ::-1]
        ranked = np.take_along_axis(values, native, axis=1)
        # For all four policies every row selects the same multiset of K+1 values.
        np.testing.assert_array_equal(np.sort(np.take_along_axis(values, order[:, :k], axis=1)),
                                      ranked[:, :k])
        assert np.any(order[:, :k] == np.arange(len(values))[:, None], axis=1).all()
        boundary = ranked[:, k-1] == ranked[:, k]
        changed = np.any(np.sort(native[:, :k]) != np.sort(order[:, :k]), axis=1)
        assert not np.any(changed & ~boundary)
        counts.append((int(boundary.sum()), int(changed.sum())))
        return order

    def build(features, k):
        with patch.object(np, "argsort", rank):
            result = graph(features, k)
        hashes.append(fingerprint(result))
        return result

    def stop(message):
        messages.append(tuple(map(float, EPOCH.search(message).groups())))
        raise FirstEpochLogged

    trainer.seed_all(args.seed + fold)
    with patch.object(trainer, "knn_G", build):
        try:
            trainer.run_fold(data, split, args, torch.device("cpu"), stop)
        except FirstEpochLogged:
            pass
    assert len(hashes) == len(counts) == 4 and len(messages) == 1
    return np.array(counts), hashes, np.array(messages[0])


def main():
    data, historical, args, folds = load_experiment()
    policies = ("native", "same_set", "ascending", "descending", "ascending_miRNA", "ascending_disease")
    errors = {p: [] for p in policies}
    print("fold mode policy cutoff_ties/changed_sets(m1,m2,d1,d2) local_rec archived_rec delta")
    for f, split in enumerate(folds):
        for mode, cfg in args.items():
            old = historical[mode][f]
            reconstruction = {}
            for policy in policies:
                counts, hashes, live = probe(data, split, cfg, f, policy)
                if policy == "native":
                    native_hashes, native_losses = hashes, live
                elif policy == "same_set":
                    assert hashes == native_hashes
                    np.testing.assert_array_equal(live, native_losses)
                elif policy == "ascending_miRNA":
                    assert hashes[2:] == native_hashes[2:]
                elif policy == "ascending_disease":
                    assert hashes[:2] == native_hashes[:2]
                errors[policy].append(live - old)
                reconstruction[policy] = live[-1]
                print(f, mode, policy, counts.tolist(), f"{live[-1]:.2f}",
                      f"{old[-1]:.2f}", f"{live[-1]-old[-1]:+.2f}")
            # Before any update, each reconstruction uses only its own modality.
            # Each reported loss is rounded to .01, on top of the float32 sum.
            mi = reconstruction["ascending_miRNA"] - reconstruction["native"]
            dis = reconstruction["ascending_disease"] - reconstruction["native"]
            residual = reconstruction["ascending"] - reconstruction["native"] - mi - dis
            assert abs(residual) < .03
            print(f"fold {f} {mode} ascending minus native: miRNA {mi:+.2f} disease {dis:+.2f}",
                  f"residual {residual:+.2f}")
    for policy, differences in errors.items():
        d = np.asarray(differences)
        print(policy, "exact rec / all six / mean abs rec / max abs rec",
              np.sum(d[:, -1] == 0), np.sum((d == 0).all(1)),
              f"{np.abs(d[:, -1]).mean():.3f}", f"{np.abs(d[:, -1]).max():.2f}")


if __name__ == "__main__":
    main()
