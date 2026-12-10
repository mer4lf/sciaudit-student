import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.paper_loader import load_paper
from src.validation import check_prediction, read_jsonl, validate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--kind", choices=["paper", "input", "prediction", "annotation", "review"], required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--inputs")
    args = parser.parse_args()
    kind = args.kind
    rows = [load_paper(args.path)] if kind == "paper" else list(read_jsonl(args.path))
    schema_kind = {"input": "claim_input", "prediction": "prediction", "annotation": "student_annotation", "review": "review"}.get(kind)
    if schema_kind:
        for row in rows:
            validate(row, schema_kind)
    ids = [row.get("instance_id") for row in rows] if kind != "paper" else []
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate instance_id")
    if kind == "prediction":
        if not args.inputs:
            raise ValueError("--inputs is required for prediction validation")
        inputs = {x["instance_id"]: x for x in read_jsonl(args.inputs)}
        for row in rows:
            check_prediction(row, load_paper(inputs[row["instance_id"]]["article_path"]))
    print(f"Valid {kind}: {len(rows)} record(s)")


if __name__ == "__main__":
    main()
