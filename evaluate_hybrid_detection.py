
import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent

REPORT_PATH = (
    PROJECT_ROOT
    / "data"
    / "reports"
    / "hybrid_quality_report.csv"
)

MANIFEST_CANDIDATES = [
    PROJECT_ROOT / "data" / "error_manifest.json",
    PROJECT_ROOT / "data" / "corrupted" / "error_manifest.json",
    PROJECT_ROOT / "error_manifest.json",
]


def find_manifest():
    for path in MANIFEST_CANDIDATES:
        if path.exists():
            return path

    raise FileNotFoundError(
        "error_manifest.json was not found. "
        "Check its location and update MANIFEST_CANDIDATES."
    )


def calculate_metrics(expected_ids, detected_ids):

    tp = len(expected_ids & detected_ids)
    fp = len(detected_ids - expected_ids)
    fn = len(expected_ids - detected_ids)

    precision = (
        tp / (tp + fp)
        if tp + fp > 0 else 0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn > 0 else 0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall > 0 else 0
    )

    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
    }


def main():

    print("=" * 60)
    print("HYBRID DETECTION EVALUATION")
    print("=" * 60)

    manifest_path = find_manifest()

    with open(
        manifest_path,
        "r",
        encoding="utf-8",
    ) as file:
        manifest = json.load(file)

    report = pd.read_csv(REPORT_PATH)

    # Get expected erroneous order IDs
    orders_manifest = manifest.get("orders", [])

    expected_ids = set()

    for error in orders_manifest:
        expected_ids.update(
            str(row_id)
            for row_id in error.get("row_ids", [])
        )

    # Get IDs detected by hybrid system
    detected_ids = set(
        report.loc[
            report["is_anomaly"],
            "order_id",
        ].dropna().astype(str)
    )

    metrics = calculate_metrics(
        expected_ids,
        detected_ids,
    )

    print(f"Manifest: {manifest_path}")
    print(f"Expected erroneous records: {len(expected_ids)}")
    print(f"Detected suspicious records: {len(detected_ids)}")

    print()
    print("EVALUATION RESULTS")
    print("-" * 60)

    print(f"True Positives: {metrics['TP']}")
    print(f"False Positives: {metrics['FP']}")
    print(f"False Negatives: {metrics['FN']}")

    print(
        f"Precision: {metrics['Precision']:.2%}"
    )
    print(
        f"Recall: {metrics['Recall']:.2%}"
    )
    print(
        f"F1 Score: {metrics['F1 Score']:.2%}"
    )


if __name__ == "__main__":
    main()
