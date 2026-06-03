#!/usr/bin/env bash
# Run the agent's own test suite.
set -euo pipefail

echo "Running TestGuard unit + integration tests…"
python -m pytest tests/ -v --tb=short "$@"
