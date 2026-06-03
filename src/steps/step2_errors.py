"""STEP 2 — Correlate coverage gaps with production error logs."""

import structlog
from datetime import datetime, timezone

from src.integrations.elasticsearch_client import ElasticsearchClient
from src.models.coverage import CoverageGap
from src.models.errors import ProductionError
from src.models.scan_result import PriorityItem
from config.settings import settings

log = structlog.get_logger(__name__)


async def correlate_production_errors(
    elastic: ElasticsearchClient,
    gaps: list[CoverageGap],
) -> list[PriorityItem]:
    """Cross-reference low-coverage functions with prod error frequency."""
    log.info("step2.started", coverage_gaps=len(gaps))

    raw_errors = await elastic.get_top_errors(
        days=settings.error_lookback_days,
        top_n=settings.top_n_errors,
    )

    error_map: dict[tuple[str, str], ProductionError] = {}
    for e in raw_errors:
        key = (e["file_path"], e["function_name"])
        error_map[key] = ProductionError(
            file_path=e["file_path"],
            function_name=e["function_name"],
            error_type=e["error_type"],
            error_message=e["error_message"],
            stack_trace=e.get("stack_trace", ""),
            frequency_30d=e["frequency_30d"],
            last_occurrence=datetime.fromisoformat(e["last_occurrence"]),
            line_number=e.get("line_number"),
        )

    priority_queue: list[PriorityItem] = []
    now = datetime.now(timezone.utc)

    for gap in gaps:
        key = (gap.file_path, gap.function_name)
        error = error_map.get(key)
        if error is None:
            continue

        days_ago = (now - error.last_occurrence.replace(tzinfo=timezone.utc)).days
        recency_weight = max(0.1, 1 - (days_ago / 30))
        coverage_divisor = max(gap.coverage_pct, 1)
        priority_score = (error.frequency_30d * recency_weight) / coverage_divisor

        estimated = int(error.frequency_30d * (1 - gap.coverage_pct / 100))

        priority_queue.append(
            PriorityItem(
                file=gap.file_path,
                function=gap.function_name,
                current_coverage=gap.coverage_pct,
                prod_errors_30d=error.frequency_30d,
                error_type=f"{error.error_type}: {error.error_message}",
                priority_score=round(priority_score, 2),
                estimated_error_reduction=f"~{estimated} errors/month",
            )
        )

    priority_queue.sort(key=lambda x: x.priority_score, reverse=True)
    top = priority_queue[: settings.priority_queue_size]

    log.info("step2.complete", priority_items=len(top))
    return top
