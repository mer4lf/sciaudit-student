import json

from src.llm_client import ask_json
from src.paper_loader import paper_text
from src.validation import check_prediction


INSTRUCTIONS = """You verify one scientific claim using only the supplied article. Search the article yourself. Choose exactly one verdict: warranted, overclaimed, contradicted, insufficient. Cite existing block IDs. Check numbers, experimental conditions and scope. Output instance_id, verdict, confidence (0 to 1), predicted_eids (array), issue_tags (array; allowed: numerical_inconsistency, unsupported_generalization, evidence_missing_or_incomplete, comparison_not_supported, mismatched_experimental_conditions, other), rationale_short. Do this in one pass."""


def predict(instance, paper):
    raw, meta = ask_json(INSTRUCTIONS, json.dumps({"instance_id": instance["instance_id"], "claim": instance["claim"]["text"], "article": paper_text(paper)}, ensure_ascii=False))
    raw["instance_id"] = instance["instance_id"]
    return check_prediction(raw, paper), {"llm": meta, "context_blocks": len(paper["blocks"])}
