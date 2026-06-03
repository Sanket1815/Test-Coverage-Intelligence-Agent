"""Integration tests for the Elasticsearch client (requires a running MCP server)."""

import pytest
import respx
import httpx
from datetime import datetime

from src.integrations.elasticsearch_client import ElasticsearchClient

BASE = "http://elastic-mcp:3001"


@pytest.mark.asyncio
async def test_get_top_errors_parses_aggregation():
    mock_response = {
        "aggregations": {
            "by_file_function": {
                "buckets": [
                    {
                        "key": {
                            "file_path": "src/payment/processor.py",
                            "function_name": "charge",
                        },
                        "doc_count": 847,
                        "error_type": {"buckets": [{"key": "ValueError"}]},
                        "error_message": {"buckets": [{"key": "invalid date format"}]},
                        "last_occurrence": {"value_as_string": "2026-06-01T12:00:00Z"},
                        "sample_trace": {
                            "hits": {
                                "hits": [{"_source": {"stack_trace": "Traceback...", "line_number": 42}}]
                            }
                        },
                    }
                ]
            }
        }
    }

    with respx.mock(base_url=BASE) as mock:
        mock.post("/tools/search").mock(
            return_value=httpx.Response(200, json=mock_response)
        )
        client = ElasticsearchClient(base_url=BASE)
        errors = await client.get_top_errors(days=30, top_n=10)
        assert len(errors) == 1
        assert errors[0]["file_path"] == "src/payment/processor.py"
        assert errors[0]["frequency_30d"] == 847
        await client.close()
