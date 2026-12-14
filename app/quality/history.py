
import sqlite3

from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "quality_history.db"


def initialize_database():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS quality_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_timestamp TEXT NOT NULL,
                dataset TEXT NOT NULL,
                rows_analyzed INTEGER NOT NULL,
                quality_score REAL NOT NULL,
                issues_found INTEGER NOT NULL
            )
        """)


def save_quality_run(
    dataset: str,
    rows_analyzed: int,
    quality_score: float,
    issues_found: int,
) -> int:

    timestamp = datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    )

    with sqlite3.connect(DATABASE_PATH) as connection:
        cursor = connection.execute("""
            INSERT INTO quality_runs (
                run_timestamp,
                dataset,
                rows_analyzed,
                quality_score,
                issues_found
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            timestamp,
            dataset,
            rows_analyzed,
            quality_score,
            issues_found,
        ))

        return cursor.lastrowid


def get_previous_run(dataset: str, current_run_id: int):
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row

        result = connection.execute("""
            SELECT *
            FROM quality_runs
            WHERE dataset = ?
              AND id < ?
            ORDER BY id DESC
            LIMIT 1
        """, (dataset, current_run_id)).fetchone()

        return dict(result) if result else None
