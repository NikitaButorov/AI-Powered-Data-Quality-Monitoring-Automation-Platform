
from pathlib import Path

import pandas as pd

from app.quality.engine import DataQualityEngine
from app.quality.config_loader import load_quality_config
from app.quality.hybrid_detector import run_hybrid_detection


PROJECT_ROOT = Path(__file__).resolve().parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "corrupted"
    / "orders_corrupted.csv"
)

CONFIG_PATH = (
    PROJECT_ROOT
    / "config"
    / "orders.yaml"
)

REPORT_DIR = PROJECT_ROOT / "data" / "reports"


def main():

    print("=" * 60)
    print("HYBRID DATA QUALITY DETECTION")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH)
    config = load_quality_config(str(CONFIG_PATH))

    engine = DataQualityEngine(
        df=df,
        id_column="order_id",
        rules=config["rules"],
    )

    quality_issues = engine.run_checks()

    report = run_hybrid_detection(
        df=df,
        id_column="order_id",
        quality_issues=quality_issues,
        contamination=0.01,
    )

    # Calculate detection statistics
    rule_count = report["rule_detected"].sum()
    ml_count = report["ml_detected"].sum()
    both_count = (
        report["rule_detected"] & report["ml_detected"]
    ).sum()

    total_detected = report["is_anomaly"].sum()

    print(f"Total orders: {len(df):,}")
    print(f"Rule-based detections: {rule_count:,}")
    print(f"ML detections: {ml_count:,}")
    print(f"Detected by both: {both_count:,}")
    print(f"Total unique suspicious records: {total_detected:,}")

    print()
    print("TOP 10 SUSPICIOUS RECORDS")
    print("-" * 60)

    print(
        report[report["is_anomaly"]]
        .head(10)
        .to_string(index=False)
    )

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path = REPORT_DIR / "hybrid_quality_report.csv"

    report.to_csv(
        report_path,
        index=False,
    )

    print()
    print(f"Report saved to: {report_path}")


if __name__ == "__main__":
    main()
