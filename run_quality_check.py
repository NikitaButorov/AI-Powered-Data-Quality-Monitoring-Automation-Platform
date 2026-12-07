import pandas as pd

from app.quality.engine import DataQualityEngine
from app.quality.config_loader import load_quality_config


def main():

    csv_path = (
        "data/corrupted/"
        "customers_corrupted.csv"
    )

    config_path = "config/customers.yaml"

    df = pd.read_csv(csv_path)

    print(
        f"Loaded dataset: {len(df):,} rows"
    )

    # Load quality rules
    config = load_quality_config(config_path)

    print(
        f"Loaded configuration: {config['dataset']}"
    )

    # Initialize engine
    engine = DataQualityEngine(
        df=df,
        id_column="customer_id",
        rules=config["rules"],
    )

    # Execute configured checks
    issues = engine.run_checks()

    score = engine.calculate_quality_score()

    print()
    print("=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)

    print(f"Quality score: {score:.1f}")
    print(f"Issues found: {len(issues)}")

    print()

    for issue in issues:

        print(
            f"[{issue.severity.upper()}] "
            f"{issue.issue_type}"
        )

        print(f"Column: {issue.column}")

        print(
            f"Affected rows: {issue.affected_rows}"
        )

        print(
            f"Example row IDs: {issue.row_ids[:10]}"
        )

        print(f"Description: {issue.description}")

        print("-" * 60)


if __name__ == "__main__":
    main()