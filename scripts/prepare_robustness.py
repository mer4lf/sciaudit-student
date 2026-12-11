"""Prepare 8 claims x 2 variants; author must check equivalence in approved solo format."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARAPHRASES = {
    "SCORE2025_01": "After the outlier prompt was excluded, prompt wording produced accuracy ranges of 1.5–10.6% on AGIEval and 1.3–15.2% on MMLU-Pro across the evaluated models.",
    "SCORE2025_02": "For the evaluated models on MMLU-Pro, changing the order of answer choices yielded accuracy changes of 4–13.5%.",
    "SCORE2025_04": "With non-greedy decoding on MMLU-Pro, Llama-3.1 405B had 83.3% consistency, and 73.4% of its predictions matched across every random seed.",
    "SCORE2025_06": "Only Llama-3.1 405B among the evaluated models had an aggregated accuracy range under 5% for all three datasets.",
    "PROMPT2025_01": "The experiments used twelve prompt templates for seven language models across six benchmarks.",
    "PROMPT2025_02": "For the open-source models on ARC-Challenge, cross-prompt average rank correlation rose from 0.30 under heuristics to 0.92 under LLM-as-a-Judge.",
    "PROMPT2025_04": "On MATH, heuristic scoring used symbolic simplification, normalized expressions, and equivalence checks and gave prompt-sensitivity results similar to LLM-as-a-Judge.",
    "PROMPT2025_06": "In the human study, each dataset contributed 50 sampled questions; one model answered each under 12 prompt templates, for 600 responses per dataset-model pair.",
}


def write(path, rows):
    path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))


def main():
    original = {x["instance_id"]: x for x in map(json.loads, (ROOT / "data/submission/inputs.jsonl").read_text().splitlines())}
    dest = ROOT / "data/robustness"
    (dest / "papers").mkdir(exist_ok=True)
    for pid in ("SCORE2025", "PROMPT2025"):
        paper = json.loads((ROOT / f"data/papers/{pid}.json").read_text())
        for block in paper["blocks"]:
            block["text"] = re.sub(r"\. +(?=[A-Z])", ".\n", block["text"])
        (dest / "papers" / f"{pid}_formatted.json").write_text(json.dumps(paper, ensure_ascii=False, indent=2) + "\n")
    old_inputs = {x["instance_id"]: x for x in map(json.loads, (dest / "inputs.jsonl").read_text().splitlines())} if (dest / "inputs.jsonl").exists() else {}
    old_manifest = {x["instance_id"]: x for x in map(json.loads, (dest / "manifest.jsonl").read_text().splitlines())} if (dest / "manifest.jsonl").exists() else {}
    inputs, manifest = [], []
    for iid, paraphrase in PARAPHRASES.items():
        base = original[iid]
        para = json.loads(json.dumps(base))
        para["instance_id"] = iid + "_para"
        para["claim"]["text"] = paraphrase
        fmt = json.loads(json.dumps(base))
        fmt["instance_id"] = iid + "_fmt"
        fmt["article_path"] = f"data/robustness/papers/{base['paper_id']}_formatted.json"
        for variant, kind in ((para, "claim_paraphrase"), (fmt, "article_formatting")):
            inputs.append(variant)
            record = {"instance_id": variant["instance_id"], "original_instance_id": iid,
                      "transformation": kind, "equivalence_review": "pending_author_check_solo"}
            if old_inputs.get(variant["instance_id"]) == variant:
                previous = old_manifest.get(variant["instance_id"], {})
                for key in ("equivalence_review", "technical_recheck", "review_date"):
                    if key in previous:
                        record[key] = previous[key]
            manifest.append(record)
    write(dest / "inputs.jsonl", inputs)
    write(dest / "manifest.jsonl", manifest)
    print(f"Prepared {len(inputs)} variants from {len(PARAPHRASES)} claims")


if __name__ == "__main__":
    main()
