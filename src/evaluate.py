"""Evaluate a trained artifact with the held-out complaint split."""

import argparse
import json
from pathlib import Path
import tarfile

import joblib
from sklearn.metrics import accuracy_score, classification_report

from dataset import split_complaints
from gate import passes


def archive_member(archive, name):
    for member in archive.getmembers():
        if member.isfile() and member.name.removeprefix("./") == name:
            return archive.extractfile(member)
    raise ValueError(f"Missing {name} in model archive")


def score(labels, predictions):
    report = classification_report(labels, predictions, output_dict=True, zero_division=0)
    recalls = [report[label]["recall"] for label in sorted(set(labels))]
    return {"multiclass_classification_metrics": {
        "accuracy": {"value": accuracy_score(labels, predictions)},
        "macro_f1": {"value": report["macro avg"]["f1-score"]},
        "min_class_recall": {"value": min(recalls)},
    }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    with tarfile.open(args.model, "r:gz") as archive:
        with archive_member(archive, "complaint_classifier.joblib") as model_file:
            model = joblib.load(model_file)
        with archive_member(archive, "model-version.txt") as version_file:
            version = version_file.read().decode().strip()

    _, texts, _, labels = split_complaints(args.data)
    result = {"modelVersion": version, "test_count": len(labels), **score(labels, model.predict(texts))}
    result["gate_passed"] = passes(result)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
