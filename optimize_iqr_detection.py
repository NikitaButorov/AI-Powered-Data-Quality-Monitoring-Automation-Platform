
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent

DATA_PATH = ROOT / "data" / "corrupted" / "orders_corrupted.csv"
MANIFEST_PATH = ROOT / "data" / "corrupted" / "error_manifest.json"
OUTPUT_PATH = ROOT / "data" / "reports" / "iqr_optimization.csv"

IQR_MULTIPLIERS = [1.5, 2.0, 2.5, 3.0]


def calculate_metrics(expected_ids, detected_ids):

    tp = len(expected_ids & detected_ids)
    fp = len(detected_ids - expected_ids)
    fn = len(expected_ids - detected_ids)

    precision = (
        tp / (tp + fp)
        if tp + fp else 0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn else 0
    )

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
        "F1 Score": f1,
    }


def main():

    print("=" * 75)
    print("IQR MULTIPLIER OPTIMIZATION")
    print("=" * 75)

    df = pd.read_csv(DATA_PATH)

    with open(
        MANIFEST_PATH,
        "r",
        encoding="utf-8",
    ) as file:
        manifest = json.load(file)

    df["order_id"] = df["order_id"].astype(str)

    # Ground truth for revenue outliers
    expected_ids = set()

    for item in manifest.get("orders", []):

        if item["error_type"] != "revenue_outlier":
            continue

        expected_ids.update(
            str(row_id)
            for row_id in item.get("row_ids", [])
        )

    # Prepare numeric values
    values = pd.to_numeric(
        df["total_amount"],
        errors="coerce",
    )

    valid_values = values[
        values.notna() & (values >= 0)
    ]

    # Calculate quartiles once
    q1 = valid_values.quantile(0.25)
    q3 = valid_values.quantile(0.75)

    iqr = q3 - q1

    results = []

    for multiplier in IQR_MULTIPLIERS:

        upper_bound = q3 + multiplier * iqr

        outlier_mask = (
            values.notna()
            & (values > upper_bound)
        )

        detected_ids = set(
            df.loc[
                outlier_mask,
                "order_id",
            ]
        )

        metrics = calculate_metrics(
            expected_ids,
            detected_ids,
        )

        result = {
            "IQR Multiplier": multiplier,
            "Upper Bound": upper_bound,
            "Detected": len(detected_ids),
            **metrics,
        }

        results.append(result)

        print("\n" + "-" * 55)
        print(f"IQR Multiplier: {multiplier}")
        print(f"Upper Bound: {upper_bound:.2f}")
        print(f"Detected: {len(detected_ids)}")
        print(f"TP: {metrics['TP']}")
        print(f"FP: {metrics['FP']}")
        print(f"FN: {metrics['FN']}")
        print(f"Precision: {metrics['Precision']:.2%}")
        print(f"Recall: {metrics['Recall']:.2%}")
        print(f"F1 Score: {metrics['F1 Score']:.2%}")

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    best_result = results_df.loc[
        results_df["F1 Score"].idxmax()
    ]

    print("\n" + "=" * 75)
    print("OPTIMIZATION SUMMARY")
    print("=" * 75)

    print(
        results_df[
            [
                "IQR Multiplier",
                "Detected",
                "Precision",
                "Recall",
                "F1 Score",
            ]
        ].to_string(index=False)
    )

    print("\nBest IQR multiplier:")
    print(best_result["IQR Multiplier"])

    print(
        f"Best F1 Score: "
        f"{best_result['F1 Score']:.2%}"
    )

    print(f"\nReport saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
