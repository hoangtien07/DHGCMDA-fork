"""Audit a pre-fit case-file substitution using the pinned v2 loader and first miRNA view."""
import io
import json
import runpy
from contextlib import chdir, redirect_stdout
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from threadpoolctl import threadpool_limits

from audit_release import DATASET, REVISION, git
from check_release_anchors import release_file
from prepare_v32 import gip


def hamming(rows):
    counts = rows.sum(axis=1)
    return counts[:, None] + counts - 2 * (rows @ rows.T)


def read_distances(kernel):
    # A distance-one pair determines the scale; verify integer distances everywhere.
    kernel = kernel.astype(np.float64)
    gamma = -np.log(kernel[kernel < 1].max())
    values = -np.log(kernel) / gamma
    assert np.max(np.abs(values - np.rint(values))) < 0.001
    return np.rint(values).astype(int), round(len(kernel) / gamma)


def recover(kernel, retained):
    distances, total = read_distances(kernel)
    # If the smallest nonzero distance were k >= 2, the GIP normalization
    # would require at least twice this many ones, beyond two hidden columns.
    assert retained.sum() <= total <= retained.sum() + 2 * len(kernel) < 2 * total
    residual = distances - hamming(retained)
    profiles, inverse = np.unique(residual, axis=0, return_inverse=True)
    assert len(profiles) == 4
    corners = list(product((0, 1), repeat=2))
    candidates = []
    valid = 0
    for order in permutations(corners):
        bits = np.array(order)[inverse]
        if not np.array_equal(hamming(bits), residual):
            continue
        valid += 1
        if int(bits.sum() + retained.sum()) == total:
            candidates.append(bits)
    assert valid == 8 and len(candidates) == 2
    assert np.array_equal(candidates[0][:, ::-1], candidates[1])
    return candidates


def main():
    stem = "multi_all_mirna_disease_pairs_without_negative"
    raw = np.loadtxt(io.BytesIO(release_file("all_mirna_disease_pairs.csv")), delimiter=",", dtype=int)
    full = np.zeros((495, 383), dtype=int)
    full[raw[:, 0] - 1, raw[:, 1] - 1] = raw[:, 2]
    assert len(raw) == full.size and np.unique(raw[:, :2], axis=0).shape[0] == full.size
    assert np.isin(full, [0, 1]).all()
    with TemporaryDirectory() as tmp, chdir(tmp):
        data = Path(DATASET)
        data.mkdir()
        for name in ["D_SSM1.txt", "D_SSM2.txt", "M_FSM.txt", "M_GSM.txt"]:
            (data / name).write_bytes(release_file(name))
        for name in ["prepareData.py", "hypergraph_construct_KNN.py"]:
            Path(name).write_bytes(git("show", f"{REVISION}:{name}"))
        loader = runpy.run_path("prepareData.py")["prepare_data_optimized"]
        knn = runpy.run_path("hypergraph_construct_KNN.py")["construct_H_with_KNN"]
        conditions = []
        for suffix in ("", "_forcasestudy"):
            (data / f"{stem}.csv").write_bytes(release_file(f"{stem}{suffix}.csv"))
            with redirect_stdout(io.StringIO()):
                ds = loader(SimpleNamespace(data_path=".", validation=5))
            keys = ("md_p", "mi_fun", "dis_sem", "m_ss", "d_gs", "IM", "ID")
            conditions.append({key: ds[key].numpy() for key in keys})
        standard, case = conditions
        typed = case["md_p"]
        changed = np.flatnonzero(np.any(typed != standard["md_p"], axis=0))
        assert (changed + 1).tolist() == [50, 236] and not typed[:, changed].any()
        for key in ("mi_fun", "dis_sem", "m_ss", "d_gs"):
            assert np.array_equal(standard[key], case[key])
        for key in ("IM", "ID"):
            assert not np.array_equal(standard[key], case[key])
        retained = full.copy()
        retained[:, changed] = 0
        kernel = case["m_ss"]
        np.testing.assert_array_equal(kernel, gip(full).astype(np.float32))
        candidates = recover(kernel, retained)
        # Independently orient the two columns with the disease-side release file.
        # The loader above did not have D_GSM.txt in its input directory.
        disease_kernel = np.loadtxt(io.BytesIO(release_file("D_GSM.txt")))
        disease_distances, total = read_distances(disease_kernel)
        oriented = []
        for bits in candidates:
            reconstructed = retained.copy()
            reconstructed[:, changed] = bits
            if reconstructed.sum() == total and np.array_equal(hamming(reconstructed.T), disease_distances):
                oriented.append(bits)
        assert len(oriented) == 1 and np.array_equal(oriented[0], full[:, changed])
        rebuilt = gip(retained).astype(np.float32)
        residual, _ = read_distances(rebuilt)
        assert np.array_equal(residual, hamming(retained))
        incidence = []
        for view in (kernel, rebuilt):
            features = np.concatenate([typed, view], axis=1)
            incidence.append(np.asarray(knn(features, [13], False)))
        original, masked = incidence
        assert np.all(original.sum(0) == 13) and np.all(masked.sum(0) == 13)
        return dict(
            release=REVISION, disease_ids=(changed + 1).tolist(),
            typed_nonzero=[int(np.count_nonzero(x["md_p"])) for x in conditions],
            typed_removed_per_disease=np.count_nonzero(standard["md_p"][:, changed], axis=0).tolist(),
            binary_positive_per_disease=oriented[0].sum(0).tolist(),
            binary_positive_retained=int(retained.sum()), binary_candidates=len(candidates),
            candidates_with_disease_kernel=len(oriented), binary_bits_checked=int(oriented[0].size),
            changed_knn_centers=int(np.any(original != masked, axis=0).sum()),
            replaced_knn_memberships=int(np.count_nonzero((original != 0) & (masked == 0))),
            total_knn_memberships=int(original.sum()),
        )


if __name__ == "__main__":
    with threadpool_limits(1):
        print(json.dumps(main(), indent=2))
