import json

import pandas as pd

from app.quality.engine import DataQualityEngine


def load_manifest(path: str) -> dict:

    with open(
        path,
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)

def calculate_metrics(
    expected_ids: set,
    detected_ids: set,
) -> dict:

    true_positive = (
        expected_ids
        & detected_ids
    )

    false_positive = (
        detected_ids
        - expected_ids
    )

    false_negative = (
        expected_ids
        - detected_ids
    )

    tp = len(true_positive)
    fp = len(false_positive)
    fn = len(false_negative)

    precision = (
        tp / (tp + fp)
        if (tp + fp) > 0
        else 0
    )

    recall = (
        tp / (tp + fn)
        if (tp + fn) > 0
        else 0
    )

    f1 = (
        2 * precision * recall
        / (precision + recall)
        if (precision + recall) > 0
        else 0
    )

    return {
        "true_positive": tp,
        "false_positive": fp,
        "false_negative": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }
def evaluate_customers():

    csv_path = (
        "data/corrupted/"
        "customers_corrupted.csv"
    )

    manifest_path = (
        "data/corrupted/"
        "error_manifest.json"
    )

    df = pd.read_csv(csv_path)

    manifest = load_manifest(
        manifest_path
    )

    engine = DataQualityEngine(
        df,
        id_column="customer_id",
    )

    issues = engine.run_checks()

    print()
    print("=" * 60)
    print("DATA QUALITY ENGINE EVALUATION")
    print("=" * 60)

    for issue in issues:

        expected_ids = set()

        for error in manifest["customers"]:

            if (
                error["error_type"]
                == issue.issue_type
            ):

                expected_ids.update(
                    error["row_ids"]
                )

        detected_ids = set(
            issue.row_ids
        )

        metrics = calculate_metrics(
            expected_ids,
            detected_ids,
        )

        print()
        print(issue.issue_type)

        print(
            f"  TP: {metrics['true_positive']}"
        )

        print(
            f"  FP: {metrics['false_positive']}"
        )

        print(
            f"  FN: {metrics['false_negative']}"
        )

        print(
            f"  Precision: "
            f"{metrics['precision']:.2%}"
        )

        print(
            f"  Recall: "
            f"{metrics['recall']:.2%}"
        )

        print(
            f"  F1 Score: "
            f"{metrics['f1']:.2%}"
        )
if __name__ == "__main__":
    evaluate_customers()