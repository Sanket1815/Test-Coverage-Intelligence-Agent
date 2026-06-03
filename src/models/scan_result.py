"""Pydantic models for scan inputs and outputs."""

from datetime import datetime
from pydantic import BaseModel, Field


class ScanRequest(BaseModel):
    project_id: int | None = None
    mr_iid: int | None = None


class PriorityItem(BaseModel):
    file: str
    function: str
    current_coverage: float
    prod_errors_30d: int
    error_type: str
    test_written: bool = False
    estimated_error_reduction: str = ""
    priority_score: float = 0.0


class ScanResult(BaseModel):
    scan_timestamp: datetime = Field(default_factory=datetime.utcnow)
    repository: str = ""
    total_coverage_gaps_found: int = 0
    prod_errors_targeted: int = 0
    tests_written: int = 0
    pr_url: str = ""
    priority_queue: list[PriorityItem] = []
    skipped: list[str] = []
    next_scan_scheduled: datetime | None = None
    message: str = ""
