import json

from src.llm_client import ask_text
from src.output_parser import parse_prediction
from src.retrieval import rank
from src.validation import check_prediction


INSTRUCTIONS = """Assess the claim using only the supplied evidence blocks. Reply in exactly five short labeled lines: Verdict: warranted/overclaimed/contradicted/insufficient; Confidence: a number from 0 to 1; Evidence IDs: supplied block IDs or none; Issue tags: allowed tag(s) or none; Rationale: one sentence under 25 words. Allowed tags: numerical_inconsistency, unsupported_generalization, evidence_missing_or_incomplete, comparison_not_supported, mismatched_experimental_conditions, other. No JSON, analysis, or extra text."""


def predict(instance, paper):
    # The local 4B model has a 4K context. BM25 selects from the full paper
    # without using gold evidence so the request fits on modest hardware.
    candidates = rank(instance["claim"]["text"], paper["blocks"], top_k=12)
    context = [{"bid": block["bid"], "page": block["page"], "text": block["text"]} for block in candidates]
    text, meta = ask_text(INSTRUCTIONS, json.dumps({"instance_id": instance["instance_id"], "claim": instance["claim"]["text"], "article_blocks": context}, ensure_ascii=False))
    prediction = parse_prediction(text, instance["instance_id"])
    return check_prediction(prediction, paper), {"llm": meta, "context_blocks": len(context), "retrieval": candidates}
