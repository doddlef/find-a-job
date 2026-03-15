"""Communication asset API tests."""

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


def _prepare_context_without_communication(client: TestClient, application_id: str) -> None:
    client.post(
        f"/api/v1/applications/{application_id}/resume/select",
        json={
            "source": "upload",
            "raw_text": "Built Python APIs and improved SQL query performance by 30%.",
            "file_name": "resume.pdf",
        },
    )
    client.post(
        f"/api/v1/applications/{application_id}/job-descriptions/analyze",
        json={"jd_text": "Location: Remote\nMust have Python and FastAPI\nPreferred: AWS"},
    )
    client.post(f"/api/v1/applications/{application_id}/resumes/polish")
    client.post(f"/api/v1/applications/{application_id}/company-intel/fetch")


def test_communication_generation_only_happens_on_explicit_call() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    _prepare_context_without_communication(client, application_id)

    workspace_before = client.get(f"/api/v1/applications/{application_id}").json()["data"]
    assert workspace_before["artifacts"] == []

    response = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate"
    )
    assert response.status_code == 200

    artifact = response.json()["data"]
    assert artifact["artifact_type"] == "cover_letter"
    assert artifact["application_id"] == application_id
    assert artifact["version"] == 1
    assert len(artifact["content"]) >= 1
    assert artifact["generation_metadata"]["prompt_key"]
    assert artifact["generation_metadata"]["prompt_version"]
    assert artifact["generation_metadata"]["model_id"]


def test_generate_cold_message_updates_workflow_state() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cold-message/generate"
    )
    assert response.status_code == 200
    assert response.json()["data"]["artifact_type"] == "cold_message"

    workflow_response = client.get(f"/api/v1/applications/{application_id}/workflow-state")
    workflow_items = workflow_response.json()["data"]["workflow_state"]
    step = next(item for item in workflow_items if item["step"] == "communication_generated")
    assert step["progress"] == "done"


def test_generate_cover_letter_versions_increment() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    first = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate"
    ).json()["data"]
    second = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate"
    ).json()["data"]

    assert first["version"] == 1
    assert second["version"] == 2


def test_generate_communication_workspace_not_found() -> None:
    client = TestClient(app)

    response_cover = client.post("/api/v1/applications/app_missing/artifacts/cover-letter/generate")
    response_cold = client.post("/api/v1/applications/app_missing/artifacts/cold-message/generate")

    assert response_cover.status_code == 404
    assert response_cover.json()["error"]["code"] == "workspace_not_found"
    assert response_cold.status_code == 404
    assert response_cold.json()["error"]["code"] == "workspace_not_found"
