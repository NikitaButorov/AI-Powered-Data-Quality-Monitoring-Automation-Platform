
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent

REPORT_PATH = (
    ROOT / "data" / "reports" / "hybrid_quality_report.csv"
)

MANIFEST_PATH = (
    ROOT / "data" / "corrupted" / "error_manifest.json"
)

OUTPUT_PATH = (
    ROOT / "data" / "reports" / "accurate_detection_evaluation.csv"
)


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


def print_metrics(method_name, metrics):

    print(f"\n{method_name}")
    print("-" * 45)
    print(f"TP: {metrics['TP']}")
    print(f"FP: {metrics['FP']}")
    print(f"FN: {metrics['FN']}")
    print(f"Precision: {metrics['Precision']:.2%}")
    print(f"Recall: {metrics['Recall']:.2%}")
    print(f"F1 Score: {metrics['F1 Score']:.2%}")


def main():

    print("=" * 75)
    print("ACCURATE DETECTION EVALUATION")
    print("=" * 75)

    # Load ground truth
    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    # Load hybrid report
    report = pd.read_csv(REPORT_PATH)

    # Normalize IDs
    report["order_id"] = report["order_id"].astype(str)

    # Normalize boolean columns
    for column in ["rule_detected", "ml_detected", "is_anomaly"]:
        report[column] = (
            report[column]
            .astype(str)
            .str.lower()
            .eq("true")
        )

    # Prepare detected IDs
    rule_ids = set(
        report.loc[
            report["rule_detected"],
            "order_id",
        ]
    )

    ml_ids = set(
        report.loc[
            report["ml_detected"],
            "order_id",
        ]
    )

    hybrid_ids = set(
        report.loc[
            report["is_anomaly"],
            "order_id",
        ]
    )

    # Prepare rule-based detections by exact error type
    rule_detections = {}

    for _, row in report.iterrows():

        row_id = row["order_id"]

        if pd.isna(row["rule_issues"]):
            continue

        issue_types = [
            issue.strip()
            for issue in str(row["rule_issues"]).split(",")
            if issue.strip()
        ]

        for issue_type in issue_types:

            rule_detections.setdefault(
                issue_type,
                set(),
            )

            rule_detections[issue_type].add(row_id)

    results = []

    # Collect all expected erroneous records
    all_expected_ids = set()

    for error in manifest.get("orders", []):

        all_expected_ids.update(
            str(row_id)
            for row_id in error.get("row_ids", [])
        )

    # Evaluate each error type
    for error in manifest.get("orders", []):

        error_type = error["error_type"]

        expected_ids = set(
            str(row_id)
            for row_id in error.get("row_ids", [])
        )

        rule_type_ids = rule_detections.get(
            error_type,
            set(),
        )

        # Rule-Based: exact error-type matching
        rule_metrics = calculate_metrics(
            expected_ids,
            rule_type_ids,
        )

        # ML: record-level anomaly detection, not error classification
        ml_metrics = calculate_metrics(
            expected_ids,
            ml_ids,
        )

        # Save only type-specific Rule-Based evaluation.
        # ML is evaluated separately at record level.
        print("\n" + "=" * 75)
        print(f"ERROR TYPE: {error_type.upper()}")
        print("=" * 75)

        print_metrics(
            "RULE-BASED (EXACT TYPE)",
            rule_metrics,
        )

        print_metrics(
            "MACHINE LEARNING (RECORD DETECTION)",
            ml_metrics,
        )

        results.append({
            "Error Type": error_type,
            "Method": "RULE-BASED (EXACT TYPE)",
            **rule_metrics,
        })

        results.append({
            "Error Type": error_type,
            "Method": "MACHINE LEARNING (RECORD DETECTION)",
            **ml_metrics,
        })

    # Overall evaluation
    print("\n" + "=" * 75)
    print("OVERALL DETECTION EVALUATION")
    print("=" * 75)

    overall_methods = {
        "RULE-BASED": rule_ids,
        "MACHINE LEARNING": ml_ids,
        "HYBRID": hybrid_ids,
    }

    for method_name, detected_ids in overall_methods.items():

        metrics = calculate_metrics(
            all_expected_ids,
            detected_ids,
        )

        print_metrics(
            method_name,
            metrics,
        )

        results.append({
            "Error Type": "ALL_ERRORS",
            "Method": method_name,
            **metrics,
        })

    # Investigate false positives for incorrect_order_total
    error_type = "incorrect_order_total"

    expected_order_total_ids = {
        str(order_id)
        for item in manifest.get("orders", [])
        if item["error_type"] == error_type
        for order_id in item.get("row_ids", [])
    }

    detected_order_total_ids = rule_detections.get(
        error_type,
        set(),
    )

    false_positive_ids = (
        detected_order_total_ids - expected_order_total_ids
    )

    print("\n" + "=" * 75)
    print("FALSE POSITIVE INVESTIGATION")
    print("INCORRECT ORDER TOTAL")
    print("=" * 75)

    print(
        f"Expected erroneous records: "
        f"{len(expected_order_total_ids)}"
    )

    print(
        f"Detected records: "
        f"{len(detected_order_total_ids)}"
    )

    print(
        f"False positives: "
        f"{len(false_positive_ids)}"
    )

    print(
        "Sample IDs:",
        sorted(false_positive_ids)[:10],
    )
        # Investigate why these records were flagged
    print("\n" + "=" * 75)
    print("GROUND TRUTH INVESTIGATION")
    print("=" * 75)

    # Map each record ID to its injected error types
    ground_truth_by_id = {}

    for item in manifest.get("orders", []):

        error_type = item["error_type"]

        for order_id in item.get("row_ids", []):

            order_id = str(order_id)

            ground_truth_by_id.setdefault(
                order_id,
                set(),
            )

            ground_truth_by_id[order_id].add(error_type)

    # Group the 298 records by their actual injected errors
    false_positive_types = {}

    for order_id in false_positive_ids:

        actual_types = ground_truth_by_id.get(
            order_id,
            {"NO INJECTED ERROR IN MANIFEST"},
        )

        for actual_type in actual_types:

            false_positive_types.setdefault(
                actual_type,
                0,
            )

            false_positive_types[actual_type] += 1

    print("\nFalse positives grouped by ground truth:")

    for error_type, count in sorted(
        false_positive_types.items(),
        key=lambda item: item[1],
        reverse=True,
    ):
        print(f"{error_type}: {count}")

   # Locate corrupted orders dataset
    possible_paths = [
        ROOT / "data" / "corrupted" / "orders.csv",
        ROOT / "data" / "corrupted" / "orders_corrupted.csv",
        ROOT / "data" / "orders_corrupted.csv",
    ]

    orders_path = next(
        (path for path in possible_paths if path.exists()),
        None,
    )

    if orders_path is None:
        raise FileNotFoundError(
            "Corrupted orders dataset not found. "
            "Please check the data directory."
        )

    orders_df = pd.read_csv(orders_path)

    orders_df["order_id"] = orders_df["order_id"].astype(str)
    orders_df["order_id"] = orders_df["order_id"].astype(str)

    sample_ids = sorted(false_positive_ids)[:10]

    sample = orders_df[
        orders_df["order_id"].isin(sample_ids)
    ].copy()

    sample["injected_error_types"] = sample["order_id"].map(
        lambda order_id: ", ".join(
            sorted(ground_truth_by_id.get(order_id, set()))
        ) or "None"
    )

    columns_to_show = [
        column
        for column in [
            "order_id",
            "quantity",
            "unit_price",
            "total_amount",
            "injected_error_types",
        ]
        if column in sample.columns
    ]

    print("\nSample records:")
    print(sample[columns_to_show].to_string(index=False))
    # Save evaluation
    comparison = pd.DataFrame(results)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    comparison.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    print("\n" + "=" * 75)
    print("EVALUATION SUMMARY")
    print("=" * 75)

    overall_summary = comparison[
        comparison["Error Type"] == "ALL_ERRORS"
    ]

    print(
        overall_summary[
            ["Method", "Precision", "Recall", "F1 Score"]
        ].to_string(
            index=False,
            float_format=lambda value: f"{value:.2%}",
        )
    )

    print(f"\nReport saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
