"""Pydantic models for coverage data."""

from datetime import datetime
from pydantic import BaseModel, Field


class FunctionCoverage(BaseModel):
    file_path: str
    function_name: str
    coverage_pct: float = Field(ge=0, le=100)
    lines_covered: int = 0
    lines_total: int = 0
    last_modified: datetime | None = None


class CoverageGap(BaseModel):
    """A function below the coverage threshold, possibly recently modified."""

    file_path: str
    function_name: str
    coverage_pct: float
    recently_modified: bool = False
    days_since_modified: int | None = None
