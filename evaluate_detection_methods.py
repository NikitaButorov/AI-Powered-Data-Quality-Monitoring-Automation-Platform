
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent

REPORT_PATH = ROOT / "data" / "reports" / "hybrid_quality_report.csv"
MANIFEST_PATH = ROOT / "data" / "corrupted" / "error_manifest.json"


def calculate_metrics(expected_ids, detected_ids):

    tp = len(expected_ids & detected_ids)
    fp = len(detected_ids - expected_ids)
    fn = len(expected_ids - detected_ids)

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
    }


def main():

    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    report = pd.read_csv(REPORT_PATH)

    expected_ids = set()

    for error in manifest.get("orders", []):
        expected_ids.update(
            str(row_id)
            for row_id in error.get("row_ids", [])
        )

    rule_ids = set(
        report.loc[
            report["rule_detected"],
            "order_id",
        ].dropna().astype(str)
    )

    ml_ids = set(
        report.loc[
            report["ml_detected"],
            "order_id",
        ].dropna().astype(str)
    )

    hybrid_ids = set(
        report.loc[
            report["is_anomaly"],
            "order_id",
        ].dropna().astype(str)
    )

    methods = {
        "RULE-BASED": rule_ids,
        "MACHINE LEARNING": ml_ids,
        "HYBRID": hybrid_ids,
    }

    print("=" * 70)
    print("DETECTION METHODS COMPARISON")
    print("=" * 70)

    results = []

    for method, detected_ids in methods.items():

        metrics = calculate_metrics(
            expected_ids,
            detected_ids,
        )

        results.append({
            "Method": method,
            **metrics,
        })

        print()
        print(method)
        print("-" * 50)
        print(f"TP: {metrics['TP']}")
        print(f"FP: {metrics['FP']}")
        print(f"FN: {metrics['FN']}")
        print(f"Precision: {metrics['Precision']:.2%}")
        print(f"Recall: {metrics['Recall']:.2%}")
        print(f"F1 Score: {metrics['F1']:.2%}")

    comparison = pd.DataFrame(results)

    output_path = ROOT / "data" / "reports" / "method_comparison.csv"

    comparison.to_csv(output_path, index=False)

    print()
    print(f"Comparison saved to: {output_path}")


if __name__ == "__main__":
    main()
