import pandas as pd

from app.quality.engine import DataQualityEngine


def main():

    file_path = (
        "data/corrupted/"
        "customers_corrupted.csv"
    )

    df = pd.read_csv(file_path)

    print(
        f"Loaded dataset: "
        f"{len(df):,} rows"
    )

    engine = DataQualityEngine(
        df,
        id_column="customer_id",
    )

    issues = engine.run_checks()

    score = engine.calculate_quality_score()

    print()
    print("=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)

    print(
        f"Quality score: {score:.1f}"
    )

    print(
        f"Issues found: {len(issues)}"
    )

    print()

    for issue in issues:

        print(
            f"[{issue.severity.upper()}] "
            f"{issue.issue_type}"
        )

        print(
            f"Column: {issue.column}"
        )

        print(
            f"Affected rows: "
            f"{issue.affected_rows}"
        )

        print(
            f"Example row IDs: "
            f"{issue.row_ids[:10]}"
        )

        print(
            f"Description: "
            f"{issue.description}"
        )

        print("-" * 60)


if __name__ == "__main__":
    main()