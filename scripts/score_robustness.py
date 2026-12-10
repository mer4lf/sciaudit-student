import argparse
import json
from pathlib import Path


def rows(path):
    return {x["instance_id"]: x for x in map(json.loads, Path(path).read_text().splitlines())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--original", default="data/submission/agent_raw.jsonl")
    parser.add_argument("--variants", default="data/robustness/predictions.jsonl")
    parser.add_argument("--manifest", default="data/robustness/manifest.jsonl")
    parser.add_argument("--gold", default="data/submission/final_annotations.jsonl")
    args = parser.parse_args()
    original, variants, gold = rows(args.original), rows(args.variants), rows(args.gold)
    manifest = list(map(json.loads, Path(args.manifest).read_text().splitlines()))
    if not manifest or any(m["instance_id"] not in variants or m["original_instance_id"] not in original for m in manifest):
        raise SystemExit("Missing predictions for one or more robustness cases")
    for kind in ("claim_paraphrase", "article_formatting"):
        selected = [m for m in manifest if m["transformation"] == kind]
        same_verdict = sum(original[m["original_instance_id"]]["verdict"] == variants[m["instance_id"]]["verdict"] for m in selected)
        same_evidence = sum(set(original[m["original_instance_id"]]["predicted_eids"]) == set(variants[m["instance_id"]]["predicted_eids"]) for m in selected)
        before = sum(original[m["original_instance_id"]]["verdict"] == gold[m["original_instance_id"]]["verdict"] for m in selected)
        after = sum(variants[m["instance_id"]]["verdict"] == gold[m["original_instance_id"]]["verdict"] for m in selected)
        n = len(selected)
        print(f"{kind}: same verdict {same_verdict}/{n}; same evidence {same_evidence}/{n}; accuracy before {before}/{n}; after {after}/{n}")


if __name__ == "__main__":
    main()
