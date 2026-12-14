
from pathlib import Path

import pandas as pd

from app.quality.anomaly_detector import detect_anomalies


PROJECT_ROOT = Path(__file__).resolve().parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "corrupted"
    / "orders_corrupted.csv"
)

REPORT_DIR = PROJECT_ROOT / "data" / "reports"


def main():

    print("=" * 60)
    print("MACHINE LEARNING ANOMALY DETECTION")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH)

    print(f"Dataset loaded: {len(df):,} rows")

    results = detect_anomalies(
        df=df,
        id_column="order_id",
        contamination=0.01,
    )

    anomalies = results[
        results["is_anomaly"]
    ]

    print()
    print(f"Total orders: {len(results):,}")
    print(f"Anomalies detected: {len(anomalies):,}")

    anomaly_rate = (
        len(anomalies) / len(results) * 100
    )

    print(f"Anomaly rate: {anomaly_rate:.2f}%")

    print()
    print("TOP 10 ANOMALIES")
    print("-" * 60)

    print(
        anomalies.head(10).to_string(index=False)
    )

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path = REPORT_DIR / "orders_anomalies.csv"

    anomalies.to_csv(
        report_path,
        index=False,
    )

    print()
    print(f"Report saved to: {report_path}")


if __name__ == "__main__":
    main()
