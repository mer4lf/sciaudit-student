import json
from pathlib import Path

from src.validation import ROOT, validate


def load_paper(article_path):
    path = (ROOT / article_path).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError("article_path must stay inside the project")
    paper = validate(json.loads(path.read_text(encoding="utf-8")), "paper")
    bids = [b["bid"] for b in paper["blocks"]]
    if len(bids) != len(set(bids)):
        raise ValueError(f"Duplicate bid in {article_path}")
    return paper


def paper_text(paper):
    return "\n".join(
        f"[{b['bid']} | page {b.get('page', '?')} | {b.get('section', '?')} | {b['kind']}] {b['text']}"
        for b in paper["blocks"]
    )
