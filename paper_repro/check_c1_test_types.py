"""Replay the first released C1 fold and intervene only at its final evaluation."""
import argparse
from contextlib import chdir
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from check_v20_view_routing import KEYS, archive_fold, digest, write_json

import numpy as np
import torch

HERE = Path(__file__).resolve().parent


def capture(path):
    with TemporaryDirectory(prefix="dhg-c1-final-") as tmp:
        os.environ["DHGCMDA_RUN_ROOT"] = tmp
        import run_v20

        class Captured(Exception):
            pass

        def first_fold(train, model, fold, optimizer, args):
            import main_experiments_hetero1 as author
            native = author.test_optimized

            def save(model, fold, mi, dis, g1, g2, g3, g4, hetero):
                outputs = native(model, fold, mi, dis, g1, g2, g3, g4, hetero)
                with archive_fold(1) as ref:
                    for key, value in zip(KEYS, (*fold[3], *outputs), strict=True):
                        np.testing.assert_array_equal(ref[key], value.numpy())
                torch.save((model, fold, (mi, dis, g1, g2, g3, g4), hetero), path)
                return outputs

            with patch.object(author, "test_optimized", save):
                _, steps = original(train, model, fold, optimizer, args)
            assert steps == 650
            raise Captured

        original = run_v20.train_full_fold
        sys.argv = ["run_v20.py", "c1", "--device", "cpu"]
        with chdir(tmp), patch.object(run_v20, "train_full_fold", first_fold):
            try:
                run_v20.main()
            except Captured:
                return
        raise AssertionError("First C1 fold did not finish")


def score(path):
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    sys.path.insert(0, str(HERE / "release"))
    import main_experiments_hetero1 as author

    # Local checkpoint created by capture(), including the release's last HGT graph.
    model, fold, original_inputs, hetero = torch.load(path, map_location="cpu", weights_only=False)
    model.eval()
    ids = fold[3][0]
    m, d = ids.T
    association = fold[4]
    truth = fold[5][m, d].long().numpy()
    support = np.bincount(truth, minlength=5)[1:]
    assert len(truth) == 268 and min(support) > 0
    np.testing.assert_array_equal(truth, association[m, d].numpy())

    def inputs(matrix):
        views = [torch.cat((matrix, fold[9]), dim=1), torch.cat((matrix, fold[1]), dim=1),
                 torch.cat((matrix.T, fold[8]), dim=1), torch.cat((matrix.T, fold[0]), dim=1)]
        graphs = [author.constructHW_knn(v.numpy(), [13], False) for v in views]
        return (views[0], views[2], *graphs)

    def infer(features, graph):
        _, _, pos, neg = author.test_optimized(model, fold, *features, graph)
        assert torch.isfinite(pos).all() and torch.isfinite(neg).all()
        return pos.numpy(), neg.numpy()

    baseline = inputs(association)
    assert all(torch.equal(x, y) for x, y in zip(baseline, original_inputs, strict=True))
    ref_pos, ref_neg = infer(baseline, hetero)
    with archive_fold(1) as archive:
        for key, val in zip(KEYS, (*fold[3], truth, fold[5][tuple(fold[3][1].T)], ref_pos, ref_neg), strict=True):
            np.testing.assert_array_equal(archive[key], val)
    seed = 1234
    swapped = np.random.default_rng(seed).permutation(truth)
    np.testing.assert_array_equal(np.sort(truth), np.sort(swapped))
    alternative = association.clone()
    alternative[m, d] = torch.as_tensor(swapped, dtype=association.dtype)
    changed = swapped != truth
    assert torch.equal(association > 0, alternative > 0)
    assert int(torch.count_nonzero(association != alternative)) == int(changed.sum())
    altered = inputs(alternative)
    graph = hetero.clone()
    for src, dst in (("miRNA", "disease"), ("disease", "miRNA")):
        edge = graph[src, "associates", dst]
        i, j = edge.edge_index if src == "miRNA" else edge.edge_index.flip(0)
        assert torch.equal(edge.edge_attr[:, 0], association[i, j])
        edge.edge_attr = alternative[i, j].unsqueeze(1)
    # The final HGT similarity edges encode training history and remain fixed.
    # Record whether type attributes alone can influence the predictor.
    attr_pos, attr_neg = infer(baseline, graph)
    np.testing.assert_array_equal(ref_pos, attr_pos)
    np.testing.assert_array_equal(ref_neg, attr_neg)
    scores, neg = infer(altered, graph)
    ref_choice = ref_pos[:, 1:].argmax(1) + 1
    new_choice = scores[:, 1:].argmax(1) + 1
    moved = ref_choice != new_choice

    def metrics(choice):
        correct = np.bincount(truth[truth == choice], minlength=5)[1:]
        recall = correct / support
        p, r = correct.sum()/len(truth), recall.mean()
        return dict(correct=correct.tolist(), recall_by_type=recall.tolist(),
                    precision=float(p), macro_recall=float(r), f1=float(2*p*r/(p+r)))

    component_checks = {}
    for label, features in (("node_features_only", (*altered[:2], *baseline[2:])),
                            ("hypergraphs_only", (*baseline[:2], *altered[2:]))):
        part_scores, _ = infer(features, hetero)
        part_choice = part_scores[:, 1:].argmax(1) + 1
        component_checks[label] = dict(prediction_changes=int((ref_choice != part_choice).sum()),
                                       **metrics(part_choice))
    sensitivity = []
    for repeat_seed in range(seed + 1, seed + 20):
        labels = np.random.default_rng(repeat_seed).permutation(truth)
        matrix = association.clone()
        matrix[m, d] = torch.as_tensor(labels, dtype=matrix.dtype)
        # Only indices, not scalar edge attributes, reach HGTConv.
        positive, _ = infer(inputs(matrix), hetero)
        choice = positive[:, 1:].argmax(1) + 1
        diff = (choice != ref_choice) & (labels != truth)
        sensitivity.append(dict(seed=repeat_seed, macro_recall=metrics(choice)["macro_recall"],
                                prediction_changes=int((choice != ref_choice).sum()),
                                toward=int((diff & (choice == labels)).sum()),
                                away=int((diff & (ref_choice == labels)).sum())))
    restored, restored_neg = infer(baseline, hetero)
    np.testing.assert_array_equal(restored, ref_pos)
    np.testing.assert_array_equal(restored_neg, ref_neg)
    return dict(seed=seed, fold=1, optimizer_steps=650, test_pairs=len(truth), support=support.tolist(),
                permuted_labels_changed=int(changed.sum()), scores_sha256=digest(ref_pos),
                alternative_scores_sha256=digest(scores), edge_attribute_only_score_changes=0,
                changed_hypergraph_cells=[int(torch.count_nonzero(a != b))
                                          for a, b in zip(baseline[2:], altered[2:], strict=True)],
                baseline=metrics(ref_choice), permuted_input=metrics(new_choice), component_checks=component_checks,
                positive_score_rows_changed=int(np.any(ref_pos != scores, axis=1).sum()),
                negative_score_rows_changed=int(np.any(ref_neg != neg, axis=1).sum()),
                prediction_changes=int(moved.sum()), changes_on_modified_labels=int((changed & moved).sum()),
                changes_toward_injected_label=int((changed & moved & (new_choice == swapped)).sum()),
                changes_away_from_injected_label=int((changed & moved & (ref_choice == swapped)).sum()),
                gained_true=int((moved & (new_choice == truth)).sum()),
                lost_true=int((moved & (ref_choice == truth)).sum()),
                ids_sha256=digest(ids), injected_labels_sha256=digest(swapped), sensitivity=sensitivity,
                alternative_prediction_in_archived_id_order=new_choice.tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["capture", "score"])
    parser.add_argument("checkpoint", type=Path)
    options = parser.parse_args()
    if options.mode == "capture":
        capture(options.checkpoint.resolve())
    else:
        write_json(HERE / "evidence/v20-view-routing/test-type-permutation.json", score(options.checkpoint.resolve()))
