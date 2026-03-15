"""Operational hardening tests for correlation IDs and logging hooks."""

import logging

from fastapi.testclient import TestClient
import pytest

from app.domain.models.enums import ResumeSource
from app.domain.services.application_workspace_service import application_workspace_service
from app.infra.repositories.workspace_repository import workspace_repository
from app.main import app


@pytest.fixture(autouse=True)
def clear_workspace_store() -> None:
    workspace_repository.clear()


def test_correlation_id_header_is_generated_when_missing() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.headers.get("X-Correlation-ID")


def test_correlation_id_header_is_propagated_when_provided() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/health", headers={"X-Correlation-ID": "corr-123"})

    assert response.status_code == 200
    assert response.headers.get("X-Correlation-ID") == "corr-123"


def test_error_response_schema_remains_stable() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/applications/app_missing")

    assert response.status_code == 404
    payload = response.json()["error"]
    assert isinstance(payload["code"], str)
    assert isinstance(payload["message"], str)
    assert isinstance(payload["details"], dict)
    assert payload["details"]["application_id"] == "app_missing"


def test_request_completed_log_hook_emits_structured_event(caplog: pytest.LogCaptureFixture) -> None:
    client = TestClient(app)
    caplog.set_level(logging.INFO)

    client.get("/api/v1/health")

    assert any('"event": "request_completed"' in record.message for record in caplog.records)


def test_workflow_transition_log_hook_emits_event(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO)
    workspace = application_workspace_service.create_workspace(
        target_role="Backend Engineer",
        company_name="Acme",
    )

    application_workspace_service.select_resume_source(
        application_id=workspace.application_id,
        source=ResumeSource.UPLOAD,
        resume_id=None,
        raw_text="Built Python APIs.",
        file_name="resume.pdf",
    )

    assert any('"event": "workflow_transition"' in record.message for record in caplog.records)
