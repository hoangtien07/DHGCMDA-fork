"""Trace the fork's four case-ranking rules, including ties at rank 15."""
import ast
import csv
import hashlib
import io
import json

import numpy as np

from check_case_rank_bounds import HERE, K, SOURCE, TYPES, git, names_by_id
from check_case_tensor_origin import RUNS
from research_score import write_json


def ranker():
    # Run the original pure ranking functions without importing its training CLI.
    raw = git("show", f"{SOURCE}:rerank_case_study.py")
    tree = ast.parse(raw)
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef)
                 and f.name in {"softmax", "rank_with_strategy"}]
    scope = {"np": np, "TYPE_MAP": dict(enumerate(TYPES, 1))}
    exec(compile(tree, "rerank_case_study.py", "exec"), scope)
    return scope["rank_with_strategy"], hashlib.sha256(raw).hexdigest()


def bounds(above, tied, target):
    slots = K - np.count_nonzero(above)
    fixed = np.count_nonzero(above & target)
    return [int(fixed + max(0, slots - np.count_nonzero(tied & ~target))),
            int(fixed + min(slots, np.count_nonzero(tied & target)))]


def analyze(rank, tensor, d, names, paper, strategy, score, archive):
    def call(labels):
        return rank(tensor, d, strategy, names, labels)[0]

    rows = call(paper)
    fields = ("rank", "miRNA_name", "predicted_type", "score")
    def predictions(items):
        return [tuple(r[f] for f in fields) for r in items]

    assert predictions(rows) == predictions(call({}))
    names_hit = np.array([names[m] in paper for m in range(len(score))])
    channels = tensor[:, d, 1:].argmax(1)
    typed_hit = np.array([paper.get(names[m]) == TYPES[ch] for m, ch in enumerate(channels)])
    cut = np.partition(score, -K)[-K]
    above, tied = score > cut, score == cut
    reverse_names = {n: i for i, n in names.items()}
    def verify(items):
        ids = np.array([reverse_names[r["miRNA_name"]] for r in items])
        assert len(set(ids)) == K and np.all(score[ids] >= cut) and set(np.flatnonzero(above)) <= set(ids)
        assert [r["predicted_type"] for r in items] == [TYPES[channels[m]] for m in ids]
        assert np.array_equal(score[ids], [r["score"] for r in items])
        assert np.all(score[ids[:-1]] >= score[ids[1:]])
        return [int(names_hit[ids].sum()), int(typed_hit[ids].sum())]

    replay = verify(rows)
    recorded = None
    common_names = None
    if archive is not None:
        recorded = verify(archive["top15"])
        assert recorded == [archive["overlap"], archive["type_match"]]
        common_names = len({r["miRNA_name"] for r in rows} & {r["miRNA_name"] for r in archive["top15"]})
    stable_ids = np.argsort(-score, kind="stable")[:K]
    return dict(replay_name_and_typed=replay, archived_name_and_typed=recorded, common_with_archive=common_names,
                replay_typed_matches=[(r["rank"], r["miRNA_name"], r["predicted_type"]) for r in rows
                                      if paper.get(r["miRNA_name"]) == r["predicted_type"]],
                archive_identical=None if archive is None else predictions(rows) == predictions(archive["top15"]),
                stable_id_order_hits=[int(names_hit[stable_ids].sum()), int(typed_hit[stable_ids].sum())],
                distinct_scores=len(np.unique(score)), minimum=float(score.min()), maximum=float(score.max()),
                cutoff=float(cut), above=int(above.sum()), tied=int(tied.sum()),
                name_hit_bounds=bounds(above, tied, names_hit), typed_hit_bounds=bounds(above, tied, typed_hit))


def evaluate():
    rank, ranker_sha = ranker()
    names = {i - 1: name for i, name in names_by_id("miRNA name.xls").items()}
    with (HERE / "evidence/release-reproduction/case-ledger.csv").open(encoding="utf-8") as f:
        ledger = list(csv.DictReader(f))
    reports = {}
    for rev, _, folder in RUNS:
        raw = git("show", f"{rev}:results/case_study_score.npy")
        assert raw == git("show", f"{SOURCE}:{folder}/case_study_score.npy")
        tensor = np.load(io.BytesIO(raw), allow_pickle=False)
        archive_path = f"{folder}/rerank_summary.json"
        archive = None
        if git("ls-tree", SOURCE, archive_path).strip():
            archive = json.loads(git("show", f"{SOURCE}:{archive_path}"))
            assert git("show", f"{rev}:rerank_case_study.py") == git("show", f"{SOURCE}:rerank_case_study.py")
        tables = {}
        for table, key in [("5", "breast"), ("6", "hcc")]:
            rows = [r for r in ledger if r["table"] == table]
            (d,) = {int(r["disease_id"]) - 1 for r in rows}
            paper = {r["mirna"]: r["kind"] for r in rows}
            assert len(paper) == K
            types = tensor[:, d, 1:]
            exps = np.exp(types - types.max(1, keepdims=True))
            scores = dict(max_type=types.max(1), sum_type=types.sum(1), exist_only=tensor[:, d, 0],
                          softmax_t=(exps / exps.sum(1, keepdims=True)).max(1))
            tables[table] = {s: analyze(rank, tensor, d, names, paper, s, v, archive[s][key] if archive else None)
                             for s, v in scores.items()}
        reports[rev] = dict(folder=folder, tensor_sha256=hashlib.sha256(raw).hexdigest(), tables=tables)
    return dict(source=SOURCE, reranker_sha256=ranker_sha, runs=reports)


if __name__ == "__main__":
    write_json(HERE / "evidence/case-fork-exports.json", evaluate())
