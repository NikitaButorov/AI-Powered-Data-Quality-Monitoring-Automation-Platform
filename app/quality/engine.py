import pandas as pd

from app.quality.checks import (
    check_duplicates,
    check_invalid_emails,
    check_missing_values,
    check_negative_quantities,
    check_order_totals,
)

from app.quality.models import QualityIssue


class DataQualityEngine:

    def __init__(
        self,
        df: pd.DataFrame,
        id_column: str,
    ):

        self.df = df
        self.id_column = id_column

        self.issues: list[QualityIssue] = []

    def run_checks(self) -> list[QualityIssue]:

        self.issues = []

        self.issues.extend(
            check_missing_values(
                self.df,
                self.id_column,
            )
        )

        self.issues.extend(
            check_duplicates(
                self.df,
                self.id_column,
            )
        )

        self.issues.extend(
            check_invalid_emails(
                self.df,
                self.id_column,
            )
        )

        self.issues.extend(
            check_negative_quantities(
                self.df,
                self.id_column,
            )
        )

        self.issues.extend(
            check_order_totals(
                self.df,
                self.id_column,
            )
        )

        return self.issues

    def calculate_quality_score(self) -> float:

        if not self.issues:
            return 100.0

        penalties = {
            "low": 2,
            "medium": 5,
            "high": 10,
            "critical": 20,
        }

        score = 100.0

        for issue in self.issues:

            score -= penalties.get(
                issue.severity,
                0,
            )

        return max(score, 0.0)