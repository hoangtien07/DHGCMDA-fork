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


def main():
    os.environ["PYTHONIOENCODING"] = "utf-8"
    LOG.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["confirmation"]:
        return confirmation()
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
