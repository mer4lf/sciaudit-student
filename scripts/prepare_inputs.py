"""Write claim inputs and bibliography for the selected two-paper project."""

import json
from pathlib import Path

from prepare_papers import PAPERS

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "submission"

CLAIMS = {
    "SCORE2025": [
        ("Across the evaluated models, changing prompt wording changed accuracy by 1.5–10.6% on AGIEval and 1.3–15.2% on MMLU-Pro after excluding the outlier prompt.", "numerical_performance", "§4.1 Prompt Robustness, PDF pages 4–5"),
        ("Reordering answer choices changed accuracy by 4–13.5% on MMLU-Pro in the evaluated models.", "robustness", "§4.2 Choice Order Robustness, PDF page 5"),
        ("In the choice-order experiment, Llama-3.1 70B and Llama-3 70B both had a 76% consistency rate, while Llama-3.1 70B had 9.6% higher mean accuracy.", "comparison", "§4.2 Choice Order Robustness, PDF page 5"),
        ("Under non-greedy inference on MMLU-Pro, Llama-3.1 405B reached an 83.3% consistency rate, while 73.4% of its predictions were identical across all seeds.", "robustness", "§4.3 Non-Greedy Inference, PDF page 5"),
        ("Under non-greedy inference, Qwen-2 7B had the highest consistency rates on AGIEval and MMLU-Pro, at 95.8% and 92.5%, respectively, among the evaluated models.", "comparison", "§4.3 Non-Greedy Inference, PDF page 5"),
        ("In the aggregated analysis, Llama-3.1 405B was the only evaluated model with an accuracy range below 5% on all three datasets.", "robustness", "§4.4 Aggregated Analysis, PDF page 6"),
    ],
    "PROMPT2025": [
        ("The study evaluated seven language models on six benchmarks using twelve prompt templates.", "experimental_setup", "Abstract, PDF page 1"),
        ("On ARC-Challenge, average rank correlation across prompts among open-source models increased from 0.30 with heuristic evaluation to 0.92 with LLM-as-a-Judge.", "comparison", "§3.2, PDF page 4"),
        ("For Gemma-2 on ARC-Challenge, the reported standard deviation across prompt templates was 0.28 under heuristic evaluation and 0.005 under LLM-as-a-Judge.", "numerical_performance", "§3.2, PDF page 4"),
        ("For MATH, the heuristic evaluation used symbolic simplification, expression normalization, and equivalence checking, and produced prompt-sensitivity results comparable to LLM-as-a-Judge.", "comparison", "§3.2, PDF page 4"),
        ("On SimpleQA, the study reported average rank correlation 0.8121 across twelve prompt templates using LLM-as-a-Judge.", "robustness", "§3.2, PDF page 4"),
        ("For each benchmark in the human-annotation study, the authors sampled 50 questions and evaluated answers from one model under all 12 prompt templates, yielding 600 answers per dataset-model pair.", "human_study", "§4, PDF page 5"),
    ],
}


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


def main():
    sources, inputs = [], []
    for meta in PAPERS:
        pid = meta["paper_id"]
        sources.append({
            "paper_id": pid,
            "title": meta["title"],
            "source": meta["url"],
            "doi": meta["doi"],
            "authors": meta["authors"],
            "year": meta["year"],
            "version": "ACL Anthology publisher PDF, accessed 2026-12-10",
        })
        for i, (text, claim_type, source_location) in enumerate(CLAIMS[pid], 1):
            inputs.append({
                "instance_id": f"{pid}_{i:02d}",
                "paper_id": pid,
                "article_path": f"data/papers/{pid}.json",
                "claim": {
                    "text": text,
                    "claim_type": claim_type,
                    "source_location": source_location,
                },
            })
    write_jsonl(DEST / "paper_sources.jsonl", sources)
    write_jsonl(DEST / "inputs.jsonl", inputs)
    print(f"Wrote {len(inputs)} claims from {len(sources)} papers")


if __name__ == "__main__":
    main()
