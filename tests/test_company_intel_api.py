"""Company intel API tests."""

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


def test_company_intel_fetch_returns_relevance_sources_and_timestamps() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(f"/api/v1/applications/{application_id}/company-intel/fetch")

    assert response.status_code == 200
    data = response.json()["data"]
    intel = data["intel"]
    assert data["application_id"] == application_id
    assert intel["company_name"] == "Acme"
    assert len(intel["relevance_note"]) >= 1
    assert len(intel["signals"]) >= 1
    assert intel["generation_metadata"]["prompt_key"]
    assert intel["generation_metadata"]["prompt_version"]
    assert intel["generation_metadata"]["model_id"]
    first = intel["signals"][0]
    assert first["source_url"].startswith("http")
    assert "T" in first["published_at"]


def test_company_intel_fetch_marks_workflow_step_done() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(f"/api/v1/applications/{application_id}/company-intel/fetch")
    assert response.status_code == 200

    workflow_response = client.get(f"/api/v1/applications/{application_id}/workflow-state")
    workflow_items = workflow_response.json()["data"]["workflow_state"]
    step = next(item for item in workflow_items if item["step"] == "company_intel_fetched")
    assert step["progress"] == "done"


def test_company_intel_fetch_workspace_not_found() -> None:
    client = TestClient(app)

    response = client.post("/api/v1/applications/app_missing/company-intel/fetch")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "workspace_not_found"
