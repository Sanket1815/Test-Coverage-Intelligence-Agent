"""Integration tests for the GitLab client (requires a running MCP server)."""

import pytest
import respx
import httpx

from src.integrations.gitlab_client import GitLabClient

BASE = "http://gitlab-mcp:3000"


@pytest.mark.asyncio
async def test_get_coverage_report_parses_response():
    with respx.mock(base_url=BASE) as mock:
        mock.post("/tools/get_coverage_report").mock(
            return_value=httpx.Response(
                200,
                json={
                    "files": [
                        {
                            "filename": "src/payment/processor.py",
                            "functions": [
                                {"name": "validate_card", "coverage": 12.0, "lines_covered": 3, "lines_total": 25}
                            ],
                        }
                    ]
                },
            )
        )
        client = GitLabClient(base_url=BASE)
        result = await client.get_coverage_report(project_id=1)
        assert "files" in result
        assert result["files"][0]["filename"] == "src/payment/processor.py"
        await client.close()


@pytest.mark.asyncio
async def test_create_branch_calls_correct_endpoint():
    with respx.mock(base_url=BASE) as mock:
        route = mock.post("/tools/create_branch").mock(
            return_value=httpx.Response(200, json={"branch": "testguard/fix"})
        )
        client = GitLabClient(base_url=BASE)
        await client.create_branch(project_id=1, branch="testguard/fix")
        assert route.called
        await client.close()
