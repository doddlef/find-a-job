"""Resume source selection API and service tests."""

from fastapi.testclient import TestClient
import pytest

from app.domain.models.enums import ResumeSource, WorkflowProgress, WorkflowStep
from app.domain.services.application_workspace_service import application_workspace_service
from app.infra.repositories.workspace_repository import workspace_repository
from app.main import app


@pytest.fixture(autouse=True)
def clear_workspace_store() -> None:
    workspace_repository.clear()


def _create_workspace(client: TestClient) -> str:
    response = client.post(
        "/api/v1/applications",
        json={"target_role": "Backend Engineer", "company_name": "Acme"},
    )
    return response.json()["data"]["application_id"]


def test_select_resume_upload_source_api() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(
        f"/api/v1/applications/{application_id}/resume/select",
        json={
            "source": "upload",
            "raw_text": "Built APIs with FastAPI and PostgreSQL",
            "file_name": "resume.pdf",
        },
    )

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["resume"]["source"] == "upload"
    assert payload["resume"]["raw_text"] == "Built APIs with FastAPI and PostgreSQL"


def test_select_resume_pre_stored_source_api() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(
        f"/api/v1/applications/{application_id}/resume/select",
        json={
            "source": "pre_stored",
            "resume_id": "resume_existing_1",
        },
    )

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["resume"]["source"] == "pre_stored"
    assert payload["resume"]["resume_id"] == "resume_existing_1"


def test_select_resume_invalid_source_api() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(
        f"/api/v1/applications/{application_id}/resume/select",
        json={"source": "drive_sync", "resume_id": "r1"},
    )

    assert response.status_code == 422


def test_select_resume_pre_stored_without_resume_id_api() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(
        f"/api/v1/applications/{application_id}/resume/select",
        json={"source": "pre_stored"},
    )

    assert response.status_code == 422


def test_select_resume_service_updates_workflow_step() -> None:
    workspace = application_workspace_service.create_workspace(
        target_role="Data Analyst",
        company_name="Initech",
    )

    updated = application_workspace_service.select_resume_source(
        application_id=workspace.application_id,
        source=ResumeSource.UPLOAD,
        resume_id=None,
        raw_text="SQL and dashboard experience",
        file_name=None,
    )

    assert updated is not None
    assert updated.resume is not None
    assert updated.resume.source == ResumeSource.UPLOAD

    selected_step = next(
        item for item in updated.workflow_state if item.step == WorkflowStep.RESUME_SELECTED
    )
    assert selected_step.progress == WorkflowProgress.DONE
