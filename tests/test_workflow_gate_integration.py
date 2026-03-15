"""Workflow gate integration tests (no implicit step progression)."""

from fastapi.testclient import TestClient
import pytest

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


def _workflow_map(client: TestClient, application_id: str) -> dict[str, str]:
    response = client.get(f"/api/v1/applications/{application_id}/workflow-state")
    items = response.json()["data"]["workflow_state"]
    return {item["step"]: item["progress"] for item in items}


def test_no_auto_step_progression_before_explicit_trigger() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    client.post(
        f"/api/v1/applications/{application_id}/resume/select",
        json={
            "source": "upload",
            "raw_text": "Built Python services.",
            "file_name": "resume.pdf",
        },
    )
    client.post(
        f"/api/v1/applications/{application_id}/job-descriptions/analyze",
        json={"jd_text": "Must have Python and FastAPI. Location: Remote."},
    )
    client.post(f"/api/v1/applications/{application_id}/resumes/polish")
    client.post(f"/api/v1/applications/{application_id}/company-intel/fetch")

    workflow = _workflow_map(client, application_id)
    assert workflow["resume_selected"] == "done"
    assert workflow["jd_analyzed"] == "done"
    assert workflow["resume_polished"] == "done"
    assert workflow["company_intel_fetched"] == "done"
    assert workflow["communication_generated"] == "pending"
    assert workflow["interview_prep_generated"] == "pending"

    workspace = client.get(f"/api/v1/applications/{application_id}").json()["data"]
    assert workspace["artifacts"] == []


def test_explicit_endpoints_only_advance_their_own_downstream_steps() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    before = _workflow_map(client, application_id)
    assert set(before.values()) == {"pending"}

    cover_response = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate"
    )
    assert cover_response.status_code == 200
    after_cover = _workflow_map(client, application_id)
    assert after_cover["communication_generated"] == "done"
    assert after_cover["interview_prep_generated"] == "pending"

    interview_response = client.post(
        f"/api/v1/applications/{application_id}/interview-prep/generate"
    )
    assert interview_response.status_code == 200
    after_interview = _workflow_map(client, application_id)
    assert after_interview["communication_generated"] == "done"
    assert after_interview["interview_prep_generated"] == "done"

    workspace = client.get(f"/api/v1/applications/{application_id}").json()["data"]
    artifact_types = {item["artifact_type"] for item in workspace["artifacts"]}
    assert "cover_letter" in artifact_types
    assert "interview_prep" in artifact_types
    assert "cold_message" not in artifact_types
