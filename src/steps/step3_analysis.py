"""STEP 3 — Analyse root cause for each priority item."""

import structlog

from src.integrations.gitlab_client import GitLabClient
from src.integrations.elasticsearch_client import ElasticsearchClient
from src.models.scan_result import PriorityItem
from config.settings import settings

log = structlog.get_logger(__name__)


async def analyze_root_cause(
    gitlab: GitLabClient,
    elastic: ElasticsearchClient,
    items: list[PriorityItem],
    project_id: int,
) -> list[dict]:
    """Enrich each priority item with source code and stack traces."""
    log.info("step3.started", items=len(items))
    enriched: list[dict] = []

    for item in items:
        source = await gitlab.get_file_contents(project_id, item.file)
        raw_errors = await elastic.get_top_errors(days=settings.error_lookback_days, top_n=1)
        stack_trace = ""
        for e in raw_errors:
            if e["file_path"] == item.file and e["function_name"] == item.function:
                stack_trace = e.get("stack_trace", "")
                break

        enriched.append(
            {
                "item": item,
                "source_code": source,
                "stack_trace": stack_trace,
                "missing_scenario": _infer_missing_scenario(
                    item.error_type, stack_trace, source
                ),
            }
        )

    log.info("step3.complete", enriched=len(enriched))
    return enriched


def _infer_missing_scenario(error_type: str, stack_trace: str, source: str) -> str:
    """Heuristic: extract the edge case from the error context."""
    hints: list[str] = []

    if "None" in error_type or "NoneType" in error_type:
        hints.append("null/None input value")
    if "index" in error_type.lower() or "IndexError" in error_type:
        hints.append("empty collection access")
    if "key" in error_type.lower() or "KeyError" in error_type:
        hints.append("missing dictionary key")
    if "value" in error_type.lower() or "ValueError" in error_type:
        hints.append("invalid input format")
    if "timeout" in error_type.lower():
        hints.append("slow/unreachable external service")
    if "permission" in error_type.lower() or "auth" in error_type.lower():
        hints.append("missing or invalid credentials")

    if hints:
        return f"Edge case: {', '.join(hints)}"
    return "Edge case: unexpected input — see stack trace for details"
