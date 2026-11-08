"""Package train/dev data, specialist controls and the notebook 01/03 implementations for notebook 04."""

import ast
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOMAINS = ("laptop", "restaurant")


def code_cells(filename):
    notebook = json.loads((ROOT / "notebooks" / filename).read_text("utf-8"))
    return {c["id"]: "".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code"}


def va_module():
    cells = code_cells("03_va_regression_dev.ipynb")
    parts = ["import copy, math", "from collections import defaultdict", "import numpy as np",
             "import torch", "from torch import nn", "from torch.nn import functional as F",
             "import category_repair as common"]
    for cell_id in ("prepare-targets", "head-definition", "predict-va", "diagnostics"):
        source = cells[cell_id]
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef):
                parts.append(ast.get_source_segment(source, node))
            elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CFG" for t in node.targets):
                parts.append("def head_config(PROFILE):\n    return " + ast.get_source_segment(source, node.value))
    return "\n\n".join(parts) + "\n"


def pack():
    files = {}
    official = json.loads((ROOT / "data/manifests/official_train_dev.json").read_text("utf-8"))
    for item in official["files"]:
        content = (ROOT / "data/raw" / item["file"]).read_bytes()
        if hashlib.sha256(content).hexdigest() != item["sha256"].lower():
            raise ValueError(item["file"])
        files["data/" + item["file"]] = content
    for domain in DOMAINS:
        ref = ROOT / "outputs/experiments/va_regression" / domain / "full_seed42"
        cfg = json.loads((ref / "run_config.json").read_text("utf-8"))
        split = {k: cfg[k] for k in ("fit_ids", "holdout_ids")}
        files[f"controls/{domain}/va_split.json"] = json.dumps(split).encode()
        for tag in ("b", "i_va"):
            name = f"{tag}_dev.jsonl"
            files[f"controls/{domain}/{name}"] = (ref / "predictions" / name).read_bytes()
    for name in ("joint_training.py", "prepare_category_repair_inputs.py", "category_repair.py",
                 "refine_attributes_bm25.py", "refine_categories_by_frequency.py"):
        files["scripts/" + name] = (ROOT / "scripts" / name).read_bytes()
    cells = code_cells("01_train_flan_t5.ipynb")
    del cells["config"]  # Notebook 04 provides DOMAIN, USE_SYNTAX, PROFILE and SEED.
    files["scripts/train_b.py"] = "\n\n".join(cells.values()).encode()
    files["scripts/va_head.py"] = va_module().encode()
    for name in ("scripts/train_b.py", "scripts/va_head.py"):
        compile(files[name], name, "exec")
    scorer = "metrics_subtask_1_2_3.py"
    files[scorer] = (ROOT / "outputs/dimabsa/cache/official" / scorer).read_bytes()
    hashes = {name: hashlib.sha256(raw).hexdigest() for name, raw in files.items()}
    files["joint_training_manifest.json"] = json.dumps(hashes, indent=2).encode()
    destination = ROOT / "outputs/kaggle/joint_training_inputs.zip"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        archive = Path(tmp) / destination.name
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as out:
            for name, content in files.items():
                out.writestr(name, content)
        archive.replace(destination)
    print(destination, destination.stat().st_size, "bytes")


if __name__ == "__main__":
    pack()
