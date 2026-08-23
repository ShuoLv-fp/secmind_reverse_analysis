from __future__ import annotations

import time

from fastapi.testclient import TestClient

from secmind.admission import AdmissionService
from secmind.api import create_app
from secmind.api_runs import _redacted_report
from secmind.schemas import SCHEMA_VERSION, AgentReport, RunStatus


def test_health_and_task_flow(settings) -> None:
    settings.prepare_directories()
    app = create_app(settings)
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        upload = client.post(
            "/api/v1/uploads",
            files={"file": ("bad.py", b"import subprocess\nsubprocess.Popen('x', shell=True)\n")},
        )
        assert upload.status_code == 201
        task = client.post(
            "/api/v1/tasks",
            json={
                "objective": "audit uploaded python code",
                "attachments": [{"ref": upload.json()["ref"]}],
            },
        )
        assert task.status_code == 202
        run_id = task.json()["run_id"]
        status = None
        for _ in range(100):
            response = client.get(f"/api/v1/runs/{run_id}")
            summary = response.json()
            status = summary["status"]
            if status in {"completed", "partial", "failed", "denied"}:
                break
            time.sleep(0.02)
        assert status == "completed"
        assert summary["verified_claims"] > 0
        assert summary["insufficient_claims"] == 0
        assert summary["conflicted_claims"] == 0
        report = client.get(f"/api/v1/runs/{run_id}/report")
        assert report.status_code == 200
        assert report.json()["findings"]
        assert report.json()["evidence"]
        assert report.json()["claim_ids"]
        service = app.state.runtime.service
        state = service.state(run_id)
        assert state.sealed_admission is not None
        sealed_report = AdmissionService.project(state.sealed_admission)
        state.report = AgentReport(
            run_id=run_id,
            status=RunStatus.COMPLETED,
            executive_summary="MUTABLE-REPORT-MUST-NOT-LEAK",
        )
        service.ledger.save_state(state)
        projected = client.get(f"/api/v1/runs/{run_id}/report")
        assert projected.status_code == 200
        assert projected.json() == _redacted_report(sealed_report).model_dump(mode="json")
        assert client.get(f"/api/v1/runs/{run_id}/admission").json()["report"] == projected.json()
        ledger = client.get(f"/api/v1/runs/{run_id}/ledger")
        assert ledger.status_code == 200
        assert ledger.json()["chain_valid"] is True
        assert ledger.json()["schema_version"] == SCHEMA_VERSION
        first_page = client.get(f"/api/v1/runs/{run_id}/ledger?limit=1").json()
        assert first_page["has_more"] is True
        assert first_page["next_sequence"] == 1
