"""Compare the fixed plain + BM25 dev predictions with a learned Category repair."""

import ast
import copy
import errno
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch
from torch import nn

from refine_categories_by_frequency import pair_key, read_rows


SEED = 42
FEATURE_VERSION = "flan_pair_review_mean_v1"
SCORER_SHA = "75eee32e50c5ebbd0000ed810b818954abedb9899f56987227c813667e3f9dbe"


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, allow_nan=False), file=stream)


def text_key(value):
    return " ".join(value.casefold().split())


def index_by_id(rows):
    result = {row["ID"]: row for row in rows}
    if len(result) != len(rows) or not all(result):
        raise ValueError("ID rỗng hoặc bị lặp.")
    return result


def make_examples(rows, texts, *, labeled):
    """One sample per review and explicit A/O, with every positive Category in train."""
    examples = []
    for row in rows:
        pairs = {}
        for quad in row["Quadruplet"]:
            aspect, opinion = pair_key(quad)
            if any(value.strip() in {"", "null"} for value in (aspect, opinion)):
                continue
            labels = pairs.setdefault((aspect, opinion), set())
            if labeled:
                labels.add(quad["Category"])
        for (aspect, opinion), labels in pairs.items():
            examples.append(dict(id=row["ID"], text=texts[row["ID"]], aspect=aspect,
                                 opinion=opinion, labels=sorted(labels)))
    return examples


def collect_examples(train, texts, baseline):
    if set(index_by_id(baseline)) != set(texts):
        raise ValueError("ID của B và dev phải khớp hoàn toàn.")
    index_by_id(train)
    dev_texts = {text_key(text) for text in texts.values()}
    clean = [row for row in train if text_key(row["Text"]) not in dev_texts]
    train_examples = make_examples(clean, {r["ID"]: r["Text"] for r in clean}, labeled=True)
    dev_examples = make_examples(baseline, texts, labeled=False)
    return train_examples, dev_examples, len(train) - len(clean)


def sample_digest(examples):
    keys = [[r[k] for k in ("id", "aspect", "opinion", "text")] for r in examples]
    return hashlib.sha256(json.dumps(keys, ensure_ascii=False).encode("utf-8")).hexdigest()


def load_inputs(root, domain):
    directory = root / domain
    manifest = json.loads((directory / "input_manifest.json").read_text(encoding="utf-8"))
    if (manifest["domain"], manifest["feature_version"], manifest["seed"]) != (domain, FEATURE_VERSION, SEED):
        raise ValueError("Cache không khớp miền, seed hoặc cách tạo đặc trưng.")
    for name in ("train.jsonl", "dev.jsonl", "b_dev.jsonl", "features.npz"):
        if file_hash(directory / name) != manifest["sha256"][name]:
            raise ValueError(f"SHA-256 không khớp: {directory / name}")
    scorer = root / "metrics_subtask_1_2_3.py"
    if file_hash(scorer) != SCORER_SHA:
        raise ValueError("Sai phiên bản bộ chấm.")
    train = list(read_rows(directory / "train.jsonl"))
    gold = index_by_id(list(read_rows(directory / "dev.jsonl")))
    baseline = list(read_rows(directory / "b_dev.jsonl"))
    texts = {key: row["Text"] for key, row in gold.items()}
    train_pairs, dev_pairs, overlap = collect_examples(train, texts, baseline)
    with np.load(directory / "features.npz", allow_pickle=False) as cache:
        features = {}
        for split, pairs in (("train", train_pairs), ("dev", dev_pairs)):
            values = cache[split]
            if (sample_digest(pairs) != manifest[f"{split}_keys"]
                    or values.shape != (len(pairs), manifest["feature_dim"])
                    or values.dtype != np.float32 or not np.isfinite(values).all()):
                raise ValueError(f"Đặc trưng {split} không khớp thứ tự cặp A/O hoặc kích thước.")
            features[split] = torch.from_numpy(values)
    if len(gold) != 200 or overlap != manifest["train_reviews_excluded_for_dev_text_overlap"]:
        raise ValueError("Số câu dev hoặc số câu train trùng dev sai khác.")
    return dict(domain=domain, manifest=manifest, train=train_pairs, dev=dev_pairs, features=features,
                baseline=baseline, gold=gold, scorer=scorer)


def train_split(examples, profile, seed):
    groups = sorted({text_key(row["text"]) for row in examples})
    random.Random(seed).shuffle(groups)
    if profile == "smoke":
        groups = groups[:96]
    n_cal = max(1, len(groups) // 5)
    cal_groups, fit_groups = set(groups[:n_cal]), set(groups[n_cal:])
    fit = [i for i, r in enumerate(examples) if text_key(r["text"]) in fit_groups]
    cal = [i for i, r in enumerate(examples) if text_key(r["text"]) in cal_groups]
    return fit, cal


def make_head(dim, n_labels):
    return nn.Sequential(nn.LayerNorm(dim), nn.Linear(dim, 256), nn.GELU(),
                         nn.Dropout(0.15), nn.Linear(256, n_labels))


def top_predictions(model, features):
    with torch.inference_mode():
        prob = model(features).sigmoid()
        values, indices = prob.topk(2, dim=1)
    return indices[:, 0].tolist(), (values[:, 0] - values[:, 1]).tolist()


def calibrate(gaps, correct, min_support):
    curve, selected = [], None
    for threshold in (0, .025, .05, .10, .15, .20, .25, .30, .40, .50, .60, .75, .90):
        votes = [hit for gap, hit in zip(gaps, correct) if gap >= threshold]
        precision = sum(votes) / len(votes) if votes else None
        curve.append(dict(threshold=threshold, accepted=len(votes), accuracy=precision))
        if selected is None and len(votes) >= min_support and precision >= 0.90:
            selected = threshold
    return selected, curve


def fit_head(examples, features, profile, seed=SEED):
    """Only labeled training reviews enter fitting, early stopping and margin selection."""
    if profile not in {"smoke", "full"}:
        raise ValueError("PROFILE cần là smoke hoặc full.")
    torch.manual_seed(seed)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    fit, cal = train_split(examples, profile, seed)
    labels = sorted({c for i in fit for c in examples[i]["labels"]})
    if not cal or len(labels) < 2:
        raise ValueError("Cần mẫu hiệu chỉnh và ít nhất hai Category đã học.")
    mapping = {c: j for j, c in enumerate(labels)}
    targets = torch.zeros((len(fit), len(labels)))
    for j, i in enumerate(fit):
        for category in examples[i]["labels"]:
            targets[j, mapping[category]] = 1
    x_fit, x_cal = features[fit], features[cal]
    positives = targets.sum(dim=0)
    weights = ((len(fit) - positives) / positives).sqrt().clamp(1, 10)
    model = make_head(features.shape[1], len(labels))
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.01)
    loss_fn = nn.BCEWithLogitsLoss(pos_weight=weights)
    history, best_state, best_epoch, best_hits = [], None, 0, -1
    max_epochs = 3 if profile == "smoke" else 35
    for epoch in range(1, max_epochs + 1):
        model.train()
        loss_sum = 0.0
        for batch in torch.randperm(len(fit)).split(64):
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(x_fit[batch]), targets[batch])
            loss.backward()
            optimizer.step()
            loss_sum += loss.item() * len(batch)
        model.eval()
        winners, _ = top_predictions(model, x_cal)
        hits = sum(labels[w] in examples[i]["labels"] for w, i in zip(winners, cal))
        history.append(dict(epoch=epoch, fit_loss=loss_sum / len(fit), calibration_top1=hits / len(cal)))
        if hits > best_hits:
            best_hits, best_epoch = hits, epoch
            best_state = copy.deepcopy(model.state_dict())
        if epoch - best_epoch >= 6:
            break
    model.load_state_dict(best_state)
    model.eval()
    winners, gaps = top_predictions(model, x_cal)
    correct = [labels[w] in examples[i]["labels"] for w, i in zip(winners, cal)]
    min_support = 3 if profile == "smoke" else 20
    threshold, curve = calibrate(gaps, correct, min_support)
    summary = dict(seed=seed, profile=profile, labels=labels, feature_dim=features.shape[1],
                   best_epoch=best_epoch, threshold=threshold, min_support=min_support,
                   target_top1_accuracy=.90, fit_pairs=len(fit), calibration_pairs=len(cal),
                   fit_ids=sorted({examples[i]["id"] for i in fit}),
                   calibration_ids=sorted({examples[i]["id"] for i in cal}),
                   calibration_curve=curve, history=history)
    return model, summary


def predict(baseline, pairs, features, model, summary):
    """Use review features and B tuples, without dev labels."""
    labels, threshold = summary["labels"], summary["threshold"]
    represented = set(labels)
    winners, gaps = top_predictions(model, features)
    scores = {(row["id"], row["aspect"], row["opinion"]): (labels[w], gap)
              for row, w, gap in zip(pairs, winners, gaps)}
    revised, changes, reasons = [], [], Counter()
    for row in baseline:
        counts = Counter(pair_key(q) for q in row["Quadruplet"])
        quads = []
        for quad in row["Quadruplet"]:
            key = pair_key(quad)
            old = quad["Category"]
            label, gap = scores[(row["ID"], *key)]
            if counts[key] > 1:
                reason = "multiple_categories_for_pair"
            elif old not in represented:
                reason = "original_label_unseen_in_fit"
            elif label == old:
                reason = "agrees_with_b"
            elif threshold is None or gap < threshold:
                reason = "below_threshold"
            else:
                reason = "changed"
                changes.append(dict(id=row["ID"], aspect=key[0], opinion=key[1], before=old, after=label, margin=gap))
            quads.append({**quad, "Category": label if reason == "changed" else old})
            reasons[reason] += 1
        revised.append({**row, "Quadruplet": quads})
    return revised, changes, dict(reasons)


def check_invariants(baseline, revised):
    if [r["ID"] for r in baseline] != [r["ID"] for r in revised]:
        raise ValueError("ID hoặc thứ tự các câu đã thay đổi.")
    for a, b in zip(baseline, revised):
        left, right = a["Quadruplet"], b["Quadruplet"]
        if len(left) != len(right) or any({**q, "Category": p["Category"]} != p for q, p in zip(left, right)):
            raise ValueError(f"Có thay đổi ngoài Category tại {a['ID']}.")


def classify_changes(gold, changes):
    answers = defaultdict(set)
    for row in gold:
        for q in row["Quadruplet"]:
            answers[row["ID"], *pair_key(q)].add(q["Category"].lower())
    outcomes = dict(fixed=0, harmed=0, still_wrong=0, both_valid=0, unmatched_pair=0)
    audited = []
    for change in changes:
        true = answers[change["id"], change["aspect"], change["opinion"]]
        before, after = change["before"].lower() in true, change["after"].lower() in true
        outcome = {(False, True): "fixed", (True, False): "harmed",
                   (True, True): "both_valid", (False, False): "still_wrong"}[before, after]
        if not true:
            outcome = "unmatched_pair"
        outcomes[outcome] += 1
        audited.append({**change, "gold_categories": sorted(true), "outcome": outcome})
    return audited, outcomes


def evaluate(scorer, directory, label, gold, predictions):
    pred_path = directory / "predictions" / f"{label}_dev.jsonl"
    write_rows(pred_path, predictions)
    process = subprocess.run([sys.executable, str(scorer), "-t", "3", "-g", str(directory / "gold_dev.jsonl"),
                              "-p", str(pred_path)], capture_output=True, text=True, encoding="utf-8",
                             errors="replace", env={**os.environ, "PYTHONHASHSEED": str(SEED)}, check=True)
    (directory / f"official_{label}.txt").write_text(process.stdout, encoding="utf-8")
    match = re.search(r"^Final Results:\s*(\{[^\r\n]+\})", process.stdout, re.MULTILINE)
    if not match:
        raise RuntimeError(f"Bộ chấm không trả kết quả: {process.stdout[-1000:]}")
    official = ast.literal_eval(match[1])
    pred_n = sum(len(r["Quadruplet"]) for r in predictions)
    gold_n = sum(len(r["Quadruplet"]) for r in gold)
    hit = pred_n - official["FP"]
    if hit != gold_n - official["FN"]:
        raise AssertionError("Bộ chấm và số bộ đầu vào cho TP khác nhau.")
    ao_hits = sum(len({pair_key(q) for q in p["Quadruplet"]} & {pair_key(q) for q in g["Quadruplet"]})
                  for p, g in zip(predictions, gold))
    return dict(cF1=official["cF1"], cPrecision=official["cPrecision"], cRecall=official["cRecall"],
                f1_aco=2 * hit / (gold_n + pred_n) if gold_n + pred_n else 0, correct_aco=hit,
                correct_ao=ao_hits, predicted=pred_n, gold=gold_n)


def publish(stage, parent, name):
    for number in range(1, 10000):
        path = parent / (name if number == 1 else f"{name}_r{number:02d}")
        if path.exists():
            continue
        try:
            stage.rename(path)
            return path
        except OSError as exc:
            if exc.errno not in (errno.EEXIST, errno.ENOTEMPTY):
                raise
    raise RuntimeError("Không thể tạo thư mục kết quả mới.")


def evaluate_run(data, model, training, output_root):
    domain, profile = data["domain"], training["profile"]
    baseline = data["baseline"][:16] if profile == "smoke" else data["baseline"]
    dev_ids = {r["ID"] for r in baseline}
    subset = [i for i, r in enumerate(data["dev"]) if r["id"] in dev_ids]
    pairs = [data["dev"][i] for i in subset]
    revised, changes, reasons = predict(baseline, pairs, data["features"]["dev"][subset], model, training)
    check_invariants(baseline, revised)
    gold = [data["gold"][r["ID"]] for r in baseline]
    audit, outcomes = classify_changes(gold, changes)
    parent = Path(output_root) / domain
    parent.mkdir(parents=True, exist_ok=True)
    name = f"{profile}_seed{training['seed']}"
    with tempfile.TemporaryDirectory(dir=parent) as work:
        stage = Path(work) / name
        (stage / "predictions").mkdir(parents=True)
        write_rows(stage / "gold_dev.jsonl", gold)
        b = evaluate(data["scorer"], stage, "b", gold, baseline)
        improved = evaluate(data["scorer"], stage, "b_category_repair", gold, revised)
        if improved["correct_aco"] - b["correct_aco"] != outcomes["fixed"] - outcomes["harmed"]:
            raise AssertionError("Số sửa đúng/hỏng khác chênh lệch số bộ A/C/O đúng.")
        anchor = {"laptop": (100, 31.05), "restaurant": (282, 67.17)}[domain]
        if profile == "full" and (b["correct_aco"], round(100 * b["cF1"], 2)) != anchor:
            raise ValueError(f"Điểm B {domain} khác mốc plain + BM25.")
        result = dict(domain=domain, profile=profile, split="dev", seed=training["seed"], reviews=len(gold),
                      b=b, b_category_repair=improved, changed=len(changes), outcomes=outcomes, decisions=reasons,
                      delta_cf1_points=100 * (improved["cF1"] - b["cF1"]),
                      delta_f1_aco_points=100 * (improved["f1_aco"] - b["f1_aco"]), invariants_passed=True)
        write_json(stage / "metrics.json", result)
        write_rows(stage / "category_changes.jsonl", audit)
        write_json(stage / "run_config.json", dict(training=training, inputs=data["manifest"],
                   scorer_sha256=SCORER_SHA, torch=str(torch.__version__), numpy=np.__version__))
        torch.save(dict(state_dict=model.state_dict(), labels=training["labels"], feature_version=FEATURE_VERSION,
                        feature_dim=training["feature_dim"], threshold=training["threshold"],
                        checkpoint_sha256=data["manifest"]["checkpoint_sha256"]), stage / "category_head.pt")
        with zipfile.ZipFile(stage / "dev_results.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
            for file in sorted(stage.rglob("*")):
                if file.is_file() and file.name != "dev_results.zip":
                    bundle.write(file, file.relative_to(stage))
        dest = publish(stage, parent, name)
    return dest, result
