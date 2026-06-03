"""STEP 1 — Fetch coverage baseline from GitLab."""

import structlog
from datetime import datetime, timedelta, timezone

from src.integrations.gitlab_client import GitLabClient
from src.models.coverage import CoverageGap, FunctionCoverage
from config.settings import settings

log = structlog.get_logger(__name__)


async def fetch_coverage_baseline(
    gitlab: GitLabClient,
    project_id: int,
    threshold: int | None = None,
) -> list[CoverageGap]:
    """Return all functions below the coverage threshold."""
    threshold = threshold or settings.coverage_threshold
    log.info("step1.started", project_id=project_id, threshold=threshold)

    raw = await gitlab.get_coverage_report(project_id)
    functions: list[FunctionCoverage] = _parse_coverage_report(raw)

    recent_files: set[str] = set(
        await gitlab.get_recent_files(project_id, days=14)
    )

    gaps: list[CoverageGap] = []
    for fn in functions:
        if fn.coverage_pct < threshold:
            recently_modified = fn.file_path in recent_files
            days_since = None
            if fn.last_modified:
                delta = datetime.now(timezone.utc) - fn.last_modified.replace(tzinfo=timezone.utc)
                days_since = delta.days

            gaps.append(
                CoverageGap(
                    file_path=fn.file_path,
                    function_name=fn.function_name,
                    coverage_pct=fn.coverage_pct,
                    recently_modified=recently_modified,
                    days_since_modified=days_since,
                )
            )

    log.info("step1.complete", gaps_found=len(gaps))
    return gaps


def _parse_coverage_report(raw: dict) -> list[FunctionCoverage]:
    """Convert GitLab coverage JSON into FunctionCoverage list."""
    results: list[FunctionCoverage] = []
    for file_data in raw.get("files", []):
        file_path = file_data.get("filename", "")
        for fn in file_data.get("functions", []):
            results.append(
                FunctionCoverage(
                    file_path=file_path,
                    function_name=fn.get("name", ""),
                    coverage_pct=float(fn.get("coverage", 0)),
                    lines_covered=fn.get("lines_covered", 0),
                    lines_total=fn.get("lines_total", 0),
                    last_modified=file_data.get("last_modified"),
                )
            )
    return results
