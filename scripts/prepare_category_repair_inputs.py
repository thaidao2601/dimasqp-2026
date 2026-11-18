"""Export frozen plain-checkpoint features and the inputs for notebook 02 on Kaggle."""

import argparse
import json
import os
import tempfile
import zipfile
from pathlib import Path

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_FLAX", "0")

import numpy as np
import torch

from category_repair import (FEATURE_VERSION, SCORER_SHA, SEED, collect_examples, file_hash,
                             index_by_id, read_rows, sample_digest, write_json)
from refine_attributes_bm25 import refine_rows, train_index


ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "outputs/experiments/category_repair/inputs"
DOMAINS = ("laptop", "restaurant")
SCORER = ROOT / "outputs/dimabsa/cache/official/metrics_subtask_1_2_3.py"


@torch.inference_mode()
def encode(examples, tokenizer, encoder, device):
    features = []
    # Sorting by length reduces padding. Restore the original sample order before export.
    order = sorted(range(len(examples)), key=lambda i: len(examples[i]["text"]))
    for start in range(0, len(order), 16):
        batch = [examples[i] for i in order[start:start + 16]]
        prefixes = [f"aspect: {r['aspect']} | opinion: {r['opinion']}" for r in batch]
        prompts = [f"{p} | review: {r['text']}" for p, r in zip(prefixes, batch)]
        tokens = tokenizer(prompts, padding=True, truncation=True, max_length=256,
                           return_offsets_mapping=True, return_tensors="pt")
        offsets = tokens.pop("offset_mapping")
        boundaries = torch.tensor([len(p) for p in prefixes])[:, None]
        pair_mask = (offsets[:, :, 0] < boundaries) & (offsets[:, :, 1] > offsets[:, :, 0])
        ids = tokens["input_ids"].to(device)
        mask = tokens["attention_mask"].to(device)
        hidden = encoder(input_ids=ids, attention_mask=mask).last_hidden_state
        pools = []
        for weights in (pair_mask.to(device), mask):
            pools.append((hidden * weights.unsqueeze(-1)).sum(1) / weights.sum(1).clamp_min(1)[:, None])
        features.append(torch.cat(pools, dim=1).cpu().numpy())
        if start % 800 == 0:
            print(f"  {start:>4}/{len(order)} pairs", flush=True)
    return np.concatenate(features)[np.argsort(order)]


def input_paths(domain):
    return {
        "train.jsonl": ROOT / f"data/raw/eng_{domain}_train_alltasks.jsonl",
        "dev.jsonl": ROOT / f"data/raw/eng_{domain}_dev_task3.jsonl",
        "b_dev.jsonl": ROOT / f"outputs/experiments/attribute_refinement/{domain}/attribute_bm25_dev.jsonl",
    }


def prepare(domain, official, device):
    from transformers import AutoTokenizer, T5EncoderModel, __version__ as transformers_version

    inputs = input_paths(domain)
    hashes = {name: file_hash(path) for name, path in inputs.items()}
    for name in ("train.jsonl", "dev.jsonl"):
        if hashes[name] != official[inputs[name].name]:
            raise ValueError(f"SHA-256 dữ liệu chính thức không khớp: {inputs[name]}")
    train = list(read_rows(inputs["train.jsonl"]))
    texts = {k: r["Text"] for k, r in index_by_id(list(read_rows(inputs["dev.jsonl"]))).items()}
    baseline = list(read_rows(inputs["b_dev.jsonl"]))
    run = ROOT / f"outputs/dimabsa/runs/{domain}_full_plain_seed{SEED}"
    checkpoint = run / "baseline"
    config = json.loads((run / "run_config.json").read_text(encoding="utf-8"))
    meta = config["config"]
    completed = json.loads((checkpoint / "training_complete.json").read_text(encoding="utf-8"))
    if (meta["domain"], meta["profile"], meta["seed"], meta.get("use_syntax", False)) != (domain, "full", SEED, False):
        raise ValueError(f"Chọn checkpoint full plain cho {domain}.")
    if config["signature"] != completed["signature"]:
        raise ValueError("Checkpoint và cấu hình đến từ hai lần chạy khác nhau.")
    raw = read_rows(run / f"predictions/B_{domain}_dev.jsonl")
    rebuilt = list(refine_rows(raw, texts, train_index(train)))
    if index_by_id(rebuilt) != index_by_id(baseline):
        raise ValueError(f"B nguồn khác FLAN-T5 plain + BM25 ở {domain}.")

    train_examples, dev_examples, overlap = collect_examples(train, texts, baseline)
    tokenizer = AutoTokenizer.from_pretrained(checkpoint, use_fast=True, local_files_only=True)
    encoder = T5EncoderModel.from_pretrained(checkpoint, local_files_only=True).eval().requires_grad_(False).to(device)
    print(f"{domain}: {len(train_examples)} train, {len(dev_examples)} dev ({device})", flush=True)
    directory = CACHE / domain
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as work:
        stage = Path(work)
        train_features = encode(train_examples, tokenizer, encoder, device)
        dev_features = encode(dev_examples, tokenizer, encoder, device)
        np.savez_compressed(stage / "features.npz", train=train_features, dev=dev_features)
        hashes["features.npz"] = file_hash(stage / "features.npz")
        manifest = {
            "domain": domain, "seed": SEED, "feature_version": FEATURE_VERSION,
            "feature_dim": train_features.shape[1], "checkpoint": run.name,
            "checkpoint_signature": config["signature"], "checkpoint_sha256": file_hash(checkpoint / "model.safetensors"),
            "tokenizer_sha256": file_hash(checkpoint / "tokenizer.json"), "torch": str(torch.__version__),
            "transformers": transformers_version, "device": str(device), "input_max_tokens": 256,
            "train_reviews_excluded_for_dev_text_overlap": overlap,
            "train_keys": sample_digest(train_examples), "dev_keys": sample_digest(dev_examples),
            "train_pairs": len(train_examples), "dev_pairs": len(dev_examples), "sha256": hashes,
        }
        write_json(stage / "input_manifest.json", manifest)
        for name in ("features.npz", "input_manifest.json"):
            (stage / name).replace(directory / name)


def pack():
    if file_hash(SCORER) != SCORER_SHA:
        raise ValueError("SHA-256 của bộ chấm Subtask 3 không khớp.")
    dest = ROOT / "outputs/kaggle/category_repair_inputs.zip"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        tmp = Path(temp) / dest.name
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=2) as bundle:
            bundle.writestr("category_repair_catalog.json", json.dumps({"domains": DOMAINS, "feature_version": FEATURE_VERSION}))
            for name in ("category_repair.py", "refine_categories_by_frequency.py"):
                bundle.write(ROOT / "scripts" / name, f"scripts/{name}")
            bundle.write(SCORER, SCORER.name)
            for domain in DOMAINS:
                cache = CACHE / domain
                manifest = json.loads((cache / "input_manifest.json").read_text(encoding="utf-8"))
                files = {**input_paths(domain), "features.npz": cache / "features.npz"}
                for name, path in files.items():
                    if file_hash(path) != manifest["sha256"][name]:
                        raise ValueError(f"Rebuild features for {domain}: {path}")
                    bundle.write(path, f"{domain}/{name}")
                bundle.write(cache / "input_manifest.json", f"{domain}/input_manifest.json")
        tmp.replace(dest)
    print(f"{dest} ({dest.stat().st_size / 1024**2:.1f} MiB)", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack-only", action="store_true", help="Reuse the exported features of both domains")
    args = parser.parse_args()
    if not args.pack_only:
        official = json.loads((ROOT / "data/manifests/official_train_dev.json").read_text(encoding="utf-8"))
        hashes = {f["file"]: f["sha256"].lower() for f in official["files"]}
        torch.set_num_threads(min(torch.get_num_threads(), 8))
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        for domain in DOMAINS:
            prepare(domain, hashes, device)
    pack()
