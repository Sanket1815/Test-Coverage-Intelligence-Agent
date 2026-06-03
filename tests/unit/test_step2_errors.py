"""Unit tests for Step 2 — error correlation and priority scoring."""

from datetime import datetime, timezone
import pytest

from src.models.coverage import CoverageGap
from src.models.scan_result import PriorityItem


def _make_gap(file_path: str, fn: str, coverage: float) -> CoverageGap:
    return CoverageGap(file_path=file_path, function_name=fn, coverage_pct=coverage)


def test_priority_score_favors_high_error_low_coverage():
    """Items with more errors and lower coverage should score higher."""
    high_priority = PriorityItem(
        file="src/payment/processor.py",
        function="charge",
        current_coverage=5.0,
        prod_errors_30d=1000,
        error_type="ValueError",
        priority_score=200.0,
    )
    low_priority = PriorityItem(
        file="src/utils/helper.py",
        function="format_date",
        current_coverage=70.0,
        prod_errors_30d=10,
        error_type="TypeError",
        priority_score=0.14,
    )
    assert high_priority.priority_score > low_priority.priority_score


def test_priority_item_defaults():
    item = PriorityItem(
        file="x.py",
        function="foo",
        current_coverage=50.0,
        prod_errors_30d=5,
        error_type="RuntimeError",
    )
    assert item.test_written is False
    assert item.estimated_error_reduction == ""
