"""FastAPI entrypoint for TestGuard."""

import hmac
import hashlib
import structlog

from fastapi import FastAPI, Request, Header, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware

from src.agent.testguard import TestGuardAgent
from src.models.scan_result import ScanRequest, ScanResult
from config.settings import settings

log = structlog.get_logger()

app = FastAPI(
    title="TestGuard",
    description="Autonomous Test Coverage Intelligence Agent",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = TestGuardAgent()


# ─── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


# ─── Scheduled full-repo scan ──────────────────────────────────────────────────

@app.post("/scan/scheduled", response_model=ScanResult)
async def scheduled_scan(background_tasks: BackgroundTasks):
    """Triggered by Cloud Scheduler every 24 hours."""
    log.info("scheduled_scan.started")
    background_tasks.add_task(agent.run_full_scan)
    return {"message": "Scheduled scan queued"}


# ─── On-demand scan ───────────────────────────────────────────────────────────

@app.post("/scan/manual", response_model=ScanResult)
async def manual_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    """Triggered manually from the dashboard."""
    log.info("manual_scan.started", project_id=request.project_id)
    background_tasks.add_task(agent.run_full_scan, project_id=request.project_id)
    return {"message": "Manual scan queued", "project_id": request.project_id}


# ─── GitLab MR webhook ────────────────────────────────────────────────────────

@app.post("/scan/pr")
async def pr_scan(
    request: Request,
    background_tasks: BackgroundTasks,
    x_gitlab_token: str = Header(None),
):
    """Triggered when a GitLab MR is opened."""
    _verify_gitlab_webhook(x_gitlab_token)

    payload = await request.json()
    event = payload.get("object_kind")
    if event != "merge_request":
        return {"message": "ignored", "event": event}

    mr_iid = payload["object_attributes"]["iid"]
    project_id = payload["project"]["id"]
    log.info("pr_scan.started", project_id=project_id, mr_iid=mr_iid)

    background_tasks.add_task(agent.run_pr_scan, project_id=project_id, mr_iid=mr_iid)
    return {"message": "PR scan queued", "mr_iid": mr_iid}


# ─── Scan history (for dashboard) ─────────────────────────────────────────────

@app.get("/scans")
async def list_scans():
    """Return recent scan summaries stored in Elasticsearch."""
    return await agent.get_scan_history()


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _verify_gitlab_webhook(token: str | None) -> None:
    secret = settings.gitlab_webhook_secret
    if not secret:
        return
    if not token or not hmac.compare_digest(token, secret):
        raise HTTPException(status_code=401, detail="Invalid webhook token")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=settings.port, reload=True)
