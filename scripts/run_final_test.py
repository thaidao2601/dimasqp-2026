"""Evaluate frozen DimASQP B/I systems on labeled English test, with gold opened at scoring time."""
import ast
import csv
import gc
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import torch
import transformers
from transformers import AutoModelForSeq2SeqLM

import category_repair as common
import decode
import va_head as va
from prepare_category_repair_inputs import encode
from refine_attributes_bm25 import refine_rows, train_index


DOMAINS = ("laptop", "restaurant")
SYSTEMS = {"b_single": "B riêng", "i_single": "I riêng", "b_joint": "B chung", "i_joint": "I chung"}
PAPER = "https://aclanthology.org/2026.semeval-1.452.pdf#page=22"
# Table 8, Track A Subtask 3, eng-lap then eng-rest. Units here are cF1 x 100.
PUBLISHED = {
    "Qwen-3 14B (baseline BTC)": (15.29, 26.73),
    "Kimi-K2 Thinking (baseline BTC)": (27.95, 37.46),
    "TeamLasse": (30.49, 59.37), "PALI": (37.93, 63.95),
    "nchellwig": (40.06, 64.03), "Takoyaki": (42.27, 65.14),
}


def rows(path):
    return list(common.read_rows(path))


def load_head(directory, key, encoder_hash):
    saved = torch.load(directory / "va_head.pt", weights_only=True, map_location="cpu")
    spec = saved if key == "joint" else saved["model_spec"]
    if spec["encoder_sha256"] != encoder_hash:
        raise ValueError(f"VA head / checkpoint mismatch for {key}.")
    if key != "joint" and (spec["domain"] != key or spec["category_source"] != "B_after_BM25"):
        raise ValueError(f"Wrong specialist head for {key}.")
    cfg = saved["config"] if key == "joint" else spec
    categories = spec["categories"]
    head = va.make_va_head(spec["feature_dim"] + len(categories), cfg)
    head.load_state_dict(saved["state_dict"])
    return head.eval(), categories, spec["feature_dim"]


@torch.inference_mode()
def predict(bundle, stage, split, configs, device):
    inputs, indexes = {}, {}
    for domain in DOMAINS:
        data = rows(bundle / "inputs" / split / f"{domain}.jsonl")
        if len(data) != (1000 if split == "test" else 4) or any(set(r) != {"ID", "Text"} for r in data):
            raise ValueError(f"Unexpected unlabeled input for {domain}/{split}.")
        common.index_by_id(data)
        inputs[domain] = [dict(r, domain=domain) for r in data]
        for r in inputs[domain]:
            r["model_input"] = decode.plain_prompt(r)
        indexes[domain] = train_index(common.read_rows(bundle / "train" / f"{domain}.jsonl"))
    all_predictions = {domain: {} for domain in DOMAINS}
    audit = {}
    for key in (*DOMAINS, "joint"):
        print(f"Checkpoint {key} · {device}", flush=True)
        directory = bundle / "models" / key
        decode.DEVICE, decode.CFG = device, configs[key]
        tokenizer = decode.load_tokenizer(str(directory / "baseline"))
        generator = AutoModelForSeq2SeqLM.from_pretrained(directory / "baseline", local_files_only=True).eval().to(device)
        head, categories, dim = load_head(directory, key, configs[key]["encoder_sha256"])
        if 2 * generator.config.d_model != dim:
            raise ValueError(f"Unexpected VA feature size for {key}.")
        for domain in (DOMAINS if key == "joint" else (key,)):
            reviews = inputs[domain]
            raw, _, parser = decode.generate_predictions(generator, tokenizer, reviews)
            texts = {r["ID"]: r["Text"] for r in reviews}
            b = list(refine_rows(raw, texts, indexes[domain]))
            examples = common.make_examples(b, texts, labeled=False)
            features = (torch.from_numpy(encode(examples, tokenizer, generator.get_encoder(), device))
                        if examples else torch.empty((0, dim)))
            i, implicit = va.infer_va(b, examples, features, categories, head, 64)
            va.check_structure(b, i)
            if [r["ID"] for r in b] != list(texts):
                raise ValueError(f"Incomplete output for {key}/{domain}.")
            mode = "joint" if key == "joint" else "single"
            all_predictions[domain].update({f"b_{mode}": b, f"i_{mode}": i})
            audit[f"{domain}_{mode}"] = dict(parser=parser, structure_identical=True, implicit_va_from_b=implicit)
        del generator
        gc.collect()
        if device.type == "cuda":
            torch.cuda.empty_cache()
    common.write_json(stage / "prediction_audit.json", audit)
    return all_predictions


def official_row(row):
    return {"ID": row["ID"], "Quadruplet": row["Quadruplet"]}


def score_scope(directory, scorer, split, gold, systems):
    directory.mkdir(parents=True)
    common.index_by_id(gold)
    gold_path = directory / f"gold_{split}.jsonl"
    common.write_rows(gold_path, map(official_row, gold))
    scores = {}
    for tag, predicted in systems.items():
        if [r["ID"] for r in gold] != [r["ID"] for r in predicted]:
            raise ValueError(f"Gold and prediction IDs differ for {tag}.")
        pred_path = directory / f"{tag}_{split}.jsonl"
        common.write_rows(pred_path, map(official_row, predicted))
        log = subprocess.check_output([sys.executable, str(scorer), "-t", "3", "-g", str(gold_path),
                                       "-p", str(pred_path)], encoding="utf-8")
        (directory / f"official_{tag}.txt").write_text(log, encoding="utf-8")
        result = ast.literal_eval(re.search(r"^Final Results:\s*(\{[^\r\n]+\})", log, re.M)[1])
        measured = decode.score_predictions(gold, predicted)
        for metric in ("cF1", "cPrecision", "cRecall"):
            if not math.isclose(measured[metric], result[metric], abs_tol=1e-9):
                raise ValueError(f"Official score mismatch on {metric} for {tag}.")
            measured[metric] = result[metric]
        scores[tag] = measured
    return scores


def score_all(bundle, stage, split, predictions):
    gold, score = {}, {}
    scorer = bundle / "metrics_subtask_1_2_3.py"
    for domain in DOMAINS:
        gold[domain] = [dict(r, domain=domain) for r in rows(bundle / "gold" / split / f"{domain}.jsonl")]
        score[domain] = score_scope(stage / domain, scorer, split, gold[domain], predictions[domain])
    merged = {s: [r for d in DOMAINS for r in predictions[d][s]] for s in SYSTEMS}
    score["micro"] = score_scope(stage / "micro", scorer, split, [r for d in DOMAINS for r in gold[d]], merged)
    macro = {s: sum(score[d][s]["cF1"] for d in DOMAINS) / 2 for s in SYSTEMS}
    return dict(split=split, reviews={d: len(gold[d]) for d in DOMAINS}, scores=score, macro_cF1=macro)


def export_table(stage, metrics):
    full = metrics["split"] == "test"
    records = []
    for tag, label in SYSTEMS.items():
        values = [100 * metrics["scores"][scope][tag]["cF1"] for scope in (*DOMAINS, "micro")]
        records.append([label, *values, 100 * metrics["macro_cF1"][tag], "Notebook 05"])
    if full:
        records.extend([name, lap, rest, None, None, PAPER] for name, (lap, rest) in PUBLISHED.items())
    name = "competition_comparison.csv" if full else "smoke_dev.csv"
    with (stage / name).open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["system", "laptop_cF1_100", "restaurant_cF1_100", "micro_cF1_100", "macro_cF1_100", "source"])
        writer.writerows(records)
    return records


def evaluate_frozen(bundle, output_root, profile):
    if profile not in {"smoke", "full"}:
        raise ValueError("PROFILE must be smoke or full.")
    split = "test" if profile == "full" else "smoke_dev"
    manifest = json.loads((bundle / "final_test_manifest.json").read_bytes())
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(42)
    if device.type == "cpu":
        torch.set_num_threads(min(4, torch.get_num_threads()))
    output_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output_root) as tmp:
        stage = Path(tmp) / f"{profile}_seed42"
        stage.mkdir()
        pred = predict(bundle, stage, split, manifest["configs"], device)
        metrics = score_all(bundle, stage, split, pred)
        common.write_json(stage / "metrics.json", metrics)
        common.write_json(stage / "run_config.json", dict(profile=profile, split=split, training_seed=42,
                          device=str(device), torch=str(torch.__version__), transformers=transformers.__version__,
                          configs=manifest["configs"], paper_table_8=PAPER, scorer_sha256=common.SCORER_SHA))
        for filename in ("official_test.json", "final_test_manifest.json"):
            shutil.copy2(bundle / filename, stage / filename)
        records = export_table(stage, metrics)
        members = sorted(p for p in stage.rglob("*") if p.is_file())
        with zipfile.ZipFile(stage / f"{split}_results.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for file in members:
                archive.write(file, file.relative_to(stage))
        dest = common.publish(stage, output_root, stage.name)
    return metrics, records, dest
