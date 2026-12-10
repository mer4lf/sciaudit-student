import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.validation import read_jsonl

FILES = ["paper_sources", "inputs", "manual", "llm_raw", "llm_corrected", "agent_raw", "agent_corrected", "reviews", "final_annotations"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/submission")
    parser.add_argument("--solo", action="store_true", help="Approved individual format: do not require peer reviews")
    args = parser.parse_args()
    folder = Path(args.data_dir)
    counts = {}
    for stem in FILES:
        path = folder / f"{stem}.jsonl"
        if not path.exists():
            counts[stem] = "MISSING"
        else:
            counts[stem] = len(list(read_jsonl(path)))
    for stem, count in counts.items():
        print(f"{stem}: {count}")
    expected = counts["inputs"]
    if not isinstance(expected, int) or expected < 12:
        raise SystemExit("Need at least 12 claims for this two-paper project")
    required = [name for name in FILES[2:] if name != "reviews" or not args.solo]
    incomplete = [name for name in required if counts[name] != expected]
    if incomplete:
        raise SystemExit("Incomplete: " + ", ".join(incomplete))
    if args.solo:
        print("Peer reviews waived by approved individual format; document the exception in the report")


if __name__ == "__main__":
    main()
