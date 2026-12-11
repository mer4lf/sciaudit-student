"""Separate claim analysis, full-paper retrieval, verification and self-check."""

import json
import re

from src.llm_client import ask_text
from src.output_parser import parse_prediction, parse_self_check
from src.retrieval import rank
from src.validation import check_prediction

VERDICTS = "warranted, overclaimed, contradicted, insufficient"
TAGS = "numerical_inconsistency, unsupported_generalization, evidence_missing_or_incomplete, comparison_not_supported, mismatched_experimental_conditions, other"


def predict(instance, paper):
    claim = instance["claim"]["text"]
    analysis = {
        "numbers": re.findall(r"\d+(?:[.,]\d+)?%?", claim),
        "named_terms": re.findall(r"\b[A-Z][A-Za-z0-9.-]{2,}\b", claim),
        "comparison": bool(re.search(r"\b(?:higher|lower|more|less|than|versus|compared)\b", claim, re.I)),
    }
    candidates = rank(claim, paper["blocks"], top_k=12)
    context = [{"bid": c["bid"], "page": c["page"], "text": c["text"]} for c in candidates]
    answer_text, answer_meta = ask_text(
        f"Verify the claim using only supplied candidate blocks. Reply in five short labeled lines: Verdict: one of {VERDICTS}; Confidence: number from 0 to 1; Evidence IDs: supplied block IDs or none; Issue tags: use only {TAGS} or none; Rationale: one sentence under 25 words. Do not output JSON or analysis.",
        json.dumps({"claim": claim, "claim_analysis": analysis, "candidates": context}, ensure_ascii=False),
    )
    answer = parse_prediction(answer_text, instance["instance_id"])
    candidate_ids = {c["bid"] for c in candidates}
    cited_ids = [bid for bid in answer.get("predicted_eids", []) if bid in candidate_ids]
    cited = [c for c in context if c["bid"] in cited_ids]
    claim_numbers = re.findall(r"\d+(?:[.,]\d+)?%?", claim)
    cited_numbers = re.findall(r"\d+(?:[.,]\d+)?%?", " ".join(c["text"] for c in cited))
    check_text, check_meta = ask_text(
        f"Independently audit the proposed scientific verdict against the supplied blocks. Confirm the cited IDs exist, verify all numbers and scope, and correct the verdict if needed. Reply in six short labeled lines: Verdict: one of {VERDICTS}; Confidence: number 0 to 1; Evidence IDs: supplied IDs or none; Issue tags: use only {TAGS} or none; Rationale: one sentence under 25 words; Changed: yes/no; Audit: one short sentence. No JSON or analysis.",
        json.dumps({"claim": claim, "first_answer": answer, "candidates": context, "claim_numbers": claim_numbers, "cited_numbers": cited_numbers}, ensure_ascii=False),
    )
    check = parse_self_check(check_text, instance["instance_id"])
    final = {k: check[k] for k in ("instance_id", "verdict", "confidence", "predicted_eids", "issue_tags", "rationale_short")}
    if not set(final["predicted_eids"]).issubset(candidate_ids):
        raise ValueError("Self-check cited a block outside the retrieved candidates")
    check_prediction(final, paper)
    log = {"instance_id": instance["instance_id"], "analysis": analysis, "candidates": candidates,
           "first_answer": answer, "self_check": check,
           "calls": [answer_meta, check_meta]}
    return final, log
