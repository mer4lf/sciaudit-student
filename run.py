import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from src import agent, baseline
from src.paper_loader import load_paper
from src.validation import ROOT, read_jsonl, validate


def main():
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--method", choices=["baseline", "agent"], required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--resume", action="store_true", help="Append only missing instances to a partial raw output")
    args = parser.parse_args()
    instances = list(read_jsonl(args.input))
    for instance in instances:
        validate(instance, "claim_input")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    existing = list(read_jsonl(output)) if output.exists() else []
    if existing and not args.resume:
        parser.error("Raw output already contains results; use --resume to continue without overwriting")
    completed = {row["instance_id"] for row in existing}
    if len(completed) != len(existing):
        raise ValueError("Duplicate instance_id in existing output")
    if completed - {row["instance_id"] for row in instances}:
        raise ValueError("Existing output contains an instance absent from --input")
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    with output.open("a" if args.resume else "w", encoding="utf-8") as handle:
        for instance in instances:
            if instance["instance_id"] in completed:
                continue
            paper = load_paper(instance["article_path"])
            if paper["paper_id"] != instance["paper_id"]:
                raise ValueError("Input paper_id does not match article_path")
            result, log = (baseline.predict if args.method == "baseline" else agent.predict)(instance, paper)
            handle.write(json.dumps(result, ensure_ascii=False) + "\n")
            (logs / f"{args.method}_{instance['instance_id']}.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n")
            print(instance["instance_id"], result["verdict"])


if __name__ == "__main__":
    main()
