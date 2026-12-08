"""Score the graph interventions by ID, retaining the original scalar targets."""
import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from probe_type_graph import CACHE, HERE, OUT, edit_matrix, recode
from check_v20_view_routing import archive_fold, digest, write_json
from prepare_v32 import RELEASE_TYPES, SOURCE_TYPES
import numpy as np
import torch


def metrics(y, scores):
    y = np.asarray(y, dtype=int)
    scores = np.asarray(scores)
    assert np.isfinite(scores).all()
    n = scores.shape[1] - 1
    pred = scores[:, 1:].argmax(1) + 1
    cm = np.zeros((n, n), dtype=int)
    np.add.at(cm, (y - 1, pred - 1), 1)
    hit, support = cm.diagonal(), cm.sum(1)
    present = support > 0
    p, r = hit.sum() / len(y), (hit[present] / support[present]).mean()
    return dict(n=len(y), support=support.tolist(), tp=hit.tolist(), confusion=cm.tolist(),
                recall_by_class=[a/b if b else None for a,b in zip(hit,support)],
                precision=p, recall=r, f1=2*p*r/(p+r) if p+r else 0.)


def inference(version, number, permutations_only=False, crossover=False, source_order=False):
    v20 = version == "v20"
    sys.path.insert(0, str(HERE / ("release" if v20 else "v32_release")))
    import main_experiments_hetero1 as author
    from check_c1_pair_mask import verify_graph

    path = HERE / f"runs/cpu/c1-cpu/fold{number}-final-eval.pt" if v20 else CACHE / f"fold{number}-A.pt"
    model, fold, native, graph = torch.load(path, weights_only=False, map_location="cpu")
    model.eval()
    ids = fold[3][0]
    matrix = fold[4]
    def compute(mat):
        features = [torch.cat((mat, fold[9]),1), torch.cat((mat, fold[1]),1),
                    torch.cat((mat.T, fold[8]),1), torch.cat((mat.T, fold[0]),1)]
        incidence = [author.hypergraph_construct_KNN.construct_H_with_KNN(v.numpy(), [13], False) for v in features]
        prop = [author.constructHW_knn(v.numpy(), [13], False) for v in features]
        inputs = [features[0], features[2], *prop]
        modified = graph.clone()
        for src, dst in (("miRNA","disease"), ("disease","miRNA")):
            edge = modified[src, "associates", dst]
            i, j = edge.edge_index if src == "miRNA" else edge.edge_index.flip(0)
            keep = mat[i,j] > 0
            edge.edge_attr = mat[i[keep], j[keep]][:, None]
            edge.edge_index = edge.edge_index[:, keep]
        verify_graph(modified, mat)
        y, _, pos, neg = author.test_optimized(model, fold, *inputs, modified)
        return inputs, [np.asarray(h) for h in incidence], y.numpy(), pos.numpy(), neg.numpy()

    inputs, h0, y, orig, neg = compute(matrix)
    assert all(torch.equal(x, z) for x,z in zip(inputs, native, strict=True))
    src = archive_fold(number) if v20 else np.load(HERE / f"evidence/cpu-plan/v32-K_star-1234-cpu/fold_{number}.npz")
    with src as ref:
        for a, k in zip((ids, y, orig, neg), ("test_pos","truth_pos","score_pos","score_neg"), strict=True):
            np.testing.assert_array_equal(a, ref[k])
    if source_order:
        from check_v32_source_order_fit import GRAPH_OUT, labels
        original, source = labels()
        np.testing.assert_array_equal(matrix.numpy(), original)
        updated = torch.as_tensor(source, dtype=matrix.dtype)
        edited, incidence, check_y, full, full_neg = compute(updated)
        np.testing.assert_array_equal(check_y, y)
        def predict(values):
            _, _, pos, neg = author.test_optimized(model, fold, *values, graph)
            return pos.numpy(), neg.numpy()
        # Holding the rebuilt inputs fixed, directly check whether the two
        # association edge attributes affect either set of final scores.
        retained, retained_neg = predict(edited)
        np.testing.assert_array_equal(retained, full)
        np.testing.assert_array_equal(retained_neg, full_neg)
        arms = dict(original=orig, features=predict([*edited[:2], *native[2:]])[0],
                    propagation=predict([*native[:2], *edited[2:]])[0], both=full)
        test_positions = tuple(ids.T)
        test_only, outside_test = matrix.clone(), updated.clone()
        test_only[test_positions] = updated[test_positions]
        outside_test[test_positions] = matrix[test_positions]
        assert torch.equal((test_only != matrix) | (outside_test != matrix), updated != matrix)
        for name, partial in (("test_only", test_only), ("outside_test", outside_test)):
            _, _, partial_y, arms[name], _ = compute(partial)
            np.testing.assert_array_equal(partial_y, y)
        alt_y = source[tuple(ids.T)]
        rows = {}
        for arm, scores in arms.items():
            flips = scores[:, 1:].argmax(1) != orig[:, 1:].argmax(1)
            rows[arm] = dict(release=metrics(y, scores), source=metrics(alt_y, scores),
                             flips=int(flips.sum()), flips_unchanged_truth=int(flips[y == alt_y].sum()),
                             score_hash=digest(scores))
        GRAPH_OUT.mkdir(exist_ok=True)
        write_json(GRAPH_OUT / f"frozen{number}.json", dict(fold=number, arms=rows,
                   changed_test_cells=int((test_only != matrix).sum()),
                   changed_hyperedges=[int((a != b).any(0).sum()) for a,b in zip(h0, incidence, strict=True)],
                   edge_attribute_positive_and_negative_scores_equal=True))
        return
    if crossover:
        assert not v20 and number == 1
        shuffled = edit_matrix(matrix, ids, "B")
        _, _, by, ab, _ = compute(shuffled)
        np.testing.assert_array_equal(y, by)
        previous = json.loads((OUT / "v32-inference-1.json").read_bytes())
        assert metrics(y, ab) == previous["B-1234"]["metrics"]
        state = torch.load(CACHE / "resume-1-B.pt", weights_only=False, map_location="cpu")
        assert state["epoch"] == 650 and state["identity"][1] == digest(shuffled)
        graph_a = graph
        graph_b = state["graph"]
        edge_counts = {}
        assert graph_a.edge_types == graph_b.edge_types and graph_a.node_types == graph_b.node_types
        for name in graph_a.node_types:
            assert torch.equal(graph_a[name].x, graph_b[name].x)
        for relation in graph_a.edge_types:
            if relation[1] == "associates":
                assert torch.equal(graph_a[relation].edge_index, graph_b[relation].edge_index)
            else:
                assert relation[1] == "similar"
                left, right = (set(map(tuple,g[relation].edge_index.T.tolist())) for g in (graph_a, graph_b))
                edge_counts[relation[0]] = dict(A=len(left), B=len(right), common=len(left & right))
        graph = graph_b
        aba, abb = compute(matrix)[3], compute(shuffled)[3]
        model.load_state_dict(state["model"])
        verify_graph(graph, shuffled)
        _, _, plain_y, ba, _ = compute(matrix)
        _, _, perm_y, bb, bb_neg = compute(shuffled)
        np.testing.assert_array_equal(plain_y, y)
        np.testing.assert_array_equal(perm_y, y)
        with np.load(OUT / "fold1-B.npz") as ref:
            np.testing.assert_array_equal(ids, ref["test_ids"])
            np.testing.assert_array_equal(y, ref["test_y"])
            np.testing.assert_array_equal(bb, ref["test_scores"])
        meta = json.loads((OUT / "fold1-B.json").read_bytes())
        assert digest(bb_neg) == meta["arrays"]["score_neg"]["sha256"]
        fresh = []
        for seed in range(1235,1254):
            _, _, alt_y, alt, _ = compute(edit_matrix(matrix, ids, "B", seed))
            np.testing.assert_array_equal(alt_y, y)
            fresh.append(dict(seed=seed, metrics=metrics(y,alt)))
        graph = graph_a
        baa, bab = compute(matrix)[3], compute(shuffled)[3]
        write_crossover(ids.numpy(), y, {"AA":orig, "AB":ab, "BA":ba, "BB":bb}, fresh,
                        {"AAA":orig, "AAB":ab, "ABA":aba, "ABB":abb,
                         "BAA":baa, "BAB":bab, "BBA":ba, "BBB":bb}, edge_counts)
        return
    variants = [] if permutations_only else [("recode", 0)]
    if not v20:
        if not permutations_only:
            variants.append(("C", 0))
        variants += [("B", s) for s in range(1234, 1254)]
    result = {"A": metrics(y, orig)}
    if v20 and number == 1 and (OUT / "v20-fold1-recode.npz").exists():
        fit = fold[2][0]
        fit_fold = (*fold[:3], (fit, fold[3][1][:0]), *fold[4:])
        fit_y, _, fit_scores, _ = author.test_optimized(model, fit_fold, *native, graph)
        result["A_fit"] = metrics(fit_y, fit_scores)
        with np.load(OUT / "v20-fold1-recode.npz") as trained:
            for key, expected in (("test_ids", ids), ("test_y", y), ("fit_ids", fit), ("fit_y", fit_y)):
                np.testing.assert_array_equal(trained[key], expected)
            result["recode_trained"] = {"fit":metrics(fit_y,trained["fit_scores"]), "test":metrics(y,trained["test_scores"]),
                "changed":int(np.sum(orig[:,1:].argmax(1) != trained["test_scores"][:,1:].argmax(1)))}
    for variant, seed in variants:
        mat = recode(matrix) if variant == "recode" else edit_matrix(matrix, ids, variant, seed)
        if variant == "recode":
            assert torch.equal(matrix > 0, mat > 0)
        _, hs, alt_y, scores, _ = compute(mat)
        np.testing.assert_array_equal(alt_y, y)
        old, new = (s[:,1:].argmax(1) + 1 for s in (orig, scores))
        row = dict(metrics=metrics(y, scores), changed=int(np.sum(old != new)),
             gained=int(((old != y) & (new == y)).sum()), lost=int(((old == y) & (new != y)).sum()),
             changed_matrix_cells=int((mat != matrix).sum()),
             changed_hyperedges=[int(np.any(a != b, axis=0).sum()) for a,b in zip(h0, hs)],
             changed_memberships=[int(np.sum(a != b)) for a,b in zip(h0, hs)])
        if variant == "B":
            injected = mat[tuple(ids.T)].numpy()
            affected = (y != injected) & (old != new)
            row.update(changed_on_relabelled=int(affected.sum()), toward_injected=int((affected & (new == injected)).sum()),
                       away_from_injected=int((affected & (old == injected)).sum()))
        result[f"{variant}-{seed}"] = row
    # A display-only renaming keeps the archived source codes, graph and scores.
    np.testing.assert_array_equal(compute(matrix)[3], orig)
    write_json(OUT / f"{version}-{'permutations' if permutations_only else 'inference'}-{number}.json", result)

def write_crossover(ids, y, cells, fresh, factorial, edge_counts):
    tensor = np.load(HERE.parent / "v3.2_spld_paper/Y_multilabel.npy")
    labels = tensor[tuple(ids.T)]
    target = (labels.sum(1) == 1) & labels[:,SOURCE_TYPES.index("target")].astype(bool)
    col = RELEASE_TYPES.index("target")
    assert target.sum() == 389 and np.all(y[target] == col+1)
    result, choices = {}, {}
    for key, scores in cells.items():
        choices[key] = scores[:,1:].argmax(1)+1
        vec = scores[target,1:]
        assert np.all(np.delete(vec,col,axis=1) != vec[:,col,None])
        ranks = 1+(vec > vec[:,col,None]).sum(1)
        result[key] = dict(metrics=metrics(y,scores), single_target_ranks=np.bincount(ranks,minlength=6)[1:].tolist())
    paired = {}
    for left, right in (("AA","BB"),("AA","AB"),("BA","BB"),("AA","BA"),("AB","BB")):
        old,new = choices[left],choices[right]
        def changes(mask):
            changed = (old!=new) & mask
            gain = int((changed & (new==y)).sum())
            loss = int((changed & (old==y)).sum())
            return dict(changed=int(changed.sum()),gained=gain,lost=loss,wrong_to_wrong=int(changed.sum())-gain-loss)
        paired[f"{left}_to_{right}"] = dict(all_types=changes(y>0),single_target=changes(target))
    detailed = {}
    for code, scores in factorial.items():
        alternate = code[0] + ("B" if code[1] == "A" else "A") + code[2]
        pred = scores[:,1:].argmax(1)+1
        switched = pred != factorial[alternate][:,1:].argmax(1)+1
        detailed[code] = dict(metrics=metrics(y,scores), target_only_hits=int((pred[target]==col+1).sum()),
                              predictions_changed_by_graph_swap=int(switched.sum()))
    write_json(OUT / "v32-crossover-B.json", dict(cells=result, paired=paired, other_B_permutations=fresh,
               key_order=["weights","HGT_similarity_graph","association_input"], similarity_edges=edge_counts,
               factorial=detailed))


def summarize(number):
    from v32_runs import top1_five_types
    tensor = np.load(HERE.parent / "v3.2_spld_paper/Y_multilabel.npy")
    labels = tensor[..., [SOURCE_TYPES.index(kind) for kind in RELEASE_TYPES]]
    result = {}
    baseline = json.loads((OUT / f"fold{number}-A.json").read_bytes())
    with np.load(OUT / f"fold{number}-A.npz") as ref:
        for arm in ("A", "B", "C", "recode"):
            path = OUT / f"fold{number}-{arm}.npz"
            if not path.exists():
                continue
            meta = json.loads(path.with_suffix(".json").read_bytes())
            for key in ("initial_state", "torch_rng", "fold_inputs", "input_manifest", "optimizer_steps"):
                assert meta[key] == baseline[key]
            assert meta["optimizer_steps"] == 650
            with np.load(path) as data:
                for key, source in (("test_ids","test_pos"), ("test_scores","score_pos"), ("test_y","truth_pos")):
                    assert digest(data[key]) == meta["arrays"][source]["sha256"]
                assert digest(data["fit_ids"]) == meta["fold_inputs"][2][0]
                row = {}
                for subset in ("fit", "test"):
                    ids, y, scores = (data[f"{subset}_{k}"] for k in ("ids", "y", "scores"))
                    for k in ("ids", "y"):
                        np.testing.assert_array_equal(data[f"{subset}_{k}"], ref[f"{subset}_{k}"])
                    yy = labels[tuple(ids.T)]
                    target = (yy * np.arange(1,6)).max(axis=1)
                    np.testing.assert_array_equal(target, y)
                    for name, mask in (("all", y > 0), ("single", yy.sum(1) == 1), ("multi", yy.sum(1) > 1)):
                        m = metrics(y[mask], scores[mask])
                        expected = top1_five_types(y[mask], scores[mask])
                        np.testing.assert_allclose([m[k] for k in ("precision","recall","f1")], list(expected.values()), atol=1e-14, rtol=0)
                        row[f"{subset}_{name}"] = m
                    shared = (np.array(row[f"{subset}_single"]["support"]) > 0) & (np.array(row[f"{subset}_multi"]["support"]) > 0)
                    row[f"{subset}_shared_classes"] = (np.flatnonzero(shared) + 1).tolist()
                    for name in ("single", "multi"):
                        m = row[f"{subset}_{name}"]
                        m["recall_shared_classes"] = float(np.mean(np.array(m["tp"])[shared] / np.array(m["support"])[shared]))
                    old = ref[f"{subset}_scores"][:,1:].argmax(1)+1
                    new = scores[:,1:].argmax(1)+1
                    row[f"{subset}_vs_A"] = dict(changed=int((old!=new).sum()),
                        gained=int(((old!=y)&(new==y)).sum()), lost=int(((old==y)&(new!=y)).sum()))
                result[arm] = row
    write_json(OUT / f"v32-fit-test-{number}.json", result)

def score_intermediate():
    """Score the last saved A epoch without advancing training or touching the live checkpoint."""
    from probe_type_graph import checkpoint_trainer
    from replay_v32_locked_fold import run
    class Scored(Exception):
        pass
    def observe(train, model, fold, opt, args):
        import main_experiments_hetero1 as author
        replay, start = checkpoint_trainer(train, CACHE / "resume-1-A.pt", model, opt, fold[4])
        assert 0 < start < 650
        args.epoch = start
        test = author.test_optimized
        captured = {}
        def evaluate(model, data, *inputs):
            for name, ids in (("fit", data[2][0]), ("test", data[3][0])):
                read = (*data[:3], (ids,data[3][1][:0]), *data[4:])
                y, _, scores, _ = test(model, read, *inputs)
                captured[name] = metrics(y, scores)
            raise Scored
        replay.__globals__["test_optimized"] = evaluate
        try:
            replay(model, fold, opt, args)
        except Scored:
            write_json(OUT / f"v32-intermediate-A-{start}.json", dict(epoch=start, **captured))
            raise
    with TemporaryDirectory(prefix="dhg-intermediate-") as tmp:
        try:
            run("K_star", Path(tmp), train_fold=observe)
        except Scored:
            return
    raise AssertionError("No intermediate checkpoint evaluated")

def constant_type_loss():
    """Exact best common decoder output for the port's weighted, smoothed CE on fold 1."""
    sys.path.insert(0, str(HERE / "v32_release"))
    import main_experiments_hetero1 as author
    crit = author.SimplifiedMultiTypeAssociationLoss(SimpleNamespace(alpha=.5))
    observed = json.loads((OUT / "v32-intermediate-A-50.json").read_bytes())
    counts = np.asarray(observed["fit"]["support"])
    w = crit.class_weights.detach().numpy().astype(float)
    result = {}
    for smoothing in (crit.label_smoothing, 0.):
        crit.label_smoothing = smoothing
        mass = w * ((1-smoothing)*counts + smoothing*counts.sum()/len(w))
        # The outer softmax minimizes CE at mass / sum(mass).
        # Its input is itself a probability vector whose sum must equal one.
        q = mass/mass.sum()
        p = np.log(q) - np.log(q).mean() + 1/len(q)
        assert p.min() > 0 and abs(p.sum()-1) < 1e-12
        z = torch.tensor(np.log(p), dtype=torch.float32, requires_grad=True)
        y = torch.from_numpy(np.repeat(np.arange(1,6), counts))
        ids = torch.stack((torch.arange(len(y)),torch.zeros_like(y)), 1)
        loss = crit._compute_type_loss(ids, z.softmax(0).expand(len(y),1,-1), y[:,None])
        loss.backward()
        assert z.grad.abs().max().item() < 2e-7
        result[str(smoothing)] = dict(optimal_constant=p.tolist(),effective_target=q.tolist(),
              constant_argmax=RELEASE_TYPES[p.argmax()], type_loss=loss.item(),
              max_abs_gradient=z.grad.abs().max().item())
    write_json(OUT / "v32-constant-loss-fold1.json",
               dict(support=counts.tolist(), weights=w.tolist(), channels=RELEASE_TYPES, conditions=result))

def fit_gradients():
    """Type-loss gradient with respect to the temperature-scaled logits on actual fit IDs."""
    sys.path.insert(0, str(HERE / "v32_release"))
    import main_experiments_hetero1 as author
    crit = author.SimplifiedMultiTypeAssociationLoss(SimpleNamespace(alpha=.5))
    with np.load(OUT / "fold1-A.npz") as f:
        p = torch.tensor(f["fit_scores"][:,1:])
        y = torch.tensor(f["fit_y"], dtype=torch.long)
    assert p.min() > 0 and torch.allclose(p.sum(1), torch.ones(len(y)), atol=1e-6)
    # log(p) and the original scaled logits differ by one constant per row.
    z = p.log().requires_grad_()
    ids = torch.stack((torch.arange(len(y)),torch.zeros_like(y)), 1)
    val = crit._compute_type_loss(ids, z.softmax(1)[:, None], y[:, None])
    val.backward()
    weighted = torch.nn.functional.one_hot(y-1,5).double() * (1-crit.label_smoothing) + crit.label_smoothing/5
    weighted *= crit.class_weights.double()
    pr = p.double()
    g = pr.softmax(1)*weighted.sum(1,keepdim=True) - weighted
    analytic = pr*(g-(g*pr).sum(1,keepdim=True)) / crit.class_weights.double()[y-1].sum()
    torch.testing.assert_close(analytic, z.grad.double(), rtol=1e-4, atol=2e-10)
    correct = p.argmax(1)+1 == y
    norm = z.grad.norm(dim=1)
    rows = {}
    for k, name in enumerate(RELEASE_TYPES,1):
        mask = y == k
        incorrect = mask & ~correct
        rows[name] = dict(support=int(mask.sum()), correct=int((mask & correct).sum()),
                          mean_probability_true=float(p[mask,k-1].mean()),
                          mean_logit_gradient_norm=float(norm[mask].mean()),
                          fraction_summed_row_norms=float(norm[mask].sum()/norm.sum()),
                          wrong_grad_reduces_own_logit=int((z.grad[incorrect,k-1] > 0).sum()),
                          wrong_grad_increases_own_logit=int((z.grad[incorrect,k-1] < 0).sum()))
    write_json(OUT / "v32-final-fit-gradients.json", dict(type_loss=val.item(), per_class=rows,
               analytic_max_abs=float((analytic-z.grad.double()).abs().max())))

def confirmation():
    folds = []
    ids = set()
    for fold in range(1,6):
        source = "inference" if fold == 1 else "permutations"
        record = json.loads((OUT / f"v32-{source}-{fold}.json").read_bytes())
        m = json.loads((OUT / f"v32-fit-test-{fold}.json").read_bytes())["A"]
        with np.load(OUT / f"fold{fold}-A.npz") as arrays:
            these = set(map(tuple, arrays["test_ids"].tolist()))
            assert len(these) == 1571 and these.isdisjoint(ids)
            ids.update(these)
        ref = record["A"]
        assert ref == m["test_all"]
        trials = [record[f"B-{s}"] for s in range(1234,1254)]
        for trial in trials:
            cm = np.asarray(trial["metrics"]["confusion"])
            np.testing.assert_array_equal(cm.sum(1), ref["support"])
            np.testing.assert_allclose(np.mean(cm.diagonal()/cm.sum(1)), trial["metrics"]["recall"], rtol=0, atol=1e-14)
            assert sum(ref["tp"]) + trial["gained"] - trial["lost"] == np.trace(cm)
        row = {}
        for k in ("precision","recall","f1"):
            values = np.array([r["metrics"][k] for r in trials])
            row[k] = dict(original=ref[k], mean_permuted=float(values.mean()),
                          delta=float(ref[k]-values.mean()), lower=int(np.sum(values < ref[k])))
        row["mean_changed"] = float(np.mean([r["changed"] for r in trials]))
        row["fit_recall"] = m["fit_all"]["recall"]
        folds.append(row)
    deltas = [row["recall"]["delta"] for row in folds[1:]]
    write_json(OUT / "confirmation.json", dict(folds=folds, distinct_test_ids=len(ids),
              mean_delta_held_folds=float(np.mean(deltas)), all_four_positive=all(d>0 for d in deltas)))
    def vi(x):
        return f"{x:.5f}".replace(".", ",")
    pilot = json.loads((OUT / "v32-fit-test-1.json").read_bytes())
    assert set(pilot) == {"A", "B", "C", "recode"}
    rows = ["# K* · HMDD v3.2 · Đầu vào đồ thị và dự đoán loại liên kết", "",
            "Fold 1 gồm 6.284 cặp fit và 1.571 cặp test. Các nhánh dùng cùng nhãn scalar, khởi tạo, ID và 650 bước. P là tỷ lệ trúng loại, R là macro-recall và F1 là điều hòa hai số đó.", "",
            "| Đầu vào từ đầu huấn luyện | R fit | P test | R test | F1 test | Cặp test đổi dự đoán so với gốc |",
            "|---|---:|---:|---:|---:|---:|"]
    names = dict(A="Mã gốc", B="Hoán vị mã test", C="Che cặp test", recode="Đổi thứ tự mã đồ thị theo SPLD")
    for name, label in names.items():
        x = pilot[name]
        nums = [x["fit_all"]["recall"]] + [x["test_all"][k] for k in ("precision","recall","f1")]
        rows.append("| " + " | ".join([label,*map(vi, nums),str(x["test_vs_A"]["changed"])]) + " |")
    rows += ["", "Dùng lại checkpoint gốc trong từng fold. So sánh A với 20 hoán vị cùng trọng số, cùng vị trí các cặp test và cùng support. Mỗi fold có 1.571 cặp test riêng. Các fold 2–5 dùng để xác nhận chiều tác động.", "",
             "| Fold | R fit gốc | R test gốc | R test trung bình sau hoán vị | R gốc trừ R hoán vị | Lượt có R thấp hơn gốc |",
             "|---|---:|---:|---:|---:|---:|"]
    for i, row in enumerate(folds, 1):
        r = row["recall"]
        nums = [row["fit_recall"],r["original"],r["mean_permuted"],r["delta"]]
        rows.append("| " + " | ".join([str(i),*map(vi,nums),str(r["lower"])+" / 20"]) + " |")
    rows += ["", f"Độ giảm macro-recall trung bình trên bốn fold xác nhận là {vi(np.mean(deltas))}. Số fold có độ giảm dương là {sum(d>0 for d in deltas)}/4. Quy tắc đã khóa yêu cầu cả bốn hiệu dương.",
             "", "Bảng 3 công bố macro-recall 0,9421. Đây là phép kiểm trên bản port năm loại, một seed và các fold đã khôi phục. Dữ liệu của lượt công bố vẫn chưa xác định.",
             "", "[Giao thức](confirmation.md) · [Số liệu xác nhận](confirmation.json) · [Ma trận nhầm lẫn pilot](v32-fit-test-1.json)"]
    (OUT / "KET_QUA.md").write_text("\n".join(rows)+"\n", encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("v20", "v32", "permutations", "crossover", "summary", "intermediate", "constant", "gradients", "confirmation", "source-order"))
    p.add_argument("--fold", type=int, default=1)
    args = p.parse_args()
    if args.action == "intermediate":
        score_intermediate()
    elif args.action == "constant":
        constant_type_loss()
    elif args.action == "gradients":
        fit_gradients()
    elif args.action == "confirmation":
        confirmation()
    elif args.action == "summary":
        summarize(args.fold)
    else:
        torch.set_num_threads(2)
        torch.set_num_interop_threads(1)
        inference("v32" if args.action in ("permutations","crossover","source-order") else args.action, args.fold,
                  permutations_only=args.action == "permutations", crossover=args.action == "crossover",
                  source_order=args.action == "source-order")
