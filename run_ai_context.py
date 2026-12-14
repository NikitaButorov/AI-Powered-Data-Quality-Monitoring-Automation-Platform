from pathlib import Path

import pandas as pd
import yaml

from app.ai.context_builder import (
    build_quality_context,
    save_quality_context,
)
from app.quality.engine import DataQualityEngine
from app.quality.config_loader import load_quality_config
from app.quality.hybrid_detector import run_hybrid_detection
from app.quality.history import (
    initialize_database,
    save_quality_run,
    get_previous_run,
)


PROJECT_ROOT = Path(__file__).resolve().parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "corrupted"
    / "orders_corrupted.csv"
)

CONFIG_PATH = PROJECT_ROOT / "config" / "orders.yaml"

ALERTS_CONFIG_PATH = PROJECT_ROOT / "config" / "alerts.yaml"

REPORT_DIR = PROJECT_ROOT / "data" / "reports"

ID_COLUMN = "order_id"


def main():
    print("=" * 60)
    print("AI QUALITY CONTEXT GENERATION")
    print("=" * 60)

    # 1. Validate input files
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Quality config not found: {CONFIG_PATH}"
        )

    if not ALERTS_CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Alerts config not found: {ALERTS_CONFIG_PATH}"
        )

    # 2. Load dataset and configurations
    df = pd.read_csv(DATA_PATH)

    quality_config = load_quality_config(str(CONFIG_PATH))

    with open(
        ALERTS_CONFIG_PATH,
        "r",
        encoding="utf-8",
    ) as file:
        alerts_config = yaml.safe_load(file)

    thresholds = alerts_config["quality_thresholds"]

    # 3. Initialize historical database
    initialize_database()

    # 4. Run Data Quality Engine
    engine = DataQualityEngine(
        df=df,
        id_column=ID_COLUMN,
        rules=quality_config["rules"],
    )

    quality_issues = engine.run_checks()
    quality_score = engine.calculate_quality_score()

    print(f"Dataset: orders")
    print(f"Rows analyzed: {len(df):,}")
    print(f"Quality score: {quality_score:.1f}")
    print(f"Issues found: {len(quality_issues)}")

    # 5. Save current run and retrieve previous run
    current_run_id = save_quality_run(
        dataset="orders",
        rows_analyzed=len(df),
        quality_score=quality_score,
        issues_found=len(quality_issues),
    )

    previous_run = get_previous_run(
        dataset="orders",
        current_run_id=current_run_id,
    )

    previous_score = (
        previous_run["quality_score"]
        if previous_run
        else None
    )

    # 6. Run Hybrid Detection
    hybrid_report = run_hybrid_detection(
        df=df,
        id_column=ID_COLUMN,
        quality_issues=quality_issues,
        contamination=0.01,
    )

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    hybrid_report_path = (
        REPORT_DIR / "hybrid_quality_report.csv"
    )

    hybrid_report.to_csv(
        hybrid_report_path,
        index=False,
    )

    print(
        f"Hybrid detections: "
        f"{int(hybrid_report['is_anomaly'].sum()):,}"
    )

    # 7. Build AI context
    context = build_quality_context(
        dataset_name="orders",
        df=df,
        quality_issues=quality_issues,
        quality_score=quality_score,
        hybrid_report=hybrid_report,
        previous_score=previous_score,
        warning_threshold=thresholds["warning"],
        critical_threshold=thresholds["critical"],
        id_column=ID_COLUMN,
    )

    # 8. Save AI context
    output_path = REPORT_DIR / "ai_context.json"

    save_quality_context(
        context=context,
        output_path=str(output_path),
    )

    print()
    print("=" * 60)
    print("AI CONTEXT SUMMARY")
    print("=" * 60)

    print(f"Dataset: {context['dataset']}")
    print(f"Quality score: {context['quality_score']}")
    print(f"Previous score: {context['previous_score']}")
    print(f"Status: {context['status']}")
    print(
        f"Total issue categories: "
        f"{context['total_issue_categories']}"
    )
    print(
        f"Total suspicious records: "
        f"{context['detection_summary']['total_suspicious']}"
    )

    print()
    print(f"Context saved to: {output_path}")


if __name__ == "__main__":
    main()