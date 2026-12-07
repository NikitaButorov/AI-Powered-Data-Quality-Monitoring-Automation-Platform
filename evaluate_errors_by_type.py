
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
    ROOT / "data" / "reports" / "error_type_evaluation.csv"
)


def get_expected_ids(manifest):
    """Get ground-truth IDs grouped by error type."""

    expected_by_type = {}

    for error in manifest.get("orders", []):
        error_type = error["error_type"]

        expected_by_type.setdefault(error_type, set())

        expected_by_type[error_type].update(
            str(row_id)
            for row_id in error.get("row_ids", [])
        )

    return expected_by_type


def calculate_recall(expected_ids, detected_ids):
    """Calculate detection coverage for one error type."""

    tp = len(expected_ids & detected_ids)
    fn = len(expected_ids - detected_ids)

    recall = tp / len(expected_ids) if expected_ids else 0

    return {
        "Expected records": len(expected_ids),
        "Detected records": tp,
        "Missed records": fn,
        "Recall": recall,
    }


def main():

    print("=" * 70)
    print("ERROR TYPE EVALUATION")
    print("=" * 70)

    # Load manifest
    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    expected_by_type = get_expected_ids(manifest)

    # Load hybrid report
    report = pd.read_csv(REPORT_PATH)

    # Convert IDs to strings for consistent comparison
    report["order_id"] = report["order_id"].astype(str)

    # Collect detected IDs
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

    methods = {
        "RULE-BASED": rule_ids,
        "MACHINE LEARNING": ml_ids,
        "HYBRID": hybrid_ids,
    }

    results = []

    # Evaluate each error type independently
    for error_type, expected_ids in expected_by_type.items():

        print("\n" + "=" * 70)
        print(f"ERROR TYPE: {error_type.upper()}")
        print("=" * 70)

        for method_name, detected_ids in methods.items():

            metrics = calculate_recall(
                expected_ids,
                detected_ids,
            )

            result = {
                "Error Type": error_type,
                "Method": method_name,
                **metrics,
            }

            results.append(result)

            print(f"\n{method_name}")
            print("-" * 40)
            print(
                f"Expected records: "
                f"{metrics['Expected records']}"
            )
            print(
                f"Detected records: "
                f"{metrics['Detected records']}"
            )
            print(
                f"Missed records: "
                f"{metrics['Missed records']}"
            )
            print(
                f"Recall: {metrics['Recall']:.2%}"
            )

    # Save results
    comparison = pd.DataFrame(results)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    comparison.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    print("\n" + "=" * 70)
    print("ERROR TYPE EVALUATION SUMMARY")
    print("=" * 70)

    print(
        comparison.pivot(
            index="Error Type",
            columns="Method",
            values="Recall",
        ).to_string(
            formatters={
                column: "{:.2%}".format
                for column in methods
            }
        )
    )

    print(f"\nReport saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
