"""Find the generated block ID for a passage found in a paper PDF."""

import argparse
import json
import re
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(r"-\s+", "", value)
    return " ".join(value.split())


def main() -> None:
    parser = argparse.ArgumentParser(description="Найти ID блока по цитате из PDF")
    parser.add_argument("--paper", required=True, choices=("PROMPT2025", "SCORE2025"))
    parser.add_argument("--query", required=True, help="Короткая дословная цитата из PDF")
    args = parser.parse_args()

    if not args.query.strip():
        parser.error("--query не может быть пустым")

    path = ROOT / "data" / "papers" / f"{args.paper}.json"
    blocks = json.loads(path.read_text(encoding="utf-8"))["blocks"]
    query = normalize(args.query)
    matches = [block for block in blocks if query in normalize(block["text"])]

    if not matches:
        words = set(re.findall(r"\w+", query))
        ranked = sorted(
            blocks,
            key=lambda block: len(words & set(re.findall(r"\w+", normalize(block["text"])))),
            reverse=True,
        )
        matches = ranked[:3]
        print("Точного совпадения нет. Похожие блоки (проверьте по PDF):")

    for block in matches:
        excerpt = block["text"][:350].replace("\n", " ")
        suffix = "…" if len(block["text"]) > 350 else ""
        print(f"{block['bid']} | стр. {block['page']} | {block['section']}")
        print(f"  {excerpt}{suffix}")


if __name__ == "__main__":
    main()
