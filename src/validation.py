import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def schema(kind):
    return json.loads((ROOT / "schemas" / f"{kind}.schema.json").read_text())


def validate(value, kind):
    Draft202012Validator(schema(kind)).validate(value)
    return value


def read_jsonl(path):
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if line.strip():
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{path}:{number}: {exc}") from exc


def check_prediction(prediction, paper):
    validate(prediction, "prediction")
    bids = {block["bid"] for block in paper["blocks"]}
    unknown = set(prediction["predicted_eids"]) - bids
    if unknown:
        raise ValueError(f"Unknown bid for {paper['paper_id']}: {sorted(unknown)}")
    return prediction
