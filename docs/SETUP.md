# Setup Guide

## Prerequisites

- Docker & Docker Compose
- Python 3.12+
- A GitLab account with a personal access token (`api`, `read_repository` scopes)
- An Elasticsearch cluster with a read-only API key on the `production-errors` index
- A Google Cloud project with Vertex AI enabled (for the LLM backbone)

## Quick Start (local)

```bash
# 1. Clone and enter the repo
git clone https://github.com/your-org/testguard.git
cd testguard

# 2. Copy and fill environment variables
cp .env.example .env
# Edit .env with your real values

# 3. Start everything
bash scripts/run_local.sh
```

The API will be at `http://localhost:8080` and the dashboard at `http://localhost:5173`.

## Running tests

```bash
pip install -r requirements.txt
bash scripts/test.sh
```

## Deploy to Cloud Run

```bash
export GOOGLE_CLOUD_PROJECT=my-project
bash scripts/deploy.sh
```

## GitLab Webhook Setup

1. In GitLab → Settings → Webhooks, add:
   - URL: `https://<your-cloud-run-url>/scan/pr`
   - Secret token: the value of `GITLAB_WEBHOOK_SECRET` in `.env`
   - Trigger: **Merge request events**

2. TestGuard will automatically scan any new MR.

## Cloud Scheduler Setup

```bash
gcloud scheduler jobs create http testguard-daily \
  --schedule="0 0 * * *" \
  --uri="https://<your-cloud-run-url>/scan/scheduled" \
  --http-method=POST \
  --location=us-central1
```
