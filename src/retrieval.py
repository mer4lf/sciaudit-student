"""Deterministic BM25 search over every paper block."""

import math
import re
from collections import Counter


def tokens(value):
    return re.findall(r"[a-z]+(?:[-.][a-z]+)*|\d+(?:[.,]\d+)?%?", value.lower())


def rank(claim, blocks, top_k=12):
    docs = [tokens(b["text"]) for b in blocks]
    query = set(tokens(claim))
    # Claims often spell numbers while papers use digits (e.g. "seven" vs "7").
    number_words = {
        "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
        "eleven": "11", "twelve": "12",
    }
    query.update(number_words[token] for token in tuple(query) if token in number_words)
    n = len(docs)
    average_length = sum(map(len, docs)) / max(n, 1)
    df = Counter(term for doc in docs for term in set(doc))
    results = []
    for block, doc in zip(blocks, docs):
        counts = Counter(doc)
        score = 0.0
        for term in query:
            if term in counts:
                idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
                tf = counts[term]
                score += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(doc) / max(average_length, 1)))
        results.append((score, block))
    results.sort(key=lambda item: (-item[0], item[1]["bid"]))
    return [{"bid": block["bid"], "score": round(score, 4), "text": block["text"], "page": block.get("page")}
            for score, block in results[:top_k]]
