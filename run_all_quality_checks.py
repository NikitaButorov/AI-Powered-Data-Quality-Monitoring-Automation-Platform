
from pathlib import Path

import pandas as pd

from app.quality.engine import DataQualityEngine
from app.quality.config_loader import load_quality_config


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
    results = []

    print("=" * 60)
    print("MULTI-DATASET QUALITY MONITORING")
    print("=" * 60)

    for dataset_name, dataset_info in DATASETS.items():

        result = run_dataset_check(
            dataset_name,
            dataset_info,
        )

        if result is None:
            continue

        results.append(result)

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
