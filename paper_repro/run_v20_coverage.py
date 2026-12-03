"""Run the pinned C1 entrypoint with all typed v2.0 pairs in five nested test folds."""
import argparse
import os
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from run_loss_cv import checkpoint, restore, runner, np, torch
from research_score import BUNDLE, HISTORY, digest, harmonic, read_json, write_json

OUT = runner.HERE / "evidence/table3-v20-coverage"
C1 = HISTORY / "c1-cpu"
METRICS = ("precision", "recall", "f1")
TARGET = np.array([.5842, .6341, .5970])


def lock_split(data, prepare):
    manifest = read_json(BUNDLE / "manifest.json")["files"]
    matrix = data["md_p"].numpy()
    known = set(map(tuple, np.argwhere(matrix > 0)))
    originals, tests = [], []
    for i, fold in enumerate(data["md"], 1):
        path = C1 / f"fold_{i}.npz"
        assert digest(path) == manifest[path.relative_to(runner.HERE.parent).as_posix()]
        with np.load(path) as old:
            for j, name in enumerate(("test_pos", "test_neg")):
                np.testing.assert_array_equal(old[name], fold["test"][j].numpy())
            ids = old["test_pos"]
            np.testing.assert_array_equal(old["truth_pos"], matrix[tuple(ids.T)])
            originals.append(old["score_pos"][:, 1:].argmax(1) + 1)
            tests.append(ids)
    prior = set(map(tuple, np.vstack(tests)))
    assert len(known) == 1498 and len(prior) == 1340 and prior <= known
    missing = np.array(sorted(known - prior))
    extra = np.array_split(np.random.default_rng(1234).permutation(missing), 5)
    arrays = {}
    for i, fold in enumerate(data["md"]):
        test = np.vstack((tests[i], extra[i]))
        fit = np.vstack([fold["train"][0].numpy()] + [v for j, v in enumerate(extra) if j != i])
        assert set(map(tuple, fit)) == known - set(map(tuple, test))
        assert len(fit) + len(test) == 1498 and len(test) == (300 if i < 3 else 299)
        for name, ids in (("test", test), ("train", fit)):
            arrays[f"{name}{i+1}"] = ids
            fold[name][0] = torch.from_numpy(ids)
    dest = OUT / "split.npz"
    if prepare and not dest.exists():
        tmp = dest.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, **arrays)
        tmp.replace(dest)
    with np.load(dest) as archive:
        assert set(archive.files) == set(arrays)
        for k, value in arrays.items():
            np.testing.assert_array_equal(archive[k], value)
    return originals


def scores(truth, calls):
    cm = np.zeros((4, 4), dtype=int)
    np.add.at(cm, (truth.astype(int)-1, calls-1), 1)
    n = cm.sum(1)
    p = float(cm.trace() / len(truth))
    r = float((cm.diagonal()[n > 0] / n[n > 0]).mean())
    return dict(n=len(truth), hits=int(cm.trace()), confusion=cm.tolist(), prf=[p, r, harmonic(p, r)])


def write_report(rows, old_native):
    avg = np.mean([row["all"]["prf"] for row in rows], axis=0)
    base = np.array([old_native["top1_"+k] for k in METRICS])
    groups = {k: sum(row[k] for row in rows) for k in ("gained", "lost", "changed")}
    old_hits = sum(row["old_before"]["hits"] for row in rows)
    shared_hits = sum(row["old_after"]["hits"] for row in rows)
    added_hits = sum(row["added"]["hits"] for row in rows)
    assert shared_hits == old_hits + groups["gained"] - groups["lost"] and old_hits == 682
    old_mean = np.mean([row["old_before"]["prf"] for row in rows], axis=0)
    np.testing.assert_allclose(old_mean, base, atol=1e-12, rtol=0)
    diff = avg - TARGET
    within = (np.abs(diff) <= .1).tolist()
    rounded = [format(v, ".4f") == format(t, ".4f") for v, t in zip(avg, TARGET)]
    result = dict(release=read_json(runner.HERE/"release_manifest.json")["commit"],
                  split_sha256=digest(OUT/"split.npz"), old_mean_prf=base.tolist(),
                  mean_prf=avg.tolist(), paper=TARGET.tolist(), delta_to_paper=diff.tolist(),
                  matches_printed=rounded, within_point_one=within, paired=groups,
                  shared_hits=shared_hits, added_hits=added_hits, folds=rows)
    dest = OUT/"result.json"
    if dest.exists():
        assert result == read_json(dest)
    else:
        write_json(OUT/"result.tmp", result)
        (OUT/"result.tmp").replace(dest)
    def fmt(seq):
        return " / ".join(f"{v:.5f}".replace(".", ",") for v in seq)
    lines = ["# Bảng 3 HMDD v2.0 · C1 đủ 1.498 cặp", "",
             f"P/R/F1 trung bình đều năm fold là **{fmt(avg)}**. C1 cũ đạt {fmt(base)}, bài công bố {fmt(TARGET)}.",
             f"Trên 1.340 ID cũ, số đúng đổi từ {old_hits} thành {shared_hits}. Có {groups['gained']} cặp sai thành đúng, "
             f"{groups['lost']} cặp đúng thành sai. Trên 158 ID bổ sung mô hình đoán đúng {added_hits} cặp.", "",
             "| Fold | Cặp test | P | Macro-R | F1 | Đúng trên 268 ID cũ | Đúng trên ID bổ sung |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for i, row in enumerate(rows, 1):
        p, r, f = row["all"]["prf"]
        lines.append(f"| {i} | {row['all']['n']} | {p:.5f} | {r:.5f} | {f:.5f} | {row['old_after']['hits']} | {row['added']['hits']}/{row['added']['n']} |")
    shared = np.mean([row["old_after"]["prf"] for row in rows], axis=0)
    added = np.mean([row["added"]["prf"] for row in rows], axis=0)
    # Exact fold-wise decomposition of the mean accuracy change.
    composition = np.mean([row["added"]["n"] / row["all"]["n"]
                           * (row["added"]["prf"][0] - row["old_after"]["prf"][0]) for row in rows])
    np.testing.assert_allclose(avg[0]-base[0], shared[0]-base[0]+composition, atol=1e-14, rtol=0)
    closer = [k for k, change, old in zip(METRICS, diff, base-TARGET) if abs(change) < abs(old)]
    def flags(values):
        return " / ".join("có" if yes else "không" for yes in values)
    lines.extend(["", "## Đối chiếu trước quyết định v3.2", "",
                  f"Trên riêng các ID cũ, P/R/F1 trước và sau là {fmt(base)} và {fmt(shared)}. "
                  f"Trên riêng các ID bổ sung đạt {fmt(added)}. Mỗi bộ số lấy trung bình đều năm fold, "
                  "recall của nhóm chỉ xét những lớp có mặt trong nhóm ở fold đó.",
                  f"Chênh P chung {fmt([avg[0]-base[0]])} bằng thay đổi trên các ID cũ "
                  f"{fmt([shared[0]-base[0]])} cộng phần thay đổi do đưa nhóm mới vào trung bình {fmt([composition])}.",
                  f"Chênh P/R/F1 so với Bảng 3 là {fmt(diff)}. Khớp bốn chữ số: {flags(rounded)}. "
                  f"Trong dung sai 0,1: {flags(within)}. Số chỉ số tiến gần số công bố hơn C1 cũ: {len(closer)}/3 "
                  f"({', '.join(closer) if closer else 'không có'}).",
                  "Kết quả trên các ID cũ bao gồm cả thay đổi số mẫu fit, mẫu âm được lấy theo tỷ lệ và quỹ đạo tối ưu. "
                  "Việc chấm thêm ID mới cũng thay đổi thành phần test. Một seed v2.0 chưa đủ để suy ra độ lớn hiệu ứng ở v3.2.",
                  "Đồ thị chứa nhãn test theo mã phát hành. Fold được xây từ C1 cũ và các cặp bổ sung. "
                  "Phép đối chiếu chưa xác định được scorer hoặc fold của lần công bố.",
                  "", "[Giao thức](protocol.md) · [Điểm từng nhóm, số đếm và ma trận nhầm lẫn](result.json) · [Quyết định sau review](decision.md)"])
    (OUT/"README.md").write_text("\n".join(lines)+"\n", encoding="utf-8")


def execute(mode):
    author = runner.author
    cfg = read_json(C1 / "config.json")
    args = SimpleNamespace(**cfg["args"])
    args.data_path = str(runner.RELEASE)
    assert (args.epoch, args.n_head, args.seed, args.device) == (650, 8, 1234, "cpu")
    assert author.TORCH_GEOMETRIC_AVAILABLE and author.device.type == "cpu"
    manifest = read_json(runner.HERE/"release_manifest.json")
    assert manifest["commit"] == cfg["release"]
    for entry in manifest["files"]:
        assert runner.sha(runner.RELEASE/entry["path"]) == entry["sha256"]
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    data = author.prepare_data(args)
    old_calls = lock_split(data, mode == "prepare")
    if mode == "prepare":
        print("Verified 1498 IDs, 1340 original and 158 extra, all five fit complements and original test pools.")
        return
    train, evaluate = author.train_epoch_optimized, author.evaluate_optimized_with_comprehensive_metrics
    rows = []

    def capture(model, batch, opt, arguments):
        i = len(rows) + 1
        mark = OUT / f"fold{i}.json"
        path = OUT / f"fold{i}.npz"
        if mark.exists():
            record = read_json(mark)
            assert digest(path) == record["scores_sha256"]
            with np.load(path) as z:
                np.testing.assert_array_equal(z["ids"], batch[3][0].numpy())
                return tuple(torch.from_numpy(z[k]) for k in ("truth", "truth_neg", "scores", "score_neg"))
        if mode == "verify":
            raise ValueError(f"Missing verified fold {i}")
        predictions, steps = runner.train_full_fold(train, model, batch, opt, arguments)
        a, b, c, d = [t.detach().cpu().numpy() for t in predictions]
        ids, negatives = [t.numpy() for t in batch[3]]
        np.testing.assert_array_equal(a, batch[4].numpy()[tuple(ids.T)])
        np.testing.assert_array_equal(b, batch[4].numpy()[tuple(negatives.T)])
        assert c.shape == (len(ids), 5) and d.shape == (len(negatives), 5)
        assert np.isfinite(c).all() and np.isfinite(d).all()
        tmp = path.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, ids=ids, truth=a, truth_neg=b, scores=c, score_neg=d, steps=steps)
        tmp.replace(path)
        return predictions

    def gate(*pred):
        i = len(rows) + 1
        native = evaluate(*pred)
        marker = OUT / f"fold{i}.json"
        rng = OUT / f"rng{i}.npz"
        path = OUT / f"fold{i}.npz"
        with np.load(path) as z:
            assert int(z["steps"]) == 650
            ids, truth, prob = z["ids"], z["truth"], z["scores"]
            np.testing.assert_array_equal(ids, data["md"][i-1]["test"][0].numpy())
            np.testing.assert_array_equal(truth, data["md_p"].numpy()[tuple(ids.T)])
            assert np.isfinite(prob).all() and prob.shape == (len(truth), 5)
            np.testing.assert_allclose(prob[:, 1:].sum(1), 1, atol=3e-7, rtol=0)
            calls = prob[:, 1:].argmax(1) + 1
        old = old_calls[i-1]
        y, new = truth[:len(old)], calls[:len(old)]
        row = dict(all=scores(truth, calls), old_before=scores(y, old), old_after=scores(y, new),
                   added=scores(truth[len(old):], calls[len(old):]),
                   gained=int(np.sum((old!=y)&(new==y))), lost=int(np.sum((old==y)&(new!=y))),
                   changed=int(np.sum(old!=new)), scores_sha256=digest(path))
        np.testing.assert_allclose([native[2]["top1_"+k] for k in METRICS], row["all"]["prf"], atol=1e-12, rtol=0)
        if marker.exists():
            row["rng_sha256"] = digest(rng)
            assert row == read_json(marker)
            restore(rng)
        else:
            checkpoint(rng)
            row["rng_sha256"] = digest(rng)
            write_json(marker.with_suffix(".tmp"), row)
            marker.with_suffix(".tmp").replace(marker)
        rows.append(row)
        print(f"Verified coverage fold {i}: {len(truth)} pairs, 650 steps.", flush=True)
        return native

    with patch.object(author, "prepare_data", return_value=data), patch.object(author, "train_epoch_optimized", capture), patch.object(author, "evaluate_optimized_with_comprehensive_metrics", gate):
        native_mean = author.main_optimized(args)[2]
    assert len(rows) == 5
    np.testing.assert_allclose([native_mean["top1_"+k] for k in METRICS],
                               np.mean([row["all"]["prf"] for row in rows], axis=0), atol=1e-12, rtol=0)
    write_report(rows, read_json(C1/"completion.json")["top1"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["prepare", "run", "verify"])
    mode = parser.parse_args().mode
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path.cwd()
        try:
            os.chdir(tmp)
            execute(mode)
        finally:
            os.chdir(cwd)
