# TestGuard Architecture

## Overview

TestGuard is a stateless, event-driven agent that runs on Google Cloud Run. It connects two external data sources — GitLab (via MCP) and Elasticsearch (via MCP) — and uses LangGraph to orchestrate a deterministic 6-step workflow.

## Request Flow

```
┌──────────────────────┐
│  Trigger (3 types)   │
│  • Cloud Scheduler   │
│  • GitLab Webhook    │
│  • Manual (REST)     │
└──────────┬───────────┘
           │ HTTP POST
           ▼
┌──────────────────────┐
│  FastAPI (main.py)   │
│  /scan/scheduled     │
│  /scan/pr            │
│  /scan/manual        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────────────────────────────────────────┐
│               LangGraph State Machine                     │
│                                                          │
│  [Step 1] fetch_coverage  ──►  GitLab MCP               │
│      │                                                   │
│  [Step 2] correlate_errors ──►  Elasticsearch MCP       │
│      │                                                   │
│  [Step 3] analyze          ──►  GitLab + Elastic         │
│      │                                                   │
│  [Step 4] write_tests      ──►  Test Generators          │
│      │                                                   │
│  [Step 5] open_pr          ──►  GitLab MCP               │
│      │                                                   │
│  [Step 6] report           ──►  JSON output              │
└──────────────────────────────────────────────────────────┘
```

## Key Design Decisions

**Stateless by design**: All state lives in GitLab branches/MRs and Elasticsearch indices. The agent itself writes nothing to disk and holds no database.

**MCP for integrations**: Both GitLab and Elasticsearch are accessed through standardised MCP servers running as Docker sidecars. This means the core agent never directly holds API credentials in-process — credentials stay inside the MCP server containers.

**LangGraph for orchestration**: Each of the 6 steps is a typed node. The graph enforces step ordering and makes it trivial to add future steps (e.g., Slack notification) without touching existing nodes.

**Language-agnostic writers**: Each language has its own `BaseTestWriter` subclass under `src/generators/`. Adding a new language means creating one file and registering it in `WRITER_MAP`.

**No auto-merge**: TestGuard opens a draft MR but never merges. Human review is mandatory.
