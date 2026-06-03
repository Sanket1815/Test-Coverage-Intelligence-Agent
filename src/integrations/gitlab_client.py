"""Thin wrapper around the GitLab MCP server."""

from datetime import datetime, timedelta, timezone
import httpx
import structlog

from config.settings import settings

log = structlog.get_logger(__name__)

MCP_BASE = "http://gitlab-mcp:3000"


class GitLabClient:
    def __init__(self, base_url: str = MCP_BASE) -> None:
        self._http = httpx.AsyncClient(base_url=base_url, timeout=30)

    async def get_coverage_report(self, project_id: int) -> dict:
        """Fetch the latest pipeline coverage report for a project."""
        resp = await self._http.post(
            "/tools/get_coverage_report",
            json={"project_id": project_id},
        )
        resp.raise_for_status()
        return resp.json()

    async def get_recent_files(self, project_id: int, days: int = 14) -> list[str]:
        """Return file paths modified within the last `days` days."""
        since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        resp = await self._http.post(
            "/tools/list_projects",
            json={"project_id": project_id, "since": since},
        )
        resp.raise_for_status()
        return resp.json().get("modified_files", [])

    async def get_file_contents(self, project_id: int, file_path: str) -> str:
        resp = await self._http.post(
            "/tools/get_file_contents",
            json={"project_id": project_id, "file_path": file_path},
        )
        resp.raise_for_status()
        return resp.json().get("content", "")

    async def get_mr_changed_files(self, project_id: int, mr_iid: int) -> list[str]:
        resp = await self._http.post(
            "/tools/get_merge_requests",
            json={"project_id": project_id, "mr_iid": mr_iid},
        )
        resp.raise_for_status()
        return resp.json().get("changed_files", [])

    async def create_branch(self, project_id: int, branch: str, ref: str = "main") -> None:
        resp = await self._http.post(
            "/tools/create_branch",
            json={"project_id": project_id, "branch": branch, "ref": ref},
        )
        resp.raise_for_status()

    async def create_file(
        self,
        project_id: int,
        branch: str,
        file_path: str,
        content: str,
        commit_message: str,
    ) -> None:
        resp = await self._http.post(
            "/tools/create_file",
            json={
                "project_id": project_id,
                "branch": branch,
                "file_path": file_path,
                "content": content,
                "commit_message": commit_message,
            },
        )
        resp.raise_for_status()

    async def create_merge_request(
        self,
        project_id: int,
        source_branch: str,
        title: str,
        description: str,
        assignee_ids: list[int],
        labels: list[str],
    ) -> str:
        """Create MR and return its URL."""
        resp = await self._http.post(
            "/tools/create_merge_request",
            json={
                "project_id": project_id,
                "source_branch": source_branch,
                "target_branch": "main",
                "title": title,
                "description": description,
                "assignee_ids": assignee_ids,
                "labels": labels,
                "remove_source_branch": True,
            },
        )
        resp.raise_for_status()
        return resp.json().get("web_url", "")

    async def get_last_committer_id(self, project_id: int, file_path: str) -> int | None:
        """Return GitLab user ID of the last developer who touched the file."""
        resp = await self._http.post(
            "/tools/get_pipeline_details",
            json={"project_id": project_id, "file_path": file_path},
        )
        resp.raise_for_status()
        return resp.json().get("last_committer_id")

    async def close(self) -> None:
        await self._http.aclose()
