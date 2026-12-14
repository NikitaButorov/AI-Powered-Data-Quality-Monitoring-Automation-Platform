import json
from pathlib import Path

import pandas as pd


def _get_quality_status(
    quality_score: float,
    warning_threshold: float = 90.0,
    critical_threshold: float = 80.0,
) -> str:
    """
    Determine dataset quality status based on quality score.
    """
    if quality_score < critical_threshold:
        return "CRITICAL"

    if quality_score < warning_threshold:
        return "WARNING"

    return "GOOD"


def _build_issue_summary(issue) -> dict:
    """
    Convert a QualityIssue object into a JSON-compatible dictionary.
    """
    row_ids = issue.row_ids or []

    return {
        "check_name": issue.check_name,
        "issue_type": issue.issue_type,
        "column": issue.column,
        "severity": issue.severity,
        "affected_rows": int(issue.affected_rows),
        "description": issue.description,
        "example_row_ids": [
            str(row_id) for row_id in row_ids[:5]
        ],
    }

def _build_issue_examples(
    df: pd.DataFrame,
    issue,
    id_column: str,
    max_examples: int = 5,
) -> list[dict]:
    """
    Extracts real example records for a quality issue.
    """

    if id_column not in df.columns:
        return []

    if not issue.row_ids:
        return []

    # Select rows identified by the quality check
    examples = df[
        df[id_column].isin(issue.row_ids)
    ].head(max_examples)

    # Convert NaN and NumPy values into JSON-compatible values
    records = examples.to_dict(orient="records")

    return [
        {
            key: (
                None if pd.isna(value)
                else value.item() if hasattr(value, "item")
                else value
            )
            for key, value in record.items()
        }
        for record in records
    ]


def _build_detection_summary(
    hybrid_report: pd.DataFrame | None,
) -> dict:
    """
    Summarize Rule-Based and ML detection results.
    """
    if hybrid_report is None or hybrid_report.empty:
        return {
            "rule_detected": 0,
            "ml_detected": 0,
            "both_detected": 0,
            "total_suspicious": 0,
        }

    required_columns = {
        "rule_detected",
        "ml_detected",
        "is_anomaly",
    }

    if not required_columns.issubset(hybrid_report.columns):
        raise ValueError(
            "Hybrid report is missing required columns: "
            f"{required_columns - set(hybrid_report.columns)}"
        )

    return {
        "rule_detected": int(
            hybrid_report["rule_detected"].sum()
        ),
        "ml_detected": int(
            hybrid_report["ml_detected"].sum()
        ),
        "both_detected": int(
            (
                hybrid_report["rule_detected"]
                & hybrid_report["ml_detected"]
            ).sum()
        ),
        "total_suspicious": int(
            hybrid_report["is_anomaly"].sum()
        ),
    }


def build_quality_context(
    dataset_name,
    df,
    quality_issues,
    quality_score,
    hybrid_report=None,
    previous_score=None,
    warning_threshold=90.0,
    critical_threshold=80.0,
    id_column="order_id",
) -> dict:
    """
    Build structured context for AI-powered quality analysis.
    """

    quality_change = None

    if previous_score is not None:
        quality_change = round(
            quality_score - previous_score,
            2,
        )

    issues = []

    for issue in quality_issues:
        issue_summary = _build_issue_summary(issue)

        issue_summary["examples"] = _build_issue_examples(
            df=df,
            issue=issue,
            id_column=id_column,
            max_examples=5,
        )

        issues.append(issue_summary)

    severity_summary = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
    }

    for issue in quality_issues:
        severity = issue.severity.lower()

        if severity in severity_summary:
            severity_summary[severity] += 1

    context = {
        "dataset": dataset_name,
        "rows_analyzed": len(df),
        "quality_score": round(float(quality_score), 2),
        "previous_score": (
            round(float(previous_score), 2)
            if previous_score is not None
            else None
        ),
        "quality_change": quality_change,
        "status": _get_quality_status(
            quality_score,
            warning_threshold=warning_threshold,
            critical_threshold=critical_threshold,
        ),
        "total_issue_categories": len(quality_issues),
        "severity_summary": severity_summary,
        "issues": issues,
        "detection_summary": _build_detection_summary(
            hybrid_report
        ),
    }

    return context


def save_quality_context(
    context: dict,
    output_path: str = "data/reports/ai_context.json", 
) -> None:
    """
    Save the generated AI context as a JSON file.
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            context,
            file,
            indent=4,
            ensure_ascii=False,
        )