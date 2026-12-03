"""Build only the historical first four hypergraph incidences, without a trainer."""

import ast
import hashlib
from io import BytesIO
import json
import subprocess
from types import SimpleNamespace

import numpy as np


RELEASE = "06f9ba3"
SWEEP = "17dd84b"
INPUT = "v2.0_495m383D"
TRAINER = "main_experiments_hetero1.py"
KNN = "hypergraph_construct_KNN.py"
KS = (1, 3, 5, 7, 9, 11, 13, 15)


def blob(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"])


def tree(revision, path):
    return ast.parse(blob(revision, path).decode("utf-8-sig"))


def knn(revision):
    retained = {"Eu_dis", "hyperedge_concat", "construct_H_with_KNN_from_distance",
                "construct_H_with_KNN"}
    functions = [node for node in tree(revision, KNN).body
                 if isinstance(node, ast.FunctionDef) and node.name in retained]
    namespace = {"np": np}
    exec(compile(ast.Module(body=functions, type_ignores=[]), KNN, "exec"), namespace)
    return namespace["construct_H_with_KNN"]


def call_arguments(revision):
    trainer = next(node for node in tree(revision, TRAINER).body
                   if isinstance(node, ast.FunctionDef) and node.name == "train_epoch_optimized")
    calls = sorted((node for node in ast.walk(trainer)
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "constructHW_knn"), key=lambda node: node.lineno)
    return [next(keyword.value for keyword in call.keywords if keyword.arg == "K_neigs")
            for call in calls[:4]]


def inputs(name, **options):
    path = f"{INPUT}/{name}"
    raw = blob(SWEEP, path)
    assert raw == blob(RELEASE, path)
    input_hashes[name] = hashlib.sha256(raw).hexdigest()
    return np.loadtxt(BytesIO(raw), **options)


def cosine_neighbors(features, cardinality):
    x = features.astype(np.float64)
    x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)
    similarity = x @ x.T
    np.fill_diagonal(similarity, np.inf)
    nearest = np.argsort(-similarity, axis=1)[:, :cardinality]
    incidence = np.zeros((len(x), len(x)), dtype=np.float32)
    incidence[nearest, np.arange(len(x))[:, None]] = 1
    return incidence


def jaccard(first, second):
    intersect = np.count_nonzero(first * second, axis=0)
    union = first.sum(0) + second.sum(0) - intersect
    return float(np.mean(intersect / union))


input_hashes = {}
association = np.zeros((495, 383), dtype=np.float32)
for m, d, group in inputs("multi_all_mirna_disease_pairs_without_negative.csv", delimiter=",", dtype=int):
    association[m - 1, d - 1] = group

views = [
    ("miRNA_view1", association, "M_GSM.txt"),
    ("miRNA_view2", association, "M_FSM.txt"),
    ("disease_view1", association.T, "D_SSM2.txt"),
    ("disease_view2", association.T, "D_SSM1.txt"),
]
evaluated = {}
for revision in (RELEASE, SWEEP):
    builders = knn(revision)
    settings = call_arguments(revision)
    assert len(settings) == len(views)
    outputs = {}
    for (name, assoc, source), expression in zip(views, settings):
        features = np.column_stack((assoc, inputs(source, dtype=np.float32)))
        value = compile(ast.Expression(expression), TRAINER, "eval")
        degrees = {}
        matrices = {}
        for k in KS:
            effective = eval(value, {"__builtins__": {}}, {"args": SimpleNamespace(K_neigs=[k])})
            if effective[0] not in matrices:
                matrices[effective[0]] = builders(features, effective, False)
            incidence = matrices[effective[0]]
            assert np.all(incidence.sum(0) == effective[0]) and np.all(np.diag(incidence) == 1)
            degrees[k] = {
                "effective_knn_argument": effective[0],
                "vertices_per_hyperedge_including_center": int(incidence.sum(0)[0]),
                "incidences": int(incidence.sum()),
                "incidence_sha256": hashlib.sha256(incidence.tobytes()).hexdigest(),
            }
        outputs[name] = {
            "feature_shape": features.shape,
            "by_requested_K": degrees,
            "euclidean13_vs_cosine13_mean_jaccard": jaccard(matrices[13], cosine_neighbors(features, 13)),
            "euclidean13_vs_cosine14_mean_jaccard": jaccard(matrices[13], cosine_neighbors(features, 14)),
        }
    evaluated[revision] = outputs

for name, _, _ in views:
    release = evaluated[RELEASE][name]["by_requested_K"]
    sweep = evaluated[SWEEP][name]["by_requested_K"]
    assert len({entry["incidence_sha256"] for entry in release.values()}) == 1
    assert len({entry["incidence_sha256"] for entry in sweep.values()}) == len(KS)
    assert release[13] == sweep[13]

print(json.dumps({"numpy": np.__version__, "input_sha256": input_hashes,
                  "graphs": evaluated}, indent=2))
