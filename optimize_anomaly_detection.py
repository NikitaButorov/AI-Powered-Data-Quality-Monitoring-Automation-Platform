
import json
from pathlib import Path

import pandas as pd

from app.quality.anomaly_detector import detect_anomalies


ROOT = Path(__file__).resolve().parent

DATA_PATH = ROOT / "data" / "corrupted" / "orders_corrupted.csv"
MANIFEST_PATH = ROOT / "data" / "corrupted" / "error_manifest.json"
REPORT_DIR = ROOT / "data" / "reports"

CONTAMINATION_VALUES = [
    0.005,
    0.01,
    0.02,
    0.03,
]


def calculate_metrics(expected_ids, detected_ids):
    tp = len(expected_ids & detected_ids)
    fp = len(detected_ids - expected_ids)
    fn = len(expected_ids - detected_ids)

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0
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

    print("=" * 70)
    print("ISOLATION FOREST - CONTAMINATION OPTIMIZATION")
    print("=" * 70)

    # Load dataset
    df = pd.read_csv(DATA_PATH)

    print(f"\nDataset loaded: {len(df):,} rows")

    # Load ground truth
    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    expected_ids = set()

    for error in manifest.get("orders", []):
        expected_ids.update(
            str(row_id)
            for row_id in error.get("row_ids", [])
        )

    print(f"Expected erroneous records: {len(expected_ids):,}")

    results = []

    # Test different contamination values
    for contamination in CONTAMINATION_VALUES:

        print(f"\nTesting contamination: {contamination}")

        predictions = detect_anomalies(
            df=df,
            id_column="order_id",
            contamination=contamination,
        )

        detected_ids = set(
            predictions.loc[
                predictions["is_anomaly"],
                "order_id",
            ].dropna().astype(str)
        )

        metrics = calculate_metrics(
            expected_ids,
            detected_ids,
        )

        result = {
            "Contamination": contamination,
            "Detected Anomalies": len(detected_ids),
            **metrics,
        }

        results.append(result)

        print(f"Detected anomalies: {len(detected_ids)}")
        print(f"Precision: {metrics['Precision']:.2%}")
        print(f"Recall: {metrics['Recall']:.2%}")
        print(f"F1 Score: {metrics['F1 Score']:.2%}")

    # Create comparison table
    comparison = pd.DataFrame(results)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = REPORT_DIR / "contamination_optimization.csv"

    comparison.to_csv(
        output_path,
        index=False,
    )

    print("\n" + "=" * 70)
    print("OPTIMIZATION RESULTS")
    print("=" * 70)

    display_columns = [
        "Contamination",
        "Detected Anomalies",
        "Precision",
        "Recall",
        "F1 Score",
    ]

    print(
        comparison[display_columns].to_string(
            index=False,
            formatters={
                "Precision": "{:.2%}".format,
                "Recall": "{:.2%}".format,
                "F1 Score": "{:.2%}".format,
            },
        )
    )

    # Find the best F1 Score
    best_result = comparison.loc[
        comparison["F1 Score"].idxmax()
    ]

    print("\nBEST RESULT")
    print("-" * 70)
    print(f"Contamination: {best_result['Contamination']}")
    print(f"Precision: {best_result['Precision']:.2%}")
    print(f"Recall: {best_result['Recall']:.2%}")
    print(f"F1 Score: {best_result['F1 Score']:.2%}")

    print(f"\nComparison saved to: {output_path}")


if __name__ == "__main__":
    main()
