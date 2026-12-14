
import pandas as pd

from app.quality.anomaly_detector import detect_anomalies


def run_hybrid_detection(
    df: pd.DataFrame,
    id_column: str,
    quality_issues: list,
    contamination: float = 0.01,
) -> pd.DataFrame:

    # Collect row IDs detected by rule-based checks
    rule_issues = {}

    for issue in quality_issues:
        for row_id in issue.row_ids:
            if row_id not in rule_issues:
                rule_issues[row_id] = []

            rule_issues[row_id].append(issue.issue_type)

    # Run ML anomaly detection
    ml_results = detect_anomalies(
        df=df,
        id_column=id_column,
        contamination=contamination,
    )

    # Create unified report
    report = df[[id_column]].copy()

    report["rule_detected"] = (
        report[id_column].isin(rule_issues)
    )

    report["ml_detected"] = report[id_column].isin(
        ml_results.loc[
            ml_results["is_anomaly"],
            id_column,
        ]
    )

    report["rule_issues"] = report[id_column].map(
        lambda row_id: ", ".join(
            rule_issues.get(row_id, [])
        )
    )

    ml_scores = ml_results.set_index(
        id_column
    )["anomaly_score"]

    report["anomaly_score"] = (
        report[id_column].map(ml_scores)
    )

    report["detection_source"] = "NORMAL"

    report.loc[
        report["rule_detected"],
        "detection_source",
    ] = "RULE_BASED"

    report.loc[
        report["ml_detected"],
        "detection_source",
    ] = "ML_BASED"

    report.loc[
        report["rule_detected"] & report["ml_detected"],
        "detection_source",
    ] = "BOTH"

    report["is_anomaly"] = (
        report["rule_detected"] | report["ml_detected"]
    )

    return report.sort_values(
        by=["is_anomaly", "anomaly_score"],
        ascending=[False, False],
    )
