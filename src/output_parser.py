import re

ISSUE_TAGS = {
    "numerical_inconsistency",
    "unsupported_generalization",
    "evidence_missing_or_incomplete",
    "comparison_not_supported",
    "mismatched_experimental_conditions",
    "other",
}

VERDICTS = {"warranted", "overclaimed", "contradicted", "insufficient"}


def _line(text, label):
    match = re.search(rf"(?im)^\s*(?:[-*]\s*)?{re.escape(label)}\s*:\s*(.*?)\s*$", text)
    return match.group(1).strip(" `*_") if match else ""


def parse_prediction(text, instance_id):
    verdict_text = _line(text, "Verdict").lower()
    verdict = next((item for item in VERDICTS if re.search(rf"\b{item}\b", verdict_text)), "insufficient")
    confidence_text = _line(text, "Confidence")
    confidence_match = re.search(r"(?:0(?:\.\d+)?|1(?:\.0+)?)", confidence_text)
    confidence = float(confidence_match.group(0)) if confidence_match else 0.5

    evidence_text = _line(text, "Evidence IDs") or _line(text, "Evidence")
    eids = list(dict.fromkeys(re.findall(r"\bb\d{4,}\b", evidence_text)))
    tags_text = _line(text, "Issue tags")
    tags = [tag for tag in ISSUE_TAGS if re.search(rf"\b{re.escape(tag)}\b", tags_text)]
    rationale = _line(text, "Rationale") or _line(text, "Why") or text.strip()
    rationale = rationale[:300].strip()

    return {
        "instance_id": instance_id,
        "verdict": verdict,
        "confidence": confidence,
        "predicted_eids": eids,
        "issue_tags": tags,
        "rationale_short": rationale or "The model returned no rationale.",
    }


def parse_self_check(text, instance_id):
    result = parse_prediction(text, instance_id)
    changed = _line(text, "Changed").lower()
    result["changed"] = changed.startswith(("yes", "true", "да"))
    result["check_note"] = (_line(text, "Audit") or _line(text, "Check note") or "").strip()[:300]
    return result
