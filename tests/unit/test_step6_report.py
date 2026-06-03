"""Unit tests for Step 6 — report building."""

from src.models.scan_result import PriorityItem
from src.steps.step6_report import build_report


def test_build_report_counts_written_tests():
    items = [
        PriorityItem(
            file="a.py", function="foo", current_coverage=10.0,
            prod_errors_30d=100, error_type="E", test_written=True,
        ),
        PriorityItem(
            file="b.py", function="bar", current_coverage=20.0,
            prod_errors_30d=50, error_type="E2", test_written=False,
        ),
    ]
    written = [{"item": items[0], "test_file_path": "test_a.py", "framework": "pytest"}]

    report = build_report(
        project_name="my/repo",
        gaps_found=5,
        priority_items=items,
        written_tests=written,
        pr_url="https://gitlab.com/mr/1",
    )

    assert report.tests_written == 1
    assert report.prod_errors_targeted == 100
    assert report.pr_url == "https://gitlab.com/mr/1"
    assert report.next_scan_scheduled is not None
