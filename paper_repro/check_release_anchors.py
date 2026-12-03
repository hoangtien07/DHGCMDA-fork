"""Check the published v2 model size and the candidate sets in Tables 5 and 6."""

import io
import json
import re
import runpy
from collections import Counter
from contextlib import redirect_stdout
from types import SimpleNamespace

import numpy as np
import xlrd

from audit_release import DATASET, HERE, REVISION, ROOT, git


def release_file(name):
    return git("show", f"{REVISION}:{DATASET}/{name}")


def model_size():
    path = ROOT / "faithful_repro/independent_v20_release_20261116/pinned_release/hetero_model.py"
    source = git("show", f"{REVISION}:hetero_model.py")
    if path.read_bytes().splitlines() != source.splitlines():
        raise ValueError("Local model source differs from the pinned upstream model")
    module = runpy.run_path(str(path))
    if not module["TORCH_GEOMETRIC_AVAILABLE"]:
        raise RuntimeError("PyG HGTConv is required to compare model sizes")
    config = json.loads((HERE / "evidence/cpu-plan/c1-cpu/config.json").read_text(encoding="utf-8"))
    args = SimpleNamespace(**config["args"])
    # The two dimensions and the projection width are fixed in the release trainer.
    with redirect_stdout(io.StringIO()):
        model = module["HeterogenousGraphCLAMIR"](args.mi_num, args.dis_num, [256, 256], 64, args)
    return {
        "trainable": sum(p.numel() for p in model.parameters() if p.requires_grad),
        "hgt_class": type(model.hgt_layers[0].hgt).__module__,
        "fusion_trainable": sum(p.numel() for layer in (model.AM_mi, model.AM_dis)
                                for p in layer.parameters() if p.requires_grad),
    }


def names_by_id(filename):
    sheet = xlrd.open_workbook(file_contents=release_file(filename)).sheet_by_index(0)
    return {int(sheet.cell_value(row, 0)): sheet.cell_value(row, 1).strip().lower()
            for row in range(sheet.nrows)}


def triplets(suffix):
    name = f"multi_all_mirna_disease_pairs_without_negative{suffix}.csv"
    rows = np.loadtxt(io.BytesIO(release_file(name)), delimiter=",", dtype=int)
    return set(map(tuple, rows.tolist()))


def case_studies():
    mi_names = names_by_id("miRNA name.xls")
    mi_ids = {name: index for index, name in mi_names.items()}
    diseases = names_by_id("disease name.xls")
    types = {"circulation": 1, "epigenetics": 2, "target": 3, "genetics": 4}
    page = (ROOT / "_pdf_text/p34.txt").read_text(encoding="utf-8")
    rows = re.findall(r"^(hsa-\S+)\s+(\w+)\s+(?:\d+|unconfirmed)\s*$", page, re.MULTILINE)
    if len(rows) != 30 or len(mi_ids) != 495 or len(diseases) != 383:
        raise ValueError("Unexpected paper tables or release dictionaries")
    standard, case = triplets(""), triplets("_forcasestudy")
    removed = Counter(diseases[j] for _, j, _ in standard - case)
    result = {"standard_triplets": len(standard), "case_triplets": len(case),
              "added": len(case - standard), "removed_by_disease": removed}
    for disease, table in (("breast neoplasms", rows[:15]), ("carcinoma hepatocellular", rows[15:])):
        disease_id, = [index for index, name in diseases.items() if name == disease]
        keys = {(mi_ids[n], disease_id, types[t]) for n, t in table if n in mi_ids}
        result[disease] = {"missing_mirna": [n for n, _ in table if n not in mi_ids],
                           "standard_disease_triplets": sum(j == disease_id for _, j, _ in standard),
                           "case_disease_triplets": sum(j == disease_id for _, j, _ in case),
                           "listed_triplets_in_standard": len(keys & standard),
                           "listed_triplets_in_case": len(keys & case)}
    return result


if __name__ == "__main__":
    print(json.dumps({"release": REVISION, "model_v2": model_size(), "cases_v2": case_studies()}, indent=2))
