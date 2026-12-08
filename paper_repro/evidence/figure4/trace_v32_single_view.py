"""Trace paths from the second similarity source in the R4 single-view ablation."""
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from threadpoolctl import threadpool_limits

OUT = Path(__file__).resolve().parent
R4 = OUT.parents[2] / "faithful_repro"
sys.path.insert(0, str(R4/"code"))
import faithful_r4 as r4


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def run(data, shuffled, fold, args, change_edges, change_targets, zero_branch):
    first_edges = shuffled if change_edges else data
    train_data = shuffled if change_targets else data
    original_edges, original_forward = r4.edges, r4.DHGCMDA.forward
    scores, states, graphs = {}, {}, []
    completed = 0
    pairs = fold["test"]

    def edges(assoc, mir, dis, threshold):
        if not graphs:
            mir, dis = (torch.as_tensor(first_edges[k]) for k in ("sim_m2","sim_d2"))
        result = original_edges(assoc, mir, dis, threshold)
        graphs.append({t[0]: np.ravel_multi_index(result[t].numpy(), (n,n))
                       for t,n in zip(r4.META[1][2:], assoc.shape)})
        return result

    def forward(model, x, g, ei):
        nonlocal completed
        if zero_branch:
            x, g = x.copy(), g.copy()
            for key in ("m2","d2"):
                x[key],g[key] = torch.zeros_like(x[key]),torch.zeros_like(g[key])
        training = model.training
        if completed in (0,1,5,6):
            before = torch.get_rng_state()
            model.eval()
            with torch.no_grad():
                outputs = original_forward(model, x, g, ei)
                scores[completed] = outputs[1][pairs[:,0],pairs[:,1]].numpy().copy()
            states[completed] = digest(b"".join(v.detach().numpy().tobytes()
                                                for v in model.state_dict().values()))
            model.train(training)
            assert torch.equal(before, torch.get_rng_state())
            if not training:
                return outputs
            del outputs
        result = original_forward(model, x, g, ei)
        completed += 1
        return result

    r4.seed_all(args.seed)
    with patch.object(r4, "edges", edges), patch.object(r4.DHGCMDA, "forward", forward):
        final = r4.run_fold(train_data, fold, args, torch.device("cpu"), lambda _: None)
    assert len(graphs)==2 and completed==6 and set(scores)=={0,1,5,6}
    truth = data["Y"][tuple(pairs.T)]
    check = r4.top1(truth, scores[6])
    assert check["pred_hist"] == final["pred_hist"] and check["top1_f1"] == final["top1_f1"]
    return scores, states, graphs


def main():
    source = R4/"code/faithful_r4.py"
    bundle = R4/"data/v3.2_ref_MDAv3.2-3.npz"
    log = R4/"results_r4/v3.2_ref_MDAv3.2-3_type_none_s1234.json"
    config = json.loads(log.read_bytes())["args"]
    args = SimpleNamespace(**{**config,"ablation":"no_dv","epochs":6})
    with np.load(bundle,allow_pickle=True) as z:
        data = {k:z[k] for k in z.files}
    rng = np.random.default_rng(2025)
    shuffled = data.copy()
    for key in ("sim_m2","sim_d2"):
        m = data[key]
        order = rng.permutation(len(m))
        shuffled[key] = m[np.ix_(order,order)]
        assert np.array_equal(np.sort(m,axis=None),np.sort(shuffled[key],axis=None))
    fold = r4.make_splits(data["Y"],args,np.random.default_rng(args.seed))[0]
    test = fold["test"]
    truth = data["Y"][tuple(test.T)]
    assert (len(fold["train"]),len(fold["val"]),len(test))==(6289,699,1747)
    assert not set(map(tuple,test)).intersection(map(tuple,fold["train"]))
    assert not set(map(tuple,test)).intersection(map(tuple,fold["val"]))
    torch.set_num_threads(1)
    report = {"source_sha256":digest(source.read_bytes()),"data_sha256":digest(bundle.read_bytes()),
              "configuration_source_sha256":digest(log.read_bytes()),"seed":args.seed,
              "shuffle_seed":2025,"fold":0,"steps":6,"test_count":len(test),
              "test_ids_sha256":digest(test.tobytes()),"arms":{}}
    arms = {"original":(False,False,False), "unused_inputs_zero":(False,False,True),
            "edges_only":(True,False,False), "targets_only":(False,True,False),
            "edges_and_targets":(True,True,False)}
    for name, flags in arms.items():
        scores, states, graphs = run(data, shuffled, fold, args, *flags)
        if name=="original":
            reference, base_states, base_graphs = scores, states, graphs
        assert states[0]==base_states[0]
        summary = {}
        for step, pred in scores.items():
            assert np.isfinite(pred).all()
            baseline = reference[step]
            metrics = r4.top1(truth,pred)
            summary[step] = {"weight_sha256":states[step], "type_scores_sha256":digest(pred.tobytes()),
                             "max_abs_score_change":float(np.max(abs(pred-baseline))),
                             "top1_changes":int((pred.argmax(1)!=baseline.argmax(1)).sum()),
                             "prf":[metrics[k] for k in ("top1_precision","top1_recall","top1_f1")]}
        graph_changes = [{k:{"count":len(v),"removed":int(len(np.setdiff1d(b[k],v))),
                             "added":int(len(np.setdiff1d(v,b[k])))}
                          for k,v in g.items()} for g,b in zip(graphs,base_graphs)]
        report["arms"][name] = {"steps":summary,"similarity_edges_initial_and_refresh":graph_changes}
        if name=="unused_inputs_zero":
            assert states==base_states and all(np.array_equal(scores[i],reference[i]) for i in scores)
        if name=="targets_only":
            assert np.array_equal(scores[0],reference[0]) and states[1]!=base_states[1]
        if name=="edges_only":
            assert not np.array_equal(scores[0],reference[0])
        print(name, [s["top1_changes"] for s in summary.values()], flush=True)
    (OUT/"v32-single-view.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
