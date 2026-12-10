"""Separate claim analysis, full-paper retrieval, verification and self-check."""

import json
import re

from src.llm_client import ask_json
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
    candidates = rank(claim, paper["blocks"], top_k=18)
    context = [{"bid": c["bid"], "page": c["page"], "text": c["text"]} for c in candidates]
    answer, answer_meta = ask_json(
        f"Verify the claim using only supplied candidate blocks. Valid verdicts: {VERDICTS}. Valid issue_tags: {TAGS}. Return JSON with verdict, confidence, predicted_eids, issue_tags, rationale_short. If the evidence is insufficient, say what was searched and what is missing.",
        json.dumps({"claim": claim, "claim_analysis": analysis, "candidates": context}, ensure_ascii=False),
    )
    answer["instance_id"] = instance["instance_id"]
    candidate_ids = {c["bid"] for c in candidates}
    cited_ids = [bid for bid in answer.get("predicted_eids", []) if bid in candidate_ids]
    cited = [c for c in context if c["bid"] in cited_ids]
    claim_numbers = re.findall(r"\d+(?:[.,]\d+)?%?", claim)
    cited_numbers = re.findall(r"\d+(?:[.,]\d+)?%?", " ".join(c["text"] for c in cited))
    check, check_meta = ask_json(
        f"Independently audit the proposed scientific verdict. Confirm the cited IDs exist in the supplied blocks, verify numbers and scope, and revise when needed. Valid verdicts: {VERDICTS}. Valid issue_tags: {TAGS}. Return JSON with verdict, confidence, predicted_eids, issue_tags, rationale_short, changed (boolean), check_note (string). Use only supplied article blocks.",
        json.dumps({"claim": claim, "first_answer": answer, "candidates": context, "claim_numbers": claim_numbers, "cited_numbers": cited_numbers}, ensure_ascii=False),
    )
    check["instance_id"] = instance["instance_id"]
    final = {k: check[k] for k in ("instance_id", "verdict", "confidence", "predicted_eids", "issue_tags", "rationale_short")}
    if not set(final["predicted_eids"]).issubset(candidate_ids):
        raise ValueError("Self-check cited a block outside the retrieved candidates")
    check_prediction(final, paper)
    log = {"instance_id": instance["instance_id"], "analysis": analysis, "candidates": candidates,
           "first_answer": answer, "self_check": check,
           "calls": [answer_meta, check_meta]}
    return final, log
