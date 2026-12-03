"""Verify the matched second fold and evaluate Eq. 33–34 on fixed tensors."""
import run_loss_cv as cv
from run_loss_cv import OUT, runner, np, torch, read_json, write_json
from types import SimpleNamespace
import argparse


def paired(arm, control="release"):
    rows = []
    calls = []
    for name in (control,arm):
        record = read_json(OUT/name/"fold2.json")
        with np.load(OUT/name/"fold2.npz") as z:
            if calls:
                np.testing.assert_array_equal(ids,z["ids"])
                np.testing.assert_array_equal(y,z["truth"])
            ids,y=z["ids"],z["truth"]
            p=z["scores"][:,1:].argmax(1)+1
            calls.append(p)
            cm=np.array(record["confusion"])
            rows.append(dict(calls=cm.sum(0).tolist(),tp=cm.diagonal().tolist(),support=cm.sum(1).tolist(),
                             recall=(cm.diagonal()/cm.sum(1)).tolist(),metrics=record["metrics"]))
    old,new=calls
    return dict(n=len(ids),arms=rows,gained=int(((old!=y)&(new==y)).sum()),
                lost=int(((old==y)&(new!=y)).sum()),changed=int((old!=new).sum()))


def equation_audit():
    """Retrospective sensitivity on archived test probabilities with fit-derived counts."""
    path=runner.HERE.parent/"v3.2_spld_paper/Y_multilabel.npy"
    assert runner.sha(path)==read_json(runner.DATA/"manifest.json")["data"]["source_sha256"][path.name]
    full=np.load(path)[...,[2,1,3,0]].astype(bool)
    scalar=np.where(full,np.arange(1,5),0).max(2)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        split=runner.prepareData.OptimizedDataPreprocessor(tmp).preprocess_indices(scalar.astype("float32"),5)["cv_data"][1]
    fit=tuple(split["train"][0].numpy().T)
    test=tuple(split["test"][0].numpy().T)
    loss=runner.author.SimplifiedMultiTypeAssociationLoss(SimpleNamespace(alpha=.5))
    w0=loss.class_weights.detach().numpy()
    rows=[]
    with np.load(OUT/"logits/fold2.npz") as z:
        np.testing.assert_array_equal(z["ids"].T,np.array(test))
        # Use a float64 numeric floor only if archived probabilities underflowed.
        p=z["scores"][:,1:].astype(float)
    assert p.min()>0
    for label in ("scalar","multi"):
        truth=(np.eye(4)[np.maximum(scalar-1,0)] if label=="scalar" else full)
        counts=truth[fit].sum(0)
        wfit=(1-.99999)/(-np.expm1(counts*np.log(.99999)))
        for source,w in (("release",w0),("fit",4*wfit/wfit.sum())):
            for smooth in (0.,.1):
                y=truth[test]
                # Preserve total positive label mass per pair when smoothing.
                mass=w*((1-smooth)*y+smooth*y.sum(1,keepdims=True)/4)
                val=float(-(mass*np.log(p)).sum())
                logits=torch.tensor(np.log(p),requires_grad=True)
                direct=-(torch.tensor(mass)*logits.log_softmax(1)).sum()
                grad,=torch.autograd.grad(direct,logits)
                prob=p/p.sum(1,keepdims=True)
                np.testing.assert_allclose(grad.numpy(),mass.sum(1,keepdims=True)*prob-mass,atol=1e-11)
                np.testing.assert_allclose(direct.item(),val,rtol=3e-7)
                rows.append(dict(label=label,weights=source,smoothing=smooth,fit_counts=counts.tolist(),
                                 weight_vector=w.tolist(),loss_sum=val,loss_per_positive_mass=val/mass.sum(),
                                 grad_norm_per_positive_mass=grad.norm().item()/mass.sum()))
    return rows


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--needs-matched",action="store_true")
    opt=parser.parse_args()
    control=read_json(OUT/"release/fold2.json")["first"]
    sequential=read_json(OUT/"logits/fold2.json")["first"]
    same=control==sequential
    if opt.needs_matched:
        print("no" if same else "yes")
        return
    arm="logits" if same else "matched"
    assert read_json(OUT/arm/"fold2.json")["first"]==control
    cv_result=read_json(OUT/"logits/completion.json")
    with np.load(OUT/"logits/fold1.npz") as a,np.load(OUT/"logits/fold2.npz") as b:
        assert len(np.unique(np.vstack((a["ids"],b["ids"])),axis=0))==2282
    result=paired(arm)
    detail=dict(matched_arm=arm,initial_inputs_match_in_sequential_run=same,
                sequential_fold2=paired("logits"),matched_fold2=result,cv=cv_result)
    if cv_result["excluded"]:
        detail["eq33_34"]=equation_audit()
    write_json(OUT/"verified.json",detail)
    old,new=result["arms"]
    upper=cv_result["bounds"]["top1_recall"][1]
    report=[
        "# Bảng 3 HMDD v3.2 · Đối chiếu fold 2",
        f"Đã kiểm từng ID cho {result['n']} cặp. Nhánh ghép cùng khởi tạo và RNG là `{arm}`. "
        f"Macro-recall release {old['metrics']['top1_recall']:.5f}, logits {new['metrics']['top1_recall']:.5f}. "
        f"Số dự đoán target chuyển từ {old['calls'][2]} sang {new['calls'][2]}. "
        f"Có {result['gained']} cặp chuyển sai thành đúng và {result['lost']} cặp chuyển đúng thành sai.",
        f"CV logits tuần tự hoàn thành {cv_result['folds']}/5 fold. Cận trên macro-recall {upper:.6f}. "
        f"Trạng thái loại cấu hình theo khoảng P/R/F1: {cv_result['excluded']}. "
        "Ma trận graph vẫn chứa nhãn test theo release. Giao thức lần công bố chưa xác định.",
        "[Kết quả từng loại, khoảng P/R/F1 và kiểm công thức nếu dừng bởi cận](verified.json) · [Giao thức](protocol.md)"
    ]
    report.append("Các dòng `eq33_34` trong verified.json dùng điểm test cuối fold và số đếm fit. "
                  "Phép kiểm riêng trước cập nhật AdamW dùng logits và nhãn của 4.564 cặp fit. "
                  "[Đối chiếu trên tập fit](fit-equations.json)")
    (OUT/"README.md").write_text("\n\n".join(report)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
