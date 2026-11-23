"""Build one Kaggle input with the three frozen generators, their VA heads and official data."""
import ast
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

from prepare_joint_training_inputs import ROOT, DOMAINS, code_cells, va_module


def selected_functions(source, names):
    lines = source.splitlines()
    nodes = {node.name: node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
    parts = []
    for name in names:
        node = nodes[name]
        start = min([node.lineno, *(d.lineno for d in node.decorator_list)])
        parts.append("\n".join(lines[start - 1:node.end_lineno]))
    return "\n\n".join(parts)


def inference_module():
    cells = code_cells("01_train_flan_t5.ipynb")
    parts = [
        "import contextlib, json, math, re\nfrom collections import Counter\nfrom statistics import mean",
        "import torch\nfrom transformers import AutoTokenizer\nfrom tokenizers.pre_tokenizers import Metaspace\nfrom tqdm.auto import tqdm",
        selected_functions(cells["utilities"], ["parse_va", "categorical_key", "row_key", "amp_context"]),
        selected_functions(cells["records"], ["plain_prompt"]),
        selected_functions(cells["tokenizer"], ["load_tokenizer"]),
        selected_functions(cells["prepare-inputs"], ["text_input"]),
        cells["decode-metrics"], cells["json-parser"],
        selected_functions(cells["train-functions"], ["generate_predictions"]),
    ]
    return "\n\n".join(parts) + "\n"


def pack():
    test_manifest = ROOT / "data/manifests/official_test.json"
    test = json.loads(test_manifest.read_bytes())
    dev_manifest = json.loads((ROOT / "data/manifests/official_train_dev.json").read_bytes())
    known = {row["file"]: row["sha256"].lower() for row in dev_manifest["files"]}
    files = {"official_test.json": test_manifest}
    for domain in DOMAINS:
        name = f"eng_{domain}_train_alltasks.jsonl"
        raw = (ROOT / "data/raw" / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == known[name]
        files[f"train/{domain}.jsonl"] = raw
        for split in ("test", "smoke_dev"):
            name = test["files"][domain]["file"] if split == "test" else f"eng_{domain}_dev_task3.jsonl"
            raw = (ROOT / "data/raw" / name).read_bytes()
            expected = test["files"][domain]["sha256"] if split == "test" else known[name]
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError(f"Wrong official file: {name}")
            rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
            if split == "smoke_dev":
                rows = rows[:4]
                raw = b"".join(json.dumps(r, ensure_ascii=False).encode() + b"\n" for r in rows)
            elif (len(rows), sum(len(r["Quadruplet"]) for r in rows)) != (
                    test["files"][domain]["reviews"], test["files"][domain]["gold_tuples"]):
                raise ValueError(name)
            files[f"gold/{split}/{domain}.jsonl"] = raw
            files[f"inputs/{split}/{domain}.jsonl"] = b"".join(
                json.dumps({k: r[k] for k in ("ID", "Text")}, ensure_ascii=False).encode() + b"\n" for r in rows)

    joint = ROOT / "outputs/experiments/joint_training/runs/joint_full_plain_seed42"
    configs = {}
    for key in (*DOMAINS, "joint"):
        run = joint if key == "joint" else ROOT / f"outputs/dimabsa/runs/{key}_full_plain_seed42"
        if key == "joint":
            with zipfile.ZipFile(joint / "comparison/dev_results.zip") as z:
                head = z.read("va_head.pt")
                va = json.loads(z.read("va_training.json"))
                config = json.loads(z.read("run_config.json"))
            encoder_hash = va["encoder_sha256"]
            assert config["signature"] == va["generator_signature"]
        else:
            head_dir = ROOT / f"outputs/experiments/va_regression/{key}/full_seed42"
            head = (head_dir / "va_head.pt").read_bytes()
            va = json.loads((head_dir / "run_config.json").read_bytes())
            config = json.loads((run / "run_config.json").read_bytes())
            encoder_hash = va["model"]["encoder_sha256"]
            assert va["model"]["domain"] == key and va["profile"] == "full"
        completed = json.loads((run / "baseline/training_complete.json").read_bytes())
        assert completed["signature"] == config["signature"]
        cfg = config["config"]
        assert cfg["seed"] == 42 and cfg["profile"] == "full" and not cfg.get("use_syntax")
        configs[key] = {k: cfg[k] for k in ("precision", "input_length", "target_length", "generation_batch_size")}
        configs[key].update(encoder_sha256=encoder_hash, signature=config["signature"])
        files[f"models/{key}/va_head.pt"] = head
        for f in (run / "baseline").iterdir():
            if f.suffix in {".json", ".safetensors", ".model"}:
                files[f"models/{key}/baseline/{f.name}"] = f
    for name in ("run_final_test.py", "prepare_category_repair_inputs.py", "category_repair.py",
                 "refine_attributes_bm25.py", "refine_categories_by_frequency.py"):
        files["scripts/" + name] = ROOT / "scripts" / name
    files["scripts/decode.py"] = inference_module().encode()
    files["scripts/va_head.py"] = va_module().encode()
    files["metrics_subtask_1_2_3.py"] = ROOT / "outputs/dimabsa/cache/official/metrics_subtask_1_2_3.py"
    destination = ROOT / "outputs/kaggle/final_test_inputs.zip"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        archive = Path(tmp) / destination.name
        hashes = {}
        with zipfile.ZipFile(archive, "w", allowZip64=True) as z:
            for name, obj in files.items():
                if isinstance(obj, Path):
                    with obj.open("rb") as f:
                        hashes[name] = hashlib.file_digest(f, "sha256").hexdigest()
                    z.write(obj, name, compress_type=zipfile.ZIP_STORED if name.endswith(".safetensors") else zipfile.ZIP_DEFLATED)
                else:
                    hashes[name] = hashlib.sha256(obj).hexdigest()
                    z.writestr(name, obj, compress_type=zipfile.ZIP_DEFLATED)
            for key, cfg in configs.items():
                assert hashes[f"models/{key}/baseline/model.safetensors"] == cfg["encoder_sha256"]
            assert hashes["metrics_subtask_1_2_3.py"] == "75eee32e50c5ebbd0000ed810b818954abedb9899f56987227c813667e3f9dbe"
            z.writestr("final_test_manifest.json", json.dumps(dict(configs=configs, sha256=hashes), indent=2))
        archive.replace(destination)
    print(f"{destination} ({destination.stat().st_size / 2**30:.2f} GiB)")


if __name__ == "__main__":
    pack()
