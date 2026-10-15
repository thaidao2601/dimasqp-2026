"""Refine B's Category predictions from explicit training tuples for the same domain."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def read_rows(path):
    with path.open(encoding="utf-8-sig") as source:
        for line in source:
            if line.strip():
                yield json.loads(line)


def pair_key(quad):
    return quad["Aspect"].lower(), quad["Opinion"].lower()


def category_counts(rows):
    pairs = defaultdict(Counter)
    aspects = defaultdict(Counter)
    for row in rows:
        # Count a repeated annotation once per key, category and review.
        triples = {(*pair_key(q), q["Category"]) for q in row["Quadruplet"]}
        explicit = {(a, o, c) for a, o, c in triples if "null" not in (a, o)}
        for a, o, c in explicit:
            pairs[a, o][c] += 1
        for a, c in {(a, c) for a, _, c in explicit}:
            aspects[a][c] += 1
    return pairs, aspects


def dominant_category(counts):
    if counts:
        category, support = counts.most_common(1)[0]
        if support >= 3 and support / counts.total() >= 0.8:
            return category
    return None


def refine(row, pairs, aspects):
    frequencies = Counter(pair_key(q) for q in row["Quadruplet"])
    quads = []
    for quad in row["Quadruplet"]:
        key = pair_key(quad)
        category = quad["Category"]
        # Two categories can legitimately share a pair. Preserve that distinction.
        if frequencies[key] == 1:
            category = (dominant_category(pairs.get(key))
                        or dominant_category(aspects.get(key[0])) or category)
        quads.append({**quad, "Category": category})
    return {**row, "Quadruplet": quads}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("train", type=Path, help="Labeled train JSONL")
    parser.add_argument("predictions", type=Path, help="B predictions JSONL")
    parser.add_argument("output", type=Path, help="Separate output JSONL")
    args = parser.parse_args()
    if args.output.resolve() in {args.train.resolve(), args.predictions.resolve()}:
        parser.error("Choose a separate output path.")
    pairs, aspects = category_counts(read_rows(args.train))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as target:
        for row in read_rows(args.predictions):
            refined = refine(row, pairs, aspects)
            print(json.dumps(refined, ensure_ascii=False), file=target)
