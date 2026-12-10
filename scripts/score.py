import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.validation import read_jsonl


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gold", required=True)
    parser.add_argument("--pred", required=True)
    args = parser.parse_args()
    gold = {row["instance_id"]: row for row in read_jsonl(args.gold)}
    predictions = {row["instance_id"]: row for row in read_jsonl(args.pred)}
    if not gold:
        raise SystemExit("No verified final annotations to score")
    if set(gold) != set(predictions):
        raise SystemExit("Gold and prediction instance IDs differ")
    tp = fp = fn = correct = 0
    errors = Counter()
    for key, actual in gold.items():
        prediction = predictions[key]
        expected_evidence = set(actual["supporting_eids"])
        found_evidence = set(prediction["predicted_eids"])
        tp += len(expected_evidence & found_evidence)
        fp += len(found_evidence - expected_evidence)
        fn += len(expected_evidence - found_evidence)
        if actual["verdict"] == prediction["verdict"]:
            correct += 1
        else:
            errors[(actual["verdict"], prediction["verdict"])] += 1
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    print(f"Evidence precision: {tp}/{tp+fp} = {precision:.3f}")
    print(f"Evidence recall: {tp}/{tp+fn} = {recall:.3f}")
    print(f"Verdict accuracy: {correct}/{len(gold)} = {correct/len(gold):.3f}")
    classes = ["warranted", "overclaimed", "contradicted", "insufficient"]
    f1s = []
    for label in classes:
        true_positive = sum(gold[key]["verdict"] == label and predictions[key]["verdict"] == label for key in gold)
        false_positive = sum(gold[key]["verdict"] != label and predictions[key]["verdict"] == label for key in gold)
        false_negative = sum(gold[key]["verdict"] == label and predictions[key]["verdict"] != label for key in gold)
        if true_positive + false_positive + false_negative:
            f1s.append(2 * true_positive / (2 * true_positive + false_positive + false_negative))
    print(f"Macro-F1 over observed classes: {sum(f1s)/len(f1s):.3f}" if f1s else "Macro-F1: undefined")
    print("Verdict errors:", dict(errors))


if __name__ == "__main__":
    main()
