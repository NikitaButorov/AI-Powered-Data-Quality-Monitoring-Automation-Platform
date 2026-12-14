import pandas as pd

from app.ai.context_builder import (
    build_quality_context,
    save_quality_context,
)
from app.quality.models import QualityIssue


def main():
    # Sample dataset
    df = pd.DataFrame({
        "order_id": [101, 102, 103],
        "quantity": [2, -1, 5],
        "unit_price": [10, 20, 15],
        "total_amount": [20, 20, 75],
    })

    # Sample quality issue
    issues = [
        QualityIssue(
            check_name="negative_quantity_check",
            issue_type="negative_quantity",
            column="quantity",
            affected_rows=1,
            severity="high",
            description="Negative quantities detected.",
            row_ids=[102],
        )
    ]

    # Sample hybrid detection report
    hybrid_report = pd.DataFrame({
        "order_id": [101, 102, 103],
        "rule_detected": [False, True, False],
        "ml_detected": [True, True, False],
        "is_anomaly": [True, True, False],
    })

    context = build_quality_context(
        dataset_name="orders",
        df=df,
        quality_issues=issues,
        quality_score=85.0,
        hybrid_report=hybrid_report,
        previous_score=90.0,
    )

    save_quality_context(context)

    print("AI context generated successfully!")
    print(context)


if __name__ == "__main__":
    main()