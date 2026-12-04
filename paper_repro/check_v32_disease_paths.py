"""Test path-shape rules for SPLD disease similarity on held-out matrix cells."""
import argparse
import json
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

import numpy as np

from audit_release import git
from check_v32_disease_weights import mesh2022, similarity_csv, spld


def path_shape(a, b):
    shared = 0
    for x, y in zip(a, b):
        if x != y:
            break
        shared += 1
    return (*sorted((len(a), len(b))), shared)


def root_only(a, b):
    # Mean of the normalized shared-root weights with attenuation measured
    # once from the leaf and once from the root.
    leaves = 2 ** (1 - a) + 2 ** (1 - b)
    return (2 + leaves) / (2 * (4 - leaves))


def stats(errors):
    if not errors:
        return {"evaluated": 0}
    values = np.asarray(errors)
    return dict(evaluated=len(errors), matches_1e_9=int(sum(values <= 1e-9)),
                max_abs=float(values.max()), mean_abs=float(values.mean()))


def conflicts(groups):
    collisions = []
    min_errors = 0
    for values in groups.values():
        low, high = min(values), max(values)
        if high[0] - low[0] <= 2e-9:
            continue
        scores = sorted(row[0] for row in values)
        left = best = 0
        for right, value in enumerate(scores):
            while value - scores[left] > 2e-9:
                left += 1
            best = max(best, right - left + 1)
        min_errors += len(scores) - best
        collisions.append((high[0] - low[0], low, high))
    result = dict(groups=len(groups), pairs_in_repeated_groups=sum(len(v) for v in groups.values()
                  if len(v) > 1), conflicting_groups=len(collisions),
                  min_errors_any_rule_1e_9=min_errors)
    if collisions:
        spread, low, high = max(collisions)
        result["largest_conflict"] = dict(low=low, high=high, spread=spread)
    return result


def profile(rows, labels):
    occurrences = defaultdict(list)
    for path in rows:
        for depth in range(1, len(path) + 1):
            heading = labels[".".join(path[:depth])][0]
            occurrences[heading].append((len(path), depth))
    return {key: tuple(sorted(values)) for key, values in occurrences.items()}


def heading_key(x, y):
    # Identify repeated descriptors before stripping the actual names.
    pairs = [(x.get(n, ()), y.get(n, ())) for n in x.keys() | y.keys()]
    return min(tuple(sorted(pairs)), tuple(sorted((b, a) for a, b in pairs)))


def run(cache):
    positions, labels = mesh2022(cache)
    _, names, _ = spld()
    matrix = similarity_csv("DSSM3.2_3.csv", len(names))
    paths = {i: [tuple(code.split(".")) for code in positions[n.lower()]]
             for i, n in enumerate(names) if n.lower() in positions}
    clean = {i for i, rows in paths.items() if len(rows) == 1 and all(
        len(positions[labels[".".join(rows[0][:k])][0]]) == 1 for k in range(1, len(rows[0]) + 1))}

    # Establish the lookup exclusively from the original 44 headings.
    lookup = {}
    discovery_root = []
    for i, j in combinations(sorted(clean), 2):
        shape = path_shape(paths[i][0], paths[j][0])
        value = matrix[i, j]
        if shape[2]:
            assert lookup.setdefault(shape, value) == value
            if shape[2] == 1:
                discovery_root.append(abs(root_only(*shape[:2]) - value))
        else:
            assert value == 0

    groups = defaultdict(list)
    heading_groups = defaultdict(list)
    profiles = {i: profile(rows, labels) for i, rows in paths.items()}
    direct_scores = defaultdict(list)
    errors = defaultdict(list)
    positive = defaultdict(int)
    roots = defaultdict(list)
    for i, j in combinations(paths, 2):
        observed = float(matrix[i, j])
        if observed:
            key = heading_key(profiles[i], profiles[j])
            direct_scores[key].append(observed)
        if i in clean and j in clean:
            continue
        multi = max(len(paths[i]), len(paths[j])) > 1
        group = "multiple_paths" if multi else "single_path"
        shapes = sorted(path_shape(a, b) for a, b in product(paths[i], paths[j]))
        signature = (tuple(sorted((len(paths[i]), len(paths[j])))), tuple(shapes))
        if not observed:
            continue
        row = (observed, i+1, j+1)
        groups[signature].append(row)
        heading_groups[key].append(row)
        positive[group] += 1
        if not multi:
            a, b, h = shapes[0]
            if h == 1:
                cohort = "both_outside_44" if i not in clean and j not in clean else "one_outside_44"
                roots[cohort].append(abs(root_only(a, b) - observed))
        if any(h and (a, b, h) not in lookup for a, b, h in shapes):
            continue
        scores = [lookup[(a, b, h)] if h else 0.0 for a, b, h in shapes]
        nonzero = [s for s in scores if s]
        assert nonzero
        for rule, score in (("max", max(scores)), ("mean_all", np.mean(scores)),
                            ("mean_positive", np.mean(nonzero))):
            errors[group, rule].append(abs(score - observed))

    # Transfer to the 46 mappings selected previously on binary support only.
    audit = json.loads(git("show", "89937fa:paper_repro/evidence/v32-disease-weights.json"))
    overlaps = []
    direct_by_name = {names[i].lower(): i for i in paths}
    for mapping in audit["mappings"]:
        if mapping["status"] == "consistent":
            name, = mapping["candidates"]
            i = mapping["id_1based"] - 1
            mapped_paths = [tuple(code.split(".")) for code in positions[name]]
            profiles[i] = profile(mapped_paths, labels)
            if name in direct_by_name:
                j = direct_by_name[name]
                # Test a distinct child one level below every parent path.
                # The new leaf identity is shared across that child's paths.
                child = {n: tuple((length + 1, depth) for length, depth in visits)
                         for n, visits in profiles[i].items()}
                child["<candidate>"] = tuple(sorted((len(p)+1, len(p)+1) for p in mapped_paths))
                child_errors = []
                for k in paths:
                    if matrix[i,k] > 0:
                        refs = direct_scores.get(heading_key(child, profiles[k]))
                        if refs and max(refs) - min(refs) <= 1e-9:
                            child_errors.append(abs(matrix[i,k] - refs[0]))
                other = [k for k in paths if k != j]
                overlaps.append(dict(candidate=i+1, direct_id=j+1, between=float(matrix[i,j]),
                    max_abs_other_direct=float(np.max(abs(matrix[i,other] - matrix[j,other]))),
                    virtual_child=stats(child_errors)))
    mapped_total = defaultdict(int)
    mapped_errors = defaultdict(list)
    unmapped_scores = defaultdict(int)
    candidate_direct = defaultdict(list)
    disagreements = []
    for i, j in combinations(profiles, 2):
        if i in paths and j in paths:
            continue
        if matrix[i, j] == 0:
            continue
        cohort = "candidate_to_direct" if i in paths or j in paths else "two_candidates"
        mapped_total[cohort] += 1
        scores = direct_scores.get(heading_key(profiles[i], profiles[j]))
        if not scores or max(scores) - min(scores) > 1e-9:
            unmapped_scores[cohort] += 1
            continue
        predicted = scores[0]
        error = abs(predicted - matrix[i, j])
        mapped_errors[cohort].append(error)
        if cohort == "candidate_to_direct":
            candidate_direct[j if i in paths else i].append(error)
        if error > 1e-9:
            disagreements.append(dict(ids_1based=[i+1,j+1], predicted=predicted,
                                      observed=float(matrix[i,j])))
    return dict(direct=len(paths), discovery_headings=len(clean), discovery_positive_shapes=len(lookup),
                evaluation_pairs=len(paths)*(len(paths)-1)//2 - len(clean)*(len(clean)-1)//2,
                evaluation_positives=dict(positive), discovery_root_formula=stats(discovery_root),
                single_path_shared_root_formula={key: stats(rows) for key, rows in roots.items()},
                lookup_on_positive_pairs={group: {rule: stats(errors[group, rule]) for rule in
                    ("max", "mean_all", "mean_positive")} for group in positive},
                positive_pair_signatures=dict(path_shapes=conflicts(groups),
                    heading_occurrences=conflicts(heading_groups)),
                transfer_to_46=dict(positive_pairs=dict(mapped_total), without_prediction=dict(unmapped_scores),
                    candidates_sharing_direct_heading=overlaps,
                    candidate_to_direct_by_id={i+1: stats(rows) for i, rows in sorted(candidate_direct.items())},
                    evaluated={key: stats(rows) for key, rows in mapped_errors.items()},
                    mismatch_count=len(disagreements), largest_mismatch=max(disagreements, default=None,
                    key=lambda r: abs(r["predicted"] - r["observed"]))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    print(json.dumps(run(args.cache), indent=2))
