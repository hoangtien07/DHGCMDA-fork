"""Run the finite Windows CPU experiment serially, reusing completed or live runs."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

import psutil

HERE = Path(__file__).resolve().parent
OUT = HERE / "evidence/type-graph"
LOG = HERE / "runs/type-graph"
PYTHON = HERE.parent / ".venv/Scripts/python.exe"


def invoke(name, command):
    with (LOG / f"{name}.log").open("ab") as log:
        subprocess.run([str(PYTHON), "-u", "-B", *command], check=True,
                       cwd=HERE.parent, stdout=log, stderr=subprocess.STDOUT,
                       creationflags=subprocess.CREATE_NO_WINDOW)


def train(arm, fold=1):
    prefix = ["paper_repro/probe_type_graph.py", arm]
    command = prefix + (["--fold", str(fold)] if fold != 1 else [])
    # An earlier coordinator may have exited while its Python training child survived.
    existing = []
    for proc in psutil.process_iter(["name","cmdline"]):
        argv = proc.info["cmdline"] or []
        if (proc.info["name"] or "").lower() == "python.exe" and argv[-len(command):] == command:
            existing.append(proc)
    if existing:
        psutil.wait_procs(existing)
    result = OUT / f"fold{fold}-{arm}.json"
    if not result.exists():
        invoke(f"train-{fold}-{arm}", command)
    assert json.loads(result.read_bytes())["optimizer_steps"] == 650


def confirmation():
    # Wait for the final pilot summary, which also verifies all four arms by ID.
    summary = OUT / "v32-fit-test-1.json"
    for _ in range(12 * 60):
        try:
            if set(json.loads(summary.read_bytes())) == {"A", "B", "C", "recode"}:
                break
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        time.sleep(60)
    else:
        raise RuntimeError("Pilot has not produced a validated four-arm report within 12 hours")
    for fold in range(2, 6):
        train("A", fold)
        invoke(f"summary-{fold}", ["paper_repro/score_type_graph.py", "summary", "--fold", str(fold)])
        invoke(f"permutations-{fold}", ["paper_repro/score_type_graph.py", "permutations", "--fold", str(fold)])
    invoke("confirmation", ["paper_repro/score_type_graph.py", "confirmation"])


def publish_completed_results(start_head):
    """Publish only the finite experiment's verified outputs on its research branch."""
    branch = "research/track-p5-pretrain-2"
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=HERE.parent, text=True,
                                       stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW).strip()
    decision = json.loads((OUT / "confirmation.json").read_bytes())
    assert len(decision["folds"]) == 5 and decision["distinct_test_ids"] == 7855
    assert git("branch", "--show-current") == branch
    if git("rev-parse", "HEAD") != start_head:
        remote = git("ls-remote", "--heads", "origin", f"refs/heads/{branch}").split()[0]
        if remote != git("rev-parse", "HEAD"):
            raise RuntimeError("Unpublished branch changes appeared during confirmation; results saved locally")
    files = ["KET_QUA.md", "confirmation.json", "v32-fit-test-1.json"]
    for arm in ("B","C","recode"):
        files.extend([f"fold1-{arm}.json", f"fold1-{arm}.npz"])
    for fold in range(2,6):
        files.extend([f"fold{fold}-A.json", f"fold{fold}-A.npz", f"v32-permutations-{fold}.json",
                      f"v32-fit-test-{fold}.json"])
        if fold < 5:
            files.append(f"control-before-eval-{fold}.npz")
    paths = [(OUT / f).relative_to(HERE.parent).as_posix() for f in files]
    assert all((HERE.parent / path).is_file() for path in paths)
    git("add", "--", *paths)
    if git("status", "--porcelain", "--", *paths):
        git("commit", "--only", "-m", "Report completed K-star graph-input pilots and four held-fold controls", "--", *paths)
    rev = git("rev-parse", "HEAD")
    git("push", "origin", f"{rev}:refs/heads/{branch}")
    assert git("ls-remote", "--heads", "origin", f"refs/heads/{branch}").split()[0] == rev
    (LOG / "published.txt").write_text(rev+"\n", encoding="utf-8")


def main():
    os.environ["PYTHONIOENCODING"] = "utf-8"
    LOG.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] in (["confirmation"], ["confirmation", "--publish"]):
        os.environ.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="Never")
        start_head = subprocess.check_output(["git","rev-parse","HEAD"],cwd=HERE.parent,text=True).strip()
        confirmation()
        if "--publish" in sys.argv:
            publish_completed_results(start_head)
        return
    if sys.argv[1:]:
        raise ValueError(sys.argv[1:])
    for arm in ("A", "B", "C", "recode"):
        train(arm)
        invoke("summary", ["paper_repro/score_type_graph.py","summary"])
        if arm == "A" and not (OUT / "v32-inference-1.json").exists():
            invoke("inference", ["paper_repro/score_type_graph.py","v32"])


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with (LOG / "runner-errors.log").open("a", encoding="utf-8") as log:
            traceback.print_exc(file=log)
        sys.exit(1)
