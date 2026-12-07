
from pathlib import Path

import pandas as pd

from app.quality.engine import DataQualityEngine
from app.quality.config_loader import load_quality_config
from app.quality.history import (
    initialize_database,
    save_quality_run,
    get_previous_run,
)
import yaml

from app.quality.alerts import evaluate_quality_alerts

PROJECT_ROOT = Path(__file__).resolve().parent

DATA_DIR = PROJECT_ROOT / "data" / "corrupted"
CONFIG_DIR = PROJECT_ROOT / "config"

DATASETS = {
    "customers": {
        "id_column": "customer_id",
    },
    "orders": {
        "id_column": "order_id",
    },
    "products": {
        "id_column": "product_id",
    },
}


def run_dataset_check(dataset_name, dataset_info):
    csv_path = DATA_DIR / f"{dataset_name}_corrupted.csv"
    config_path = CONFIG_DIR / f"{dataset_name}.yaml"

    if not csv_path.exists():
        print(f"[WARNING] Dataset not found: {csv_path}")
        return None

    if not config_path.exists():
        print(f"[WARNING] Config not found: {config_path}")
        return None

    df = pd.read_csv(csv_path)
    config = load_quality_config(str(config_path))

    engine = DataQualityEngine(
        df=df,
        id_column=dataset_info["id_column"],
        rules=config["rules"],
    )

    issues = engine.run_checks()
    score = engine.calculate_quality_score()

    return {
        "dataset": dataset_name,
        "rows_analyzed": len(df),
        "quality_score": score,
        "issues_found": len(issues),
        "issues": issues,
    }


def main():
    initialize_database()
    alerts_config_path = CONFIG_DIR / "alerts.yaml"

    with open(alerts_config_path, "r", encoding="utf-8") as file:
        alerts_config = yaml.safe_load(file)
    results = []

    print("=" * 60)
    print("MULTI-DATASET QUALITY MONITORING")
    print("=" * 60)

    for dataset_name, dataset_info in DATASETS.items():

        result = run_dataset_check(
            dataset_name,
            dataset_info,
        )
        run_id = save_quality_run(
            dataset=result["dataset"],
            rows_analyzed=result["rows_analyzed"],
            quality_score=result["quality_score"],
            issues_found=result["issues_found"],
        )

        previous_run = get_previous_run(
            dataset=result["dataset"],
            current_run_id=run_id,
        )
        previous_score = (
            previous_run["quality_score"]
            if previous_run
            else None
        )

        alerts = evaluate_quality_alerts(
            quality_score=result["quality_score"],
            previous_score=previous_score,
            config=alerts_config,
        )
        if alerts:
            print("QUALITY ALERTS:")

            for alert in alerts:
                print(
                    f"[{alert['level']}] "
                    f"{alert['message']}"
                )
        else:
            print("Alerts: None")
        if result is None:
            continue
        
        results.append(result)
        if previous_run:
            previous_score = previous_run["quality_score"]
            difference = result["quality_score"] - previous_score
        
            if difference > 0:
                status = "IMPROVED"
            elif difference < 0:
                status = "DECLINED"
            else:
                status = "UNCHANGED"
        
            print(
                f"Previous score: {previous_score:.1f}"
            )
            print(
                f"Quality change: {difference:+.1f} ({status})"
            )
        else:
            print("Previous score: No historical data")
        print()
        print(f"Dataset: {result['dataset'].upper()}")
        print(f"Rows analyzed: {result['rows_analyzed']:,}")
        print(f"Quality score: {result['quality_score']:.1f}")
        print(f"Issues found: {result['issues_found']}")

    print()
    print("=" * 60)
    print("MONITORING SUMMARY")
    print("=" * 60)

    total_rows = sum(
        result["rows_analyzed"] for result in results
    )

    total_issues = sum(
        result["issues_found"] for result in results
    )

    print(f"Total datasets: {len(results)}")
    print(f"Total rows analyzed: {total_rows:,}")
    print(f"Total issues detected: {total_issues}")


if __name__ == "__main__":
    main()
