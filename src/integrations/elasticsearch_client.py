"""Thin wrapper around the Elasticsearch MCP server."""

from datetime import datetime, timedelta, timezone
import httpx
import structlog

from config.settings import settings

log = structlog.get_logger(__name__)

MCP_BASE = "http://elastic-mcp:3001"


class ElasticsearchClient:
    def __init__(self, base_url: str = MCP_BASE) -> None:
        self._http = httpx.AsyncClient(base_url=base_url, timeout=30)

    async def get_top_errors(
        self,
        days: int = 30,
        top_n: int = 50,
    ) -> list[dict]:
        """Aggregate errors by file+function, sorted by frequency DESC."""
        since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        query = {
            "index": settings.elasticsearch_index_errors,
            "body": {
                "query": {
                    "range": {"@timestamp": {"gte": since}}
                },
                "aggs": {
                    "by_file_function": {
                        "composite": {
                            "size": top_n,
                            "sources": [
                                {"file_path": {"terms": {"field": "file_path.keyword"}}},
                                {"function_name": {"terms": {"field": "function_name.keyword"}}},
                            ],
                        },
                        "aggs": {
                            "error_type": {"terms": {"field": "error_type.keyword", "size": 1}},
                            "error_message": {"terms": {"field": "error_message.keyword", "size": 1}},
                            "last_occurrence": {"max": {"field": "@timestamp"}},
                            "sample_trace": {"top_hits": {"size": 1, "_source": ["stack_trace", "line_number"]}},
                        },
                    }
                },
                "size": 0,
            },
        }
        resp = await self._http.post("/tools/search", json=query)
        resp.raise_for_status()
        return self._parse_aggregation(resp.json())

    def _parse_aggregation(self, raw: dict) -> list[dict]:
        buckets = (
            raw.get("aggregations", {})
            .get("by_file_function", {})
            .get("buckets", [])
        )
        results = []
        for bucket in buckets:
            key = bucket["key"]
            sample = bucket["sample_trace"]["hits"]["hits"]
            source = sample[0]["_source"] if sample else {}
            results.append(
                {
                    "file_path": key["file_path"],
                    "function_name": key["function_name"],
                    "frequency_30d": bucket["doc_count"],
                    "last_occurrence": bucket["last_occurrence"]["value_as_string"],
                    "error_type": bucket["error_type"]["buckets"][0]["key"] if bucket["error_type"]["buckets"] else "",
                    "error_message": bucket["error_message"]["buckets"][0]["key"] if bucket["error_message"]["buckets"] else "",
                    "stack_trace": source.get("stack_trace", ""),
                    "line_number": source.get("line_number"),
                }
            )
        return sorted(results, key=lambda x: x["frequency_30d"], reverse=True)

    async def close(self) -> None:
        await self._http.aclose()
