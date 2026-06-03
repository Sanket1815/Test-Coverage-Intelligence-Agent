"""Core LangGraph agent that orchestrates the 6-step TestGuard workflow."""

import structlog
from langgraph.graph import StateGraph, END

from src.integrations.gitlab_client import GitLabClient
from src.integrations.elasticsearch_client import ElasticsearchClient
from src.steps import (
    fetch_coverage_baseline,
    correlate_production_errors,
    analyze_root_cause,
    write_targeted_tests,
    open_gitlab_pr,
    build_report,
)
from src.models.scan_result import ScanResult
from config.settings import settings

log = structlog.get_logger(__name__)


class AgentState(dict):
    """Typed state dict passed between LangGraph nodes."""


class TestGuardAgent:
    def __init__(self) -> None:
        self._gitlab = GitLabClient()
        self._elastic = ElasticsearchClient()
        self._graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        g = StateGraph(AgentState)

        g.add_node("fetch_coverage", self._node_fetch_coverage)
        g.add_node("correlate_errors", self._node_correlate_errors)
        g.add_node("analyze", self._node_analyze)
        g.add_node("write_tests", self._node_write_tests)
        g.add_node("open_pr", self._node_open_pr)
        g.add_node("report", self._node_report)

        g.set_entry_point("fetch_coverage")
        g.add_edge("fetch_coverage", "correlate_errors")
        g.add_edge("correlate_errors", "analyze")
        g.add_edge("analyze", "write_tests")
        g.add_edge("write_tests", "open_pr")
        g.add_edge("open_pr", "report")
        g.add_edge("report", END)

        return g.compile()

    # ── Node implementations ────────────────────────────────────────────────

    async def _node_fetch_coverage(self, state: AgentState) -> AgentState:
        project_id = state["project_id"]
        gaps = await fetch_coverage_baseline(self._gitlab, project_id)
        return {**state, "gaps": gaps, "gaps_found": len(gaps)}

    async def _node_correlate_errors(self, state: AgentState) -> AgentState:
        priority_queue = await correlate_production_errors(
            self._elastic, state["gaps"]
        )
        return {**state, "priority_queue": priority_queue}

    async def _node_analyze(self, state: AgentState) -> AgentState:
        enriched = await analyze_root_cause(
            self._gitlab,
            self._elastic,
            state["priority_queue"],
            state["project_id"],
        )
        return {**state, "enriched": enriched}

    async def _node_write_tests(self, state: AgentState) -> AgentState:
        written = await write_targeted_tests(state["enriched"])
        return {**state, "written_tests": written}

    async def _node_open_pr(self, state: AgentState) -> AgentState:
        pr_url = await open_gitlab_pr(
            self._gitlab,
            state["project_id"],
            state["written_tests"],
            state["priority_queue"],
        )
        return {**state, "pr_url": pr_url}

    async def _node_report(self, state: AgentState) -> AgentState:
        result = build_report(
            project_name=state.get("project_name", str(state["project_id"])),
            gaps_found=state["gaps_found"],
            priority_items=state["priority_queue"],
            written_tests=state["written_tests"],
            pr_url=state["pr_url"],
        )
        return {**state, "result": result}

    # ── Public API ──────────────────────────────────────────────────────────

    async def run_full_scan(self, project_id: int | None = None) -> ScanResult:
        pid = project_id or settings.gitlab_project_id
        log.info("agent.full_scan.start", project_id=pid)
        final = await self._graph.ainvoke(
            {"project_id": pid, "scan_mode": "full"}
        )
        result: ScanResult = final["result"]
        log.info(
            "agent.full_scan.done",
            tests_written=result.tests_written,
            pr_url=result.pr_url,
        )
        return result

    async def run_pr_scan(self, project_id: int, mr_iid: int) -> ScanResult:
        log.info("agent.pr_scan.start", project_id=project_id, mr_iid=mr_iid)
        changed_files = await self._gitlab.get_mr_changed_files(project_id, mr_iid)
        final = await self._graph.ainvoke(
            {
                "project_id": project_id,
                "mr_iid": mr_iid,
                "changed_files": changed_files,
                "scan_mode": "pr",
            }
        )
        return final["result"]

    async def get_scan_history(self) -> list[dict]:
        return []
