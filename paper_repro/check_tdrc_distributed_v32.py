"""Run native TDRC triplet CV on the original v3.2 axes, channel order and disease matrix."""
import numpy as np
from types import SimpleNamespace

from check_r4_tdrc_v32_axes import OUT, RAR, table
from check_tdrc_table4_v20 import TDRC, distributed_cv, functional
from research_score import digest, read_json, write_json


def matrix(stem, nrows):
    header, *rows = table(stem)
    assert list(map(int, header[1:])) == list(range(447))
    values = np.asarray(rows, dtype=float)
    np.testing.assert_array_equal(values[:,0], np.arange(nrows))
    assert np.isfinite(values).all()
    return values[:,1:]


def run():
    stems = ("target", "circu", "epic", "genetic", "tissue")
    y = np.stack([matrix(stem, 713) for stem in stems], axis=2)
    assert np.isin(y, (0,1)).all()
    raw = matrix("Dis_sim", 447)
    assert np.array_equal(raw, raw.T) and raw.min() >= 0
    # Match GetData.__get_data__ on original TDRC row/column IDs.
    disease = raw - np.diag(raw.diagonal())
    previous = read_json(OUT / "r4-tdrc-candidate-axes.json")["mapping"]
    assert y.sum() == previous["tdrc_positives"] and digest(RAR) == previous["tdrc_archive_sha256"]
    per_type = np.sum([previous["by_type"][key] for key in ("shared","tdrc_only_on_shared","tdrc_outside")],axis=0)
    np.testing.assert_array_equal(y.sum((0,1)), [per_type[previous["tdrc_files_in_r4_order"].index(s)] for s in stems])
    data = SimpleNamespace(type_tensor=y, dis_sim=np.asmatrix(disease),
                           get_functional_sim=lambda train: functional(train.astype(bool), disease))
    result = distributed_cv(data, OUT / "tdrc-distributed-v32-scores.npz")
    return dict(archive_sha256=digest(RAR), channels=list(stems), positives_per_type=y.sum((0,1)).astype(int).tolist(),
                sources={p:digest(TDRC/p) for p in ("method.py","experiments.py","data.py")},
                disease_similarity="finite Dis_sim.csv, diagonal removed as in GetData", **result)


if __name__ == "__main__":
    write_json(OUT / "tdrc-distributed-v32.json", run())
