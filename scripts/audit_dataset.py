"""Audit official DimASQP English train/dev files without loading test labels."""

from collections import Counter
import json
import math
from pathlib import Path
from statistics import mean, pstdev


ROOT = Path(__file__).resolve().parents[1]
DOMAINS = ("laptop", "restaurant")


def normalize(text):
    return " ".join(text.casefold().split())


def is_explicit(quad):
    return all(quad[key].strip().upper() != "NULL" for key in ("Aspect", "Opinion"))


def audit(path):
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    cats = Counter()
    explicit_cats = Counter()
    counts = Counter()
    va = []
    lengths = []
    for row in rows:
        assert isinstance(row["ID"], str) and isinstance(row["Text"], str)
        quads = row["Quadruplet"]
        assert isinstance(quads, list)
        lengths.append(len(row["Text"].split()))
        counts["sentences_with_multiple_tuples"] += len(quads) > 1
        explicit = [q for q in quads if is_explicit(q)]
        counts["sentences_with_multiple_explicit_tuples"] += len(explicit) > 1
        counts["sentences_without_explicit_tuple"] += not explicit
        counts["explicit_tuples"] += len(explicit)
        counts["tuples"] += len(quads)
        seen = set()
        for q in quads:
            assert all(isinstance(q[k], str) for k in ("Aspect", "Category", "Opinion", "VA"))
            cats[q["Category"]] += 1
            counts["tuples_with_null"] += not is_explicit(q)
            for field in ("Aspect", "Opinion"):
                counts[f"null_{field.lower()}"] += q[field].strip().upper() == "NULL"
            values = tuple(map(float, q["VA"].split("#")))
            assert len(values) == 2
            assert all(math.isfinite(x) and 1 <= x <= 9 for x in values)
            key = (q["Aspect"].casefold(), q["Category"].casefold(), q["Opinion"].casefold())
            counts["duplicate_categorical_tuples"] += key in seen
            counts["duplicate_explicit_categorical_tuples"] += key in seen and is_explicit(q)
            seen.add(key)
            if not is_explicit(q):
                continue
            explicit_cats[q["Category"]] += 1
            va.append(values)
            for field in ("Aspect", "Opinion"):
                counts[f"explicit_{field.lower()}_not_exact_substring"] += q[field] not in row["Text"]
                counts[f"explicit_{field.lower()}_not_casefold_substring"] += q[field].casefold() not in row["Text"].casefold()
    ids = [r["ID"] for r in rows]
    texts = Counter(normalize(r["Text"]) for r in rows)
    result = {
        "file": path.name,
        "sentences": len(rows),
        "duplicate_ids": len(ids) - len(set(ids)),
        "duplicate_normalized_text_rows": sum(n - 1 for n in texts.values()),
        **dict(counts),
        "categories_raw": len(cats),
        "categories_explicit": len(explicit_cats),
        "explicit_category_counts": dict(explicit_cats.most_common()),
        "explicit_categories_with_at_most_10_tuples": sum(n <= 10 for n in explicit_cats.values()),
        "whitespace_words_max": max(lengths),
        "whitespace_words_p95": sorted(lengths)[math.ceil(0.95 * len(lengths)) - 1],
        "valence_mean_explicit": round(mean(v for v, a in va), 4),
        "arousal_mean_explicit": round(mean(a for v, a in va), 4),
        "valence_std_explicit": round(pstdev(v for v, a in va), 4),
        "arousal_std_explicit": round(pstdev(a for v, a in va), 4),
    }
    return result, rows


def main():
    summary = {}
    table = []
    for domain in DOMAINS:
        train, train_rows = audit(ROOT / "data" / "raw" / f"eng_{domain}_train_alltasks.jsonl")
        dev, dev_rows = audit(ROOT / "data" / "raw" / f"eng_{domain}_dev_task3.jsonl")
        train_texts = {normalize(r["Text"]) for r in train_rows}
        train_ids = {r["ID"] for r in train_rows}
        unseen = sorted(set(dev["explicit_category_counts"]) - set(train["explicit_category_counts"]))
        raw_train_categories = {q["Category"] for row in train_rows for q in row["Quadruplet"]}
        summary[domain] = {
            "train": train,
            "dev": dev,
            "dev_rows_with_text_in_train": sum(normalize(r["Text"]) in train_texts for r in dev_rows),
            "dev_ids_in_train": sum(r["ID"] in train_ids for r in dev_rows),
            "explicit_dev_categories_unseen_in_explicit_train": unseen,
            "dev_categories_unseen_in_raw_train": sorted(set(dev["explicit_category_counts"]) - raw_train_categories),
        }
        for split, s in (("train", train), ("dev", dev)):
            table.append(f"| {domain} | {split} | {s['sentences']} | {s['tuples']} | {s['tuples_with_null']} | {s['explicit_tuples']} | {s['categories_explicit']} | {s['sentences_with_multiple_explicit_tuples']} |")
    reports = ROOT / "reports" / "data_audit"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "train_dev.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# Audit dữ liệu phục vụ đề xuất pipeline",
        "",
        "Chỉ đọc bốn file train/dev từ manifest; không tải hoặc đọc test. Category, VA và số câu nhiều tuple dưới đây tính trên các tuple có Aspect/Opinion khác NULL khi có ghi explicit.",
        "",
        "| Domain | Split | Câu | Tuple gốc | Tuple có NULL | Tuple explicit | Category explicit | Câu nhiều tuple explicit |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        *table,
        "",
        "NULL được nhận diện bằng so sánh chuỗi không phân biệt hoa/thường sau strip. Trùng văn bản dùng casefold và gộp whitespace; chưa có kiểm tra trùng ngữ nghĩa. Độ dài là số từ tách bằng whitespace, không phải token của mô hình.",
        "",
    ]
    for domain, data in summary.items():
        s = data["train"]
        lines.extend([
            f"## {domain}", "",
            f"- Category train explicit có <=10 tuple: {s['explicit_categories_with_at_most_10_tuples']} / {s['categories_explicit']}.",
            f"- Câu train không còn tuple sau lọc NULL: {s['sentences_without_explicit_tuple']}.",
            f"- VA trung bình train explicit: V={s['valence_mean_explicit']}, A={s['arousal_mean_explicit']}.",
            f"- Độ lệch chuẩn VA train explicit: V={s['valence_std_explicit']}, A={s['arousal_std_explicit']}.",
            f"- Dev có văn bản trùng train sau chuẩn hóa: {data['dev_rows_with_text_in_train']}.",
            f"- ID dev xuất hiện ở train: {data['dev_ids_in_train']}.",
            f"- Category explicit dev chưa thấy trong train explicit: {data['explicit_dev_categories_unseen_in_explicit_train']}.",
            "",
        ])
    (reports / "train_dev.md").write_text("\n".join(lines), encoding="utf-8")
    # Compact stdout; detailed category frequencies remain in the JSON artifact.
    for domain, d in summary.items():
        text_summary = {k: v for k, v in d.items() if k not in ("train", "dev")}
        for split in ("train", "dev"):
            text_summary[split] = {k: v for k, v in d[split].items() if k != "explicit_category_counts"}
        print(json.dumps({domain: text_summary}, ensure_ascii=False))


if __name__ == "__main__":
    main()
