"""Fit a single VA head on a jointly trained encoder and compare four systems on identical dev IDs."""

import json
import math
import shutil
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import torch
from transformers import T5EncoderModel

import category_repair as common
import va_head as va
from prepare_category_repair_inputs import encode
from refine_attributes_bm25 import refine_rows, train_index


DOMAINS = ("laptop", "restaurant")
SYSTEMS = ("b_single", "i_single", "b_joint", "i_joint")


def prepare(train_run, bundle):
    train, gold, predictions = {}, {}, {}
    for domain in DOMAINS:
        train[domain] = list(common.read_rows(train_run["DATA_PATHS"][domain, "train"]))
        gold[domain] = [g for g in train_run["DEV_ROWS"] if g["domain"] == domain]
        texts = {g["ID"]: g["Text"] for g in gold[domain]}
        raw = common.read_rows(train_run["RUN"] / "predictions" / f"B_{domain}_dev.jsonl")
        rows = list(refine_rows(raw, texts, train_index(train[domain])))
        if [r["ID"] for r in rows] != list(texts):
            raise ValueError(f"Unexpected joint B IDs for {domain}.")
        systems = {}
        for tag, name in (("b_single", "b"), ("i_single", "i_va")):
            by_id = common.index_by_id(list(common.read_rows(bundle / "controls" / domain / f"{name}_dev.jsonl")))
            systems[tag] = [by_id[key] for key in texts]
        va.check_structure(systems["b_single"], systems["i_single"])
        predictions[domain] = {**systems, "b_joint": rows}
    common.index_by_id([g for domain in DOMAINS for g in gold[domain]])
    return train, gold, predictions


def fit_shared_va(run, bundle, train, gold, predictions):
    # Match the specialist train/holdout at review level, including across domains.
    raw = [r for domain in DOMAINS for r in train[domain]]
    common.index_by_id(raw)
    used = {r["ID"] for r in run["TRAIN_ROWS"]}
    dev_texts = {common.text_key(r["Text"]) for domain in DOMAINS
                 for r in common.read_rows(run["DATA_PATHS"][domain, "dev"])}
    raw = [r for r in raw if r["ID"] in used and common.text_key(r["Text"]) not in dev_texts]
    pairs = common.make_examples(raw, {r["ID"]: r["Text"] for r in raw}, labeled=True)
    items, targets = va.train_targets(raw, pairs)
    partitions = {}
    for domain in DOMAINS:
        saved = json.loads((bundle / "controls" / domain / "va_split.json").read_text("utf-8"))
        for key in ("fit_ids", "holdout_ids"):
            for review_id in saved[key]:
                if review_id in partitions:
                    raise ValueError(f"Repeated training ID {review_id}")
                partitions[review_id] = key
    if run["PROFILE"] == "full" and set(partitions) != {item["id"] for item in items}:
        raise ValueError("Full VA training IDs differ from the union of the two specialist splits.")
    fit, holdout = [], []
    for idx, item in enumerate(items):
        (fit if partitions[item["id"]] == "fit_ids" else holdout).append(idx)
    fit_text = {common.text_key(items[i]["text"]) for i in fit}
    holdout_text = {common.text_key(items[i]["text"]) for i in holdout}
    if not fit or not holdout or fit_text & holdout_text:
        raise ValueError("Invalid grouped train/holdout split.")
    split_counts = {}
    for domain in DOMAINS:
        ids = {r["ID"] for r in train[domain]}
        split_counts[domain] = [sum(items[i]["id"] in ids for i in indices) for indices in (fit, holdout)]
        if min(split_counts[domain]) == 0:
            raise ValueError(f"No fit or holdout tuples for {domain}.")

    tokenizer = run["load_tokenizer"](str(run["BASELINE_DIR"]))
    encoder = T5EncoderModel.from_pretrained(run["BASELINE_DIR"]).eval().requires_grad_(False).to(run["DEVICE"])
    def features(examples):
        if not examples:
            return torch.empty(0, 2 * encoder.config.d_model)
        return torch.from_numpy(encode(examples, tokenizer, encoder, run["DEVICE"]))

    x_train = features(pairs)
    cfg = va.head_config(run["PROFILE"])
    model, categories, epoch, history = va.fit_va_head(items, targets, x_train, fit, holdout, cfg, run["SEED"])
    for domain in DOMAINS:
        b = predictions[domain]["b_joint"]
        texts = {r["ID"]: r["Text"] for r in gold[domain]}
        dev_pairs = common.make_examples(b, texts, labeled=False)
        revised, _ = va.infer_va(b, dev_pairs, features(dev_pairs), categories, model, cfg["batch_size"])
        va.check_structure(b, revised)
        predictions[domain]["i_joint"] = revised
    training = dict(config=cfg, best_epoch=epoch, history=history, feature_version=common.FEATURE_VERSION,
                    feature_dim=x_train.shape[1], categories=categories, generator_signature=run["SIGNATURE"],
                    encoder_sha256=common.file_hash(run["BASELINE_DIR"] / "model.safetensors"),
                    fit_ids=sorted({items[i]["id"] for i in fit}), holdout_ids=sorted({items[i]["id"] for i in holdout}),
                    fit_holdout_tuples=split_counts, seed=run["SEED"], profile=run["PROFILE"])
    return model, training


def interval(single, joint, sample):
    def sampled_score(rows):
        contributions, denominator = rows
        count = denominator[sample].sum(axis=1)
        score = 200 * contributions[sample].sum(axis=1)
        return np.divide(score, count, out=np.zeros_like(score), where=count > 0)
    return np.quantile(sampled_score(joint) - sampled_score(single), [.025, .975]).tolist()


def evaluate(directory, scorer, gold, systems, profile, seed):
    (directory / "predictions").mkdir(parents=True)
    common.write_rows(directory / "gold_dev.jsonl", gold)
    scores, per_review = {}, {}
    for tag in SYSTEMS:
        rows = systems[tag]
        if [r["ID"] for r in rows] != [r["ID"] for r in gold]:
            raise ValueError(f"Misaligned review IDs for {tag}.")
        # Each system can have different A/C/O, so match it to gold independently.
        diag, matches, contributions, denom = va.matched_diagnostics(gold, {"b": rows})
        official = common.evaluate(scorer, directory, tag, gold, rows)
        if len(matches) != official["correct_aco"] or not math.isclose(
                2 * contributions["b"].sum() / max(1, denom.sum()), official["cF1"], abs_tol=1e-10):
            raise ValueError(f"Official scorer mismatch for {tag}.")
        scores[tag] = {**official, **diag["b"]}
        per_review[tag] = (contributions["b"], denom)
    contrasts = {}
    draws = None
    if profile == "full":
        draws = np.random.default_rng(seed).integers(len(gold), size=(10_000, len(gold)))
    for left, right in (("b_single", "b_joint"), ("i_single", "i_joint"), ("b_joint", "i_joint")):
        delta = 100 * (scores[right]["cF1"] - scores[left]["cF1"])
        ci = interval(per_review[left], per_review[right], draws) if draws is not None else None
        contrasts[f"{right}_minus_{left}"] = dict(delta_cf1_points=delta, paired_review_ci95_points=ci)
    return dict(reviews=len(gold), systems=scores, contrasts=contrasts)


def run_comparison(run, bundle):
    train, gold, predictions = prepare(run, bundle)
    model, training = fit_shared_va(run, bundle, train, gold, predictions)
    parent = run["RUN"]
    with tempfile.TemporaryDirectory(dir=parent) as work:
        stage = Path(work) / "comparison"
        scores = {}
        for domain in DOMAINS:
            scores[domain] = evaluate(stage / domain, run["OFFICIAL_SCRIPT"], gold[domain], predictions[domain],
                                      run["PROFILE"], run["SEED"])
        both = [r for domain in DOMAINS for r in gold[domain]]
        merged = {tag: [r for domain in DOMAINS for r in predictions[domain][tag]] for tag in SYSTEMS}
        scores["micro"] = evaluate(stage / "micro", run["OFFICIAL_SCRIPT"], both, merged, run["PROFILE"], run["SEED"])
        macro = {tag: float(np.mean([scores[d]["systems"][tag]["cF1"] for d in DOMAINS])) for tag in SYSTEMS}
        macro_delta = {f"{right}_minus_{left}": 100 * (macro[right] - macro[left])
                       for left, right in (("b_single", "b_joint"), ("i_single", "i_joint"), ("b_joint", "i_joint"))}
        summary = dict(profile=run["PROFILE"], seed=run["SEED"], scores=scores,
                       macro_cf1=macro, macro_delta_cf1_points=macro_delta)
        common.write_json(stage / "metrics.json", summary)
        common.write_json(stage / "va_training.json", training)
        torch.save({"state_dict": model.state_dict(), "feature_dim": training["feature_dim"],
                    "categories": training["categories"], "config": training["config"],
                    "encoder_sha256": training["encoder_sha256"]}, stage / "va_head.pt")
        for name in ("run_config.json", "data_audit.json", "baseline_history.json", "source_manifest.json"):
            shutil.copy2(parent / name, stage / name)
        shutil.copy2(run["BASELINE_DIR"] / "selection.json", stage / "selection.json")
        shutil.copy2(bundle / "joint_training_manifest.json", stage / "input_manifest.json")
        members = sorted(p for p in stage.rglob("*") if p.is_file())
        with zipfile.ZipFile(stage / "dev_results.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for member in members:
                archive.write(member, member.relative_to(stage))
        dest = common.publish(stage, parent, "comparison")
    return summary, dest
