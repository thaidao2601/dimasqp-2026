"""Refine Attribute using five distinct train reviews from the same domain and Entity."""

import argparse
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from refine_categories_by_frequency import pair_key, read_rows


ROOT = Path(__file__).resolve().parents[1]


def fields(text, aspect, opinion):
    # Field tags distinguish an opinion word from the same word in the review.
    return Counter(
        (field, token)
        for field, value in (("a", aspect), ("o", opinion), ("s", text))
        for token in re.findall(r"\w+", value.lower())
    )


def normalize(text):
    return " ".join(text.lower().split())


def train_index(rows):
    documents = defaultdict(list)
    for row in rows:
        text = normalize(row["Text"])
        tuples = {(*pair_key(q), q["Category"]) for q in row["Quadruplet"]}
        for aspect, opinion, category in sorted(tuples):
            if "null" in (aspect, opinion):
                continue
            entity, attribute = category.split("#")
            documents[entity].append((text, attribute, fields(text, aspect, opinion)))

    index = {}
    for entity, docs in documents.items():
        n = len(docs)
        avg_length = sum(terms.total() for _, _, terms in docs) / n
        doc_frequency = Counter(term for _, _, terms in docs for term in terms)
        postings = defaultdict(list)
        for i, (_, _, terms) in enumerate(docs):
            length_penalty = 1.2 * (0.25 + 0.75 * terms.total() / avg_length)
            for term, freq in terms.items():
                idf = math.log1p((n - doc_frequency[term] + 0.5) / (doc_frequency[term] + 0.5))
                postings[term].append((i, idf * 2.2 * freq / (freq + length_penalty)))
        index[entity] = docs, postings
    return index


def propose(text, quad, index, rng=None):
    original = quad["Category"]
    entity = original.split("#")[0]
    if entity not in index:
        return original
    docs, postings = index[entity]
    scores = Counter()
    for term in fields(text, *pair_key(quad)):
        weight = 1 if term[0] == "s" else 2
        for i, value in postings.get(term, ()):
            scores[i] += weight * value

    seen_texts = {normalize(text)}
    votes = Counter()
    candidates = [i for i, _ in scores.most_common()]
    if rng is not None:
        # Shuffle exactly the eligible tuples used by the retrieval condition.
        rng.shuffle(candidates)
    for i in candidates:
        source_text, attribute, _ = docs[i]
        if source_text in seen_texts:
            continue
        seen_texts.add(source_text)
        votes[attribute] += 1
        if votes.total() == 5:
            winner, count = votes.most_common(1)[0]
            return f"{entity}#{winner}" if count >= 4 else original
    return original


def refine_rows(rows, texts, index, rng=None):
    for row in rows:
        quads = row["Quadruplet"]
        counts = Counter(pair_key(q) for q in quads)
        refined = [{**q, "Category": propose(texts[row["ID"]], q, index, rng)}
                   if counts[pair_key(q)] == 1 else q for q in quads]
        yield {**row, "Quadruplet": refined}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", choices=("laptop", "restaurant"), default="laptop")
    parser.add_argument("--random-seed", type=int, help="Use random candidate order as a control")
    args = parser.parse_args()
    domain = args.domain
    inputs = ROOT / f"outputs/dimabsa/runs/{domain}_full_plain_seed42/predictions/B_{domain}_dev.jsonl"
    if domain == "laptop" and not inputs.is_file():
        inputs = ROOT / "outputs/midterm/laptop_full_seed42/predictions/B_laptop_dev.jsonl"
    rng = random.Random(args.random_seed) if args.random_seed is not None else None
    name = "attribute_bm25_dev.jsonl" if rng is None else f"attribute_random_{args.random_seed}_dev.jsonl"
    output = ROOT / "outputs/experiments/attribute_refinement" / domain / name
    index = train_index(read_rows(ROOT / f"data/raw/eng_{domain}_train_alltasks.jsonl"))
    texts = {row["ID"]: row["Text"] for row in read_rows(ROOT / f"data/raw/eng_{domain}_dev_task3.jsonl")}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as target:
        for row in refine_rows(read_rows(inputs), texts, index, rng):
            print(json.dumps(row, ensure_ascii=False), file=target)
