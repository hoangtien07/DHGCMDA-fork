"""Trace scalar targets and the source of class counts without consulting test scores."""
import ast
import contextlib
import csv
import hashlib
import io
from itertools import groupby, permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from audit_release import REVISION, git
from check_case_universes import SNAPSHOT
from check_r4_tdrc_v32_axes import DATA, OUT
from check_v32_release_r4_contract import definition, read_scalar
from prepare_v32 import ASSOCIATIONS, RELEASE_TYPES, SOURCE_TYPES
from research_score import digest, read_json, write_json


FORK = "eaa25003cb14d7230e801dd15c19aec7380bbdc9"
SPLD_LOADER = "forensics/spld_recovered/SPLDHyperAWNTF/data/MDAv3_3_GetData.py"


def collapse(labels, order):
    scalar = np.zeros(labels.shape[:2], dtype=np.int8)
    for k in order:
        scalar[labels[:, :, k]] = k + 1
    return scalar


def counts(scalar, n):
    return np.bincount(scalar.ravel(), minlength=n + 1)[1:].tolist()


def dataset(rows, shape):
    labels = np.zeros(shape, dtype=bool)
    labels[tuple(rows.T)] = True
    assert labels.sum() == len(rows)
    return labels


def raw_hmdd_orders(source, labels):
    axes = []
    for axis in ("miRNA", "disease"):
        names = source(FORK, f"v3.2_spld_paper/{axis}_names.txt").decode("utf-8-sig").splitlines()
        axes.append({n.strip().casefold(): i for i, n in enumerate(names)})
    assert tuple(map(len, axes)) == labels.shape[:2]

    def records(stem):
        data = source(SNAPSHOT, f"faithful_repro/lit/cuilab_old/{stem}.txt")
        return csv.DictReader(io.StringIO(data.decode("latin-1")), delimiter="\t")

    codes = {}
    for k, kind in enumerate(RELEASE_TYPES):
        for row in records(kind):
            assert codes.setdefault(row["category"], k) == k
    projected = {}
    for stem in ("alldata", "alldata_bak210505"):
        rows = []
        excess = set()
        for row in records(stem):
            m = axes[0].get(row["mir"].strip().casefold())
            d = axes[1].get(row["disease"].strip().casefold())
            k = codes.get(row["category"])
            if None in (m, d, k):
                continue
            if labels[m, d, k]:
                rows.append((m, d, k))
            else:
                excess.add((m, d, k))
        assert len(excess) == 1 and len(set(rows)) == labels.sum()
        # Retaining the last occurrence of each triple preserves last-row-wins on each pair.
        projected[stem] = {mode: np.array(sequence) for mode, sequence in (
            ("first", list(dict.fromkeys(rows))), ("last", list(dict.fromkeys(reversed(rows)))[::-1]))}
    return projected


def run():
    blobs = {}

    def source(rev, path):
        data = git("show", f"{rev}:{path}")
        blobs[f"{rev}:{path}"] = hashlib.sha256(data).hexdigest()
        return data

    loader = definition(source(REVISION, "prepareData.py"), "read_association_csv")
    trainer = definition(source(REVISION, "main_experiments_hetero1.py"), "SimplifiedMultiTypeAssociationLoss")
    with contextlib.redirect_stdout(io.StringIO()):
        loss = trainer(SimpleNamespace(alpha=.5))
    v2_csv = source(REVISION, "v2.0_495m383D/" + ASSOCIATIONS)
    v2 = np.loadtxt(io.BytesIO(v2_csv), delimiter=",", dtype=int) - 1
    base = tuple(range(4))
    assert [k for k, _ in groupby(v2[:, 2])] == list(base)
    v2_scalar = read_scalar(loader, v2, (495, 383))
    v2_y = dataset(v2, (495, 383, 4))
    support = counts(v2_scalar, 4)
    matches = [o for o in permutations(base) if np.array_equal(collapse(v2_y, o), v2_scalar)]
    support_matches = [o for o in permutations(base) if counts(collapse(v2_y, o), 4) == support]
    raw = v2_y.sum((0, 1))
    assert support == [367, 157, 293, 681] and base in matches
    w = 1 / (1 - .99999 ** np.asarray(support))
    np.testing.assert_allclose(loss.class_weights.numpy(), 4 * w / w.sum(), atol=1e-7, rtol=0)

    # The diagnostic reads the raw CSV. Execute its output against the same pinned bytes.
    diagnostic = source(REVISION, "wieghts.py")
    scope = {"__name__": "archived_distribution"}
    exec(compile(diagnostic, "wieghts.py", "exec"), scope)
    with TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        (Path(tmp) / ASSOCIATIONS).write_bytes(v2_csv)
        stats = scope["DataDistributionAnalyzer"](tmp).analyze_and_generate_weights()
    np.testing.assert_array_equal([stats["type_stats"][i]["count"] for i in range(1, 5)], raw)
    np.testing.assert_allclose(stats["class_weights"], len(v2) / (4 * raw))

    def csv_rows(path, header=False):
        return np.loadtxt(io.BytesIO(source(FORK, path)), delimiter=",", skiprows=int(header), dtype=int)

    local_rows = csv_rows("v3.2_spld_paper/triplets.csv", header=True)
    pipeline_rows = csv_rows("v3.2_spld_paper_pipeline/" + ASSOCIATIONS) - 1
    to_release = np.array([RELEASE_TYPES.index(k) for k in SOURCE_TYPES])
    local_rows[:, 2] = to_release[local_rows[:, 2]]
    shape = (411, 271, 5)
    labels = dataset(local_rows, shape)
    np.testing.assert_array_equal(dataset(pipeline_rows, shape), labels)
    with np.load(DATA) as z:
        np.testing.assert_array_equal(labels[:, :, to_release], z["Y"])
    orders = {key: tuple(int(k) for k, _ in groupby(rows[:, 2]))
              for key, rows in (("local_csv", local_rows), ("early_pipeline_csv", pipeline_rows))}
    tree = ast.parse(source(FORK, SPLD_LOADER))
    channel_order, = [ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "type_name" for t in n.targets)]
    assert [RELEASE_TYPES[i] for i in orders["early_pipeline_csv"]] == channel_order
    for rows, order in ((local_rows, orders["local_csv"]), (pipeline_rows, orders["early_pipeline_csv"])):
        assert sorted(order) == list(range(5))
        np.testing.assert_array_equal(collapse(labels, order), read_scalar(loader, rows, shape[:2]))
    # Old named HMDD files favor the opposite meaning for release codes 3 and 4.
    families = {}
    for family, legacy in (("release_names", base), ("historical_names", (0, 1, 3, 2))):
        variants = {f"{family}_tissue_{i + 1}": (*legacy[:i], 4, *legacy[i:]) for i in range(5)}
        orders.update(variants)
        families[family] = list(variants)

    raw_records = raw_hmdd_orders(source, labels)
    raw_checks = {}
    for stem, variants in raw_records.items():
        raw_checks[stem] = {}
        for mode, rows in variants.items():
            scalar = read_scalar(loader, rows, shape[:2])
            changes = {o: int((collapse(labels, o) != scalar).sum()) for o in permutations(range(5))}
            minimum = min(changes.values())
            raw_checks[stem][mode] = dict(
                scalar_sha256=hashlib.sha256(scalar.astype("uint8").tobytes()).hexdigest(),
                different_from_orders={key: changes[order] for key, order in orders.items()},
                minimum_different_over_120=minimum,
                closest_orders=[[RELEASE_TYPES[k] for k in o] for o, n in changes.items() if n == minimum])

    def compare(y):
        targets = {name: collapse(y, order) for name, order in orders.items()}
        def ambiguous(names):
            options = np.stack([targets[name] for name in names])
            return int((options.min(0) != options.max(0)).sum())
        return dict(positive_pairs=int(y.any(2).sum()),
                    ambiguous_by_family={family: ambiguous(names) for family, names in families.items()},
                    ambiguous_among_ten=ambiguous(families["release_names"] + families["historical_names"]),
                    supports={name: counts(t, 5) for name, t in targets.items()},
                    changed_pairs={a: {b: int((u != v).sum()) for b, v in targets.items()} for a, u in targets.items()})

    ref = read_json(OUT / "tdrc-r4-fit.json")
    assert digest(DATA) == ref["input_sha256"]
    folds = []
    for i, row in enumerate(ref["folds"]):
        path = OUT / f"r4-fold{i}-seed1234.npz"
        assert digest(path) == row["split_archive_sha256"] and row["fold"] == i
        with np.load(path) as z:
            fit = z["train"].copy()
        fit[:, 2] = to_release[fit[:, 2]]
        y = dataset(fit, shape)
        assert np.all(~y | labels)
        historical = collapse(y, orders["historical_names_tissue_5"])
        for variants in raw_records.values():
            for rows in variants.values():
                fit_rows = rows[y[tuple(rows.T)]]
                assert len(fit_rows) == len(fit)
                np.testing.assert_array_equal(read_scalar(loader, fit_rows, shape[:2]), historical)
        folds.append(dict(fold=i, fit_triples=len(fit), split_sha256=digest(path), **compare(y)))
    pilot = read_json(OUT / "scalar-target-fold0.json")
    for key, rule in (("last_recount", "release_names_tissue_5"), ("local_recount", "local_csv")):
        np.testing.assert_array_equal(np.asarray(folds[0]["supports"][rule])[to_release],
                                      pilot["rows"][key]["retained_by_type"])
    return dict(types_in_release_code_order=RELEASE_TYPES, source_sha256=blobs, dataset_sha256=digest(DATA),
                v20=dict(block_order=RELEASE_TYPES[:4], raw_counts=raw.tolist(), loss_counts=support,
                         actual_loss_weights=loss.class_weights.tolist(), diagnostic_weights=stats["class_weights"],
                         orders_matching_targets=[[RELEASE_TYPES[i] for i in o] for o in matches],
                         orders_matching_supports=[[RELEASE_TYPES[i] for i in o] for o in support_matches]),
                v32=dict(orders_first_to_last={k: [RELEASE_TYPES[i] for i in o] for k, o in orders.items()},
                         spld_tensor_channels=channel_order, raw_hmdd=raw_checks, full=compare(labels), fit_folds=folds))


if __name__ == "__main__":
    write_json(OUT / "scalar-label-order-lineage.json", run())
