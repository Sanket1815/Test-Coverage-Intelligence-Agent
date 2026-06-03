# 🛡️ TestGuard — Test Coverage Intelligence Agent

> Autonomously identifies untested code paths that cause production failures, writes targeted tests, and opens a GitLab MR for human review.

[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## What it does

TestGuard runs a 6-step workflow on a schedule or when a GitLab MR is opened:

| Step | Action |
|------|--------|
| 1 | Fetch function-level coverage from GitLab CI |
| 2 | Query Elasticsearch for the top production error paths (last 30 days) |
| 3 | Cross-reference → build a priority queue ranked by `(errors × recency) / coverage` |
| 4 | Analyse root cause from source code + stack traces |
| 5 | Write targeted tests in the project's existing framework |
| 6 | Open a GitLab MR (never auto-merged) + output a JSON summary |

## Stack

| Layer | Technology |
|-------|-----------|
| Agent engine | LangGraph + Vertex AI (Gemini Pro) |
| GitLab integration | GitLab MCP Server |
| Error data | Elasticsearch MCP Server |
| API | FastAPI + Uvicorn |
| Frontend | React + Vite + Recharts |
| Hosting | Google Cloud Run |
| Scheduler | Google Cloud Scheduler |

## Project Structure

```
.
├── main.py                    # FastAPI entrypoint
├── Dockerfile                 # Backend container
├── docker-compose.yml         # Local dev stack
├── requirements.txt
├── pyproject.toml             # pytest / ruff / mypy config
├── .env.example
│
├── config/
│   ├── settings.py            # Pydantic settings
│   └── logging.yaml
│
├── src/
│   ├── agent/
│   │   └── testguard.py       # LangGraph orchestrator
│   ├── steps/                 # One file per workflow step
│   │   ├── step1_coverage.py
│   │   ├── step2_errors.py
│   │   ├── step3_analysis.py
│   │   ├── step4_tests.py
│   │   ├── step5_pr.py
│   │   └── step6_report.py
│   ├── generators/            # Language-specific test writers
│   │   ├── base_writer.py
│   │   ├── python_writer.py   # pytest
│   │   ├── js_writer.py       # Jest
│   │   ├── go_writer.py       # testing package
│   │   ├── java_writer.py     # JUnit 5
│   │   ├── ruby_writer.py     # RSpec
│   │   └── csharp_writer.py   # xUnit
│   ├── integrations/
│   │   ├── gitlab_client.py
│   │   └── elasticsearch_client.py
│   ├── models/
│   │   ├── coverage.py
│   │   ├── errors.py
│   │   └── scan_result.py
│   └── utils/
│       ├── logger.py
│       ├── language_detector.py
│       └── syntax_checker.py
│
├── frontend/                  # React dashboard
│   ├── src/
│   │   ├── App.tsx
│   │   └── components/
│   │       ├── Dashboard.tsx  # Trend chart + priority table
│   │       ├── PRList.tsx
│   │       ├── ManualScan.tsx
│   │       └── JSONViewer.tsx
│   └── Dockerfile
│
├── tests/
│   ├── unit/
│   │   ├── test_language_detector.py
│   │   ├── test_syntax_checker.py
│   │   ├── test_writers.py
│   │   ├── test_step2_errors.py
│   │   └── test_step6_report.py
│   └── integration/
│       ├── test_gitlab_integration.py
│       └── test_elastic_integration.py
│
├── docs/
│   ├── ARCHITECTURE.md
│   └── SETUP.md
│
└── scripts/
    ├── run_local.sh
    ├── test.sh
    └── deploy.sh
```

## Quick start

```bash
cp .env.example .env   # fill in your tokens
bash scripts/run_local.sh
```

Full setup instructions: [docs/SETUP.md](docs/SETUP.md)

## Critical rules

1. **Never auto-merges** any MR — always requires human review
2. **Never modifies** production code — only test files
3. **Never deletes** existing tests
4. **Always mocks** external dependencies in generated tests
5. **Always syntax-checks** generated code before committing

## License

[MIT](LICENSE)
