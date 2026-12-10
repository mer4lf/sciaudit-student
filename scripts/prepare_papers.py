"""Convert the two selected ACL Anthology PDFs into full, page-linked blocks.

Usage: python scripts/prepare_papers.py
The PDFs are downloaded from the publisher; no claim-specific filtering is used.
Check tables and figures against the PDFs before submitting the data.
"""

import json
import re
import urllib.request
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parents[1]
PAPERS = [
    {
        "paper_id": "SCORE2025",
        "title": "SCORE: Systematic COnsistency and Robustness Evaluation for Large Language Models",
        "url": "https://aclanthology.org/2025.naacl-industry.39.pdf",
        "doi": "10.18653/v1/2025.naacl-industry.39",
        "authors": ["Grigor Nalbandyan", "Rima Shahbazyan", "Evelina Bakhturina"],
        "year": 2025,
    },
    {
        "paper_id": "PROMPT2025",
        "title": "Flaw or Artifact? Rethinking Prompt Sensitivity in Evaluating LLMs",
        "url": "https://aclanthology.org/2025.emnlp-main.1006.pdf",
        "doi": "10.18653/v1/2025.emnlp-main.1006",
        "authors": ["Andong Hua", "Kenan Tang", "Chenhe Gu", "Jindong Gu", "Eric Wong", "Yao Qin"],
        "year": 2025,
    },
]


def ordered_blocks(page):
    raw = [b for b in page.get_text("blocks") if b[6] == 0 and b[4].strip()]
    midpoint = page.rect.width / 2
    # ACL PDFs use two columns. Full-width headings and figures keep their y position.
    wide = [b for b in raw if b[0] < midpoint - 25 and b[2] > midpoint + 25]
    narrow = [b for b in raw if b not in wide]
    cuts = [-1] + sorted({(b[1] + b[3]) / 2 for b in wide}) + [page.rect.height + 1]
    result = []
    for lower, upper in zip(cuts, cuts[1:]):
        group = [b for b in narrow if lower < (b[1] + b[3]) / 2 < upper]
        left = sorted((b for b in group if (b[0] + b[2]) / 2 < midpoint), key=lambda b: (b[1], b[0]))
        right = sorted((b for b in group if (b[0] + b[2]) / 2 >= midpoint), key=lambda b: (b[1], b[0]))
        result.extend(left + right)
        result.extend(sorted((b for b in wide if (b[1] + b[3]) / 2 == upper), key=lambda b: b[0]))
    return result


def clean(text):
    text = text.replace("\u00ad", "").replace("\u00a0", " ")
    text = re.sub(r"-\n(?=[a-z])", "", text)
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def make_paper(meta):
    source_dir = ROOT / "sources"
    source_dir.mkdir(exist_ok=True)
    pdf_path = source_dir / f"{meta['paper_id']}.pdf"
    if not pdf_path.exists():
        urllib.request.urlretrieve(meta["url"], pdf_path)
    doc = pymupdf.open(pdf_path)
    blocks = []
    section = "Front matter"
    for page_number, page in enumerate(doc, 1):
        for item in ordered_blocks(page):
            value = clean(item[4])
            if not value or re.fullmatch(r"\d{3,5}", value):
                continue
            kind = "text"
            if re.match(r"^(Figure|Table)\s+\d+\s*[:.]", value):
                kind = "caption"
            elif re.match(r"^(?:\d+(?:\.\d+)?)\s+[A-Z][A-Za-z -]{2,75}$", value):
                kind = "heading"
                section = value
            elif len(value) < 70 and re.search(r"\d\s*[%.±]", value):
                kind = "table"
            block = {
                "bid": f"b{len(blocks) + 1:04d}",
                "kind": kind,
                "section": section,
                "page": page_number,
                "text": value,
            }
            if kind == "caption":
                block["label"] = value.split(":", 1)[0].split(".", 1)[0]
            blocks.append(block)
    output = {
        "paper_id": meta["paper_id"],
        "title": meta["title"],
        "source": {key: meta[key] for key in ("url", "doi", "authors", "year")},
        "blocks": blocks,
    }
    dest = ROOT / "data" / "papers" / f"{meta['paper_id']}.json"
    dest.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    print(f"{dest.relative_to(ROOT)}: {len(blocks)} blocks, {len(doc)} pages")


if __name__ == "__main__":
    for paper in PAPERS:
        make_paper(paper)
