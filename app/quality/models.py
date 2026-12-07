from dataclasses import dataclass
from typing import Optional


@dataclass
class QualityIssue:
    check_name: str
    issue_type: str
    column: Optional[str]
    affected_rows: int
    severity: str
    description: str
    row_ids: list