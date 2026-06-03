"""STEP 6 — Build the structured JSON summary."""

from datetime import datetime, timedelta, timezone

from src.models.scan_result import ScanResult, PriorityItem


def build_report(
    project_name: str,
    gaps_found: int,
    priority_items: list[PriorityItem],
    written_tests: list[dict],
    pr_url: str,
    skipped: list[str] | None = None,
) -> ScanResult:
    prod_errors_targeted = sum(
        i.prod_errors_30d for i in priority_items if i.test_written
    )
    next_scan = datetime.now(timezone.utc) + timedelta(hours=24)

    return ScanResult(
        scan_timestamp=datetime.now(timezone.utc),
        repository=project_name,
        total_coverage_gaps_found=gaps_found,
        prod_errors_targeted=prod_errors_targeted,
        tests_written=len(written_tests),
        pr_url=pr_url,
        priority_queue=priority_items,
        skipped=skipped or [],
        next_scan_scheduled=next_scan,
    )
