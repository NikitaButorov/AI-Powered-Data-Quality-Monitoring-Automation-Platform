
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
    ROOT / "data" / "reports" / "multilabel_evaluation.csv"
)


def calculate_metrics(expected_pairs, detected_pairs):

    tp = len(expected_pairs & detected_pairs)
    fp = len(detected_pairs - expected_pairs)
    fn = len(expected_pairs - detected_pairs)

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
        "F1 Score": f1,
    }


def print_metrics(name, metrics):

    print(f"\n{name}")
    print("-" * 45)

    print(f"TP: {metrics['TP']}")
    print(f"FP: {metrics['FP']}")
    print(f"FN: {metrics['FN']}")
    print(f"Precision: {metrics['Precision']:.2%}")
    print(f"Recall: {metrics['Recall']:.2%}")
    print(f"F1 Score: {metrics['F1 Score']:.2%}")


def main():

    print("=" * 75)
    print("MULTI-LABEL DETECTION EVALUATION")
    print("=" * 75)

    # Load ground truth
    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    # Load hybrid report
    report = pd.read_csv(REPORT_PATH)

    report["order_id"] = report["order_id"].astype(str)

    # --------------------------------------------------
    # 1. Build expected (record_id, error_type) pairs
    # --------------------------------------------------

    expected_pairs = set()

    for item in manifest.get("orders", []):

        error_type = item["error_type"]

        for order_id in item.get("row_ids", []):

            expected_pairs.add(
                (str(order_id), error_type)
            )

    # --------------------------------------------------
    # 2. Build detected pairs from Rule-Based Engine
    # --------------------------------------------------

    detected_pairs = set()

    for _, row in report.iterrows():

        order_id = row["order_id"]

        if pd.isna(row["rule_issues"]):
            continue

        issue_types = [
            issue.strip()
            for issue in str(row["rule_issues"]).split(",")
            if issue.strip()
        ]

        for issue_type in issue_types:

            detected_pairs.add(
                (order_id, issue_type)
            )

    # --------------------------------------------------
    # 3. Overall multi-label evaluation
    # --------------------------------------------------

    overall_metrics = calculate_metrics(
        expected_pairs,
        detected_pairs,
    )

    print("\n" + "=" * 75)
    print("OVERALL MULTI-LABEL EVALUATION")
    print("=" * 75)

    print_metrics(
        "RULE-BASED MULTI-LABEL",
        overall_metrics,
    )

    # --------------------------------------------------
    # 4. Evaluate each error type separately
    # --------------------------------------------------

    results = []

    error_types = sorted({
        item["error_type"]
        for item in manifest.get("orders", [])
    })

    for error_type in error_types:

        expected_type_pairs = {
            pair
            for pair in expected_pairs
            if pair[1] == error_type
        }

        detected_type_pairs = {
            pair
            for pair in detected_pairs
            if pair[1] == error_type
        }

        metrics = calculate_metrics(
            expected_type_pairs,
            detected_type_pairs,
        )

        print("\n" + "=" * 75)
        print(f"ERROR TYPE: {error_type.upper()}")
        print("=" * 75)

        print_metrics(
            "RULE-BASED MULTI-LABEL",
            metrics,
        )

        results.append({
            "Error Type": error_type,
            "Method": "RULE-BASED MULTI-LABEL",
            **metrics,
        })

    # --------------------------------------------------
    # 5. Investigate overlapping detections
    # --------------------------------------------------

    extra_pairs = detected_pairs - expected_pairs

    print("\n" + "=" * 75)
    print("ADDITIONAL DETECTIONS INVESTIGATION")
    print("=" * 75)

    print(f"Additional detection pairs: {len(extra_pairs)}")

    extra_by_type = {}

    for order_id, error_type in extra_pairs:

        extra_by_type.setdefault(error_type, 0)
        extra_by_type[error_type] += 1

    print("\nAdditional detections by type:")

    for error_type, count in sorted(
        extra_by_type.items(),
        key=lambda item: item[1],
        reverse=True,
    ):
        print(f"{error_type}: {count}")

    # Show sample additional detections
    print("\nSample additional detection pairs:")

    for order_id, error_type in sorted(extra_pairs)[:15]:

        print(
            f"Order ID: {order_id} | "
            f"Detected type: {error_type}"
        )

    # --------------------------------------------------
    # 6. Save evaluation results
    # --------------------------------------------------

    results.append({
        "Error Type": "ALL_ERROR_TYPE_PAIRS",
        "Method": "RULE-BASED MULTI-LABEL",
        **overall_metrics,
    })

    evaluation = pd.DataFrame(results)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    evaluation.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    print("\n" + "=" * 75)
    print("EVALUATION SUMMARY")
    print("=" * 75)

    print(
        evaluation[
            [
                "Error Type",
                "TP",
                "FP",
                "FN",
                "Precision",
                "Recall",
                "F1 Score",
            ]
        ].to_string(
            index=False,
            float_format=lambda value: f"{value:.2%}",
        )
    )

    print(f"\nReport saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
