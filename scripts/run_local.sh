#!/usr/bin/env bash
# Start the full TestGuard stack locally via Docker Compose.
set -euo pipefail

cp -n .env.example .env 2>/dev/null || true
echo "Starting TestGuard stack…"
docker compose up --build
