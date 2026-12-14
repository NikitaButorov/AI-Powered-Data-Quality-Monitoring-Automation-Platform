import re

import pandas as pd

from app.quality.models import QualityIssue

def check_missing_values(
    df: pd.DataFrame,
    id_column: str,
) -> list[QualityIssue]:

    issues = []

    for column in df.columns:

        missing_mask = df[column].isna()

        missing_count = missing_mask.sum()

        if missing_count == 0:
            continue

        missing_rate = missing_count / len(df)

        if missing_rate >= 0.10:
            severity = "critical"
        elif missing_rate >= 0.05:
            severity = "high"
        elif missing_rate >= 0.01:
            severity = "medium"
        else:
            severity = "low"

        row_ids = df.loc[
            missing_mask,
            id_column,
        ].tolist()

        issues.append(
            QualityIssue(
                check_name="completeness",
                issue_type="missing_values",
                column=column,
                affected_rows=int(missing_count),
                severity=severity,
                description=(
                    f"Column '{column}' contains "
                    f"{missing_count} missing values "
                    f"({missing_rate:.2%})."
                ),
                row_ids=row_ids,
            )
        )

    return issues

def check_duplicates(
    df: pd.DataFrame,
    id_column: str,
) -> list[QualityIssue]:

    issues = []

    duplicate_mask = df.duplicated(
        keep=False
    )

    duplicate_count = duplicate_mask.sum()

    if duplicate_count == 0:
        return issues

    duplicate_rate = duplicate_count / len(df)

    if duplicate_rate >= 0.05:
        severity = "high"
    elif duplicate_rate >= 0.01:
        severity = "medium"
    else:
        severity = "low"

    row_ids = df.loc[
        duplicate_mask,
        id_column,
    ].tolist()

    issues.append(
        QualityIssue(
            check_name="uniqueness",
            issue_type="duplicate_rows",
            column=None,
            affected_rows=int(duplicate_count),
            severity=severity,
            description=(
                f"Dataset contains "
                f"{duplicate_count} duplicate rows "
                f"({duplicate_rate:.2%})."
            ),
            row_ids=row_ids,
        )
    )

    return issues

def check_invalid_emails(
    df: pd.DataFrame,
    id_column: str,
    column: str = "email",
) -> list[QualityIssue]:

    issues = []

    if column not in df.columns:
        return issues

    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    valid_emails = (
        df[column]
        .astype("string")
        .str.match(
            email_pattern,
            na=False,
        )
    )

    missing_mask = df[column].isna()

    invalid_mask = (
            ~valid_emails
            & ~missing_mask
    )

    invalid_count = invalid_mask.sum()

    if invalid_count == 0:
        return issues

    invalid_rate = invalid_count / len(df)

    if invalid_rate >= 0.05:
        severity = "high"
    elif invalid_rate >= 0.01:
        severity = "medium"
    else:
        severity = "low"

    row_ids = df.loc[
        invalid_mask,
        id_column,
    ].tolist()

    issues.append(
        QualityIssue(
            check_name="validity",
            issue_type="invalid_email",
            column=column,
            affected_rows=int(invalid_count),
            severity=severity,
            description=(
                f"Column '{column}' contains "
                f"{invalid_count} invalid email addresses "
                f"({invalid_rate:.2%})."
            ),
            row_ids=row_ids,
        )
    )

    return issues

def check_negative_quantities(
    df: pd.DataFrame,
    id_column: str,
    column: str = "quantity",
) -> list[QualityIssue]:

    issues = []

    if column not in df.columns:
        return issues

    invalid_mask = df[column] < 0

    invalid_count = invalid_mask.sum()

    if invalid_count == 0:
        return issues

    invalid_rate = invalid_count / len(df)

    if invalid_rate >= 0.05:
        severity = "high"
    elif invalid_rate >= 0.01:
        severity = "medium"
    else:
        severity = "low"

    row_ids = df.loc[
        invalid_mask,
        id_column,
    ].tolist()

    issues.append(
        QualityIssue(
            check_name="business_rules",
            issue_type="negative_quantity",
            column=column,
            affected_rows=int(invalid_count),
            severity=severity,
            description=(
                f"Column '{column}' contains "
                f"{invalid_count} negative quantities."
            ),
            row_ids=row_ids,
        )
    )

    return issues

def check_order_totals(
    df: pd.DataFrame,
    id_column: str,
) -> list[QualityIssue]:

    issues = []

    required_columns = {
        "quantity",
        "unit_price",
        "total_amount",
    }

    if not required_columns.issubset(
        df.columns
    ):
        return issues

    expected_total = (
        df["quantity"]
        * df["unit_price"]
    )

    difference = (
        df["total_amount"]
        - expected_total
    ).abs()

    invalid_mask = difference > 0.01

    invalid_count = invalid_mask.sum()

    if invalid_count == 0:
        return issues

    invalid_rate = invalid_count / len(df)

    if invalid_rate >= 0.05:
        severity = "high"
    elif invalid_rate >= 0.01:
        severity = "medium"
    else:
        severity = "low"

    row_ids = df.loc[
        invalid_mask,
        id_column,
    ].tolist()

    issues.append(
        QualityIssue(
            check_name="business_rules",
            issue_type="incorrect_order_total",
            column="total_amount",
            affected_rows=int(invalid_count),
            severity=severity,
            description=(
                f"{invalid_count} orders have "
                f"a total amount inconsistent "
                f"with quantity × unit price."
            ),
            row_ids=row_ids,
        )
    )
    return issues

    
def check_future_dates(
    df: pd.DataFrame,
    id_column: str,
    column: str = "order_date",
) -> list[QualityIssue]:

    issues = []

    if column not in df.columns:
        return issues

    # Convert dates to datetime
    dates = pd.to_datetime(
        df[column],
        errors="coerce",
        utc=True,
    )

    # Get current date in UTC
    current_date = pd.Timestamp.now(tz="UTC")

    # Identify dates later than current date
    future_mask = dates > current_date

    future_count = future_mask.sum()

    if future_count == 0:
        return issues

    future_rate = future_count / len(df)

    if future_rate >= 0.05:
        severity = "high"
    elif future_rate >= 0.01:
        severity = "medium"
    else:
        severity = "low"

    row_ids = df.loc[
        future_mask,
        id_column,
    ].tolist()

    issues.append(
        QualityIssue(
            check_name="validity",
            issue_type="future_date",
            column=column,
            affected_rows=int(future_count),
            severity=severity,
            description=(
                f"Column '{column}' contains "
                f"{future_count} dates in the future "
                f"({future_rate:.2%})."
            ),
            row_ids=row_ids,
        )
    )

    return issues


def check_revenue_outliers(
    df: pd.DataFrame,
    id_column: str,
    column: str = "total_amount",
) -> list[QualityIssue]:

    issues = []

    if column not in df.columns:
        return issues

    # Convert values to numeric
    values = pd.to_numeric(
        df[column],
        errors="coerce",
    )

    # Ignore missing and negative values
    valid_values = values[
        values.notna() & (values >= 0)
    ]

    if len(valid_values) < 10:
        return issues

    # Calculate IQR boundaries
    q1 = valid_values.quantile(0.25)
    q3 = valid_values.quantile(0.75)

    iqr = q3 - q1

    iqr_multiplier = 2.0

    upper_bound = q3 + iqr_multiplier * iqr

    # Identify unusually high revenue values
    outlier_mask = (
        values.notna()
        & (values > upper_bound)
    )

    outlier_count = outlier_mask.sum()

    if outlier_count == 0:
        return issues

    outlier_rate = outlier_count / len(df)

    if outlier_rate >= 0.05:
        severity = "high"
    elif outlier_rate >= 0.01:
        severity = "medium"
    else:
        severity = "low"

    row_ids = df.loc[
        outlier_mask,
        id_column,
    ].tolist()

    issues.append(
        QualityIssue(
            check_name="statistical_outliers",
            issue_type="revenue_outlier",
            column=column,
            affected_rows=int(outlier_count),
            severity=severity,
            description=(
                f"Column '{column}' contains "
                f"{outlier_count} unusually high values. "
                f"Upper IQR boundary: {upper_bound:.2f}."
            ),
            row_ids=row_ids,
        )
    )

    return issues
