import pandas as pd

from app.quality.models import QualityIssue
from app.quality.rule_registry import execute_rule


class DataQualityEngine:

    def __init__(
        self,
        df: pd.DataFrame,
        id_column: str,
        rules: list[dict],
    ):

        self.df = df
        self.id_column = id_column
        self.rules = rules

        self.issues: list[QualityIssue] = []

        if id_column not in df.columns:
            raise ValueError(
                f"ID column '{id_column}' "
                f"not found in dataset."
            )

    def run_checks(self) -> list[QualityIssue]:

        self.issues = []

        for rule in self.rules:

            if not rule.get("enabled", True):
                continue

            issues = execute_rule(
                rule_config=rule,
                df=self.df,
                id_column=self.id_column,
            )

            self.issues.extend(issues)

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