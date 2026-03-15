"""Interview prep API tests."""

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


def test_interview_prep_contains_classic_question_and_schema_fields() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(f"/api/v1/applications/{application_id}/interview-prep/generate")

    assert response.status_code == 200
    data = response.json()["data"]
    prep = data["interview_prep"]
    assert "Why this company?" in prep["classic_questions"]
    assert len(prep["role_specific_questions"]) >= 1
    assert len(prep["star_story_prompts"]) >= 1
    assert len(prep["questions_for_interviewer"]) >= 1
    assert len(prep["prep_notes"]) >= 1

    artifact = data["artifact"]
    assert artifact["artifact_type"] == "interview_prep"
    assert artifact["version"] == 1
    assert artifact["generation_metadata"]["prompt_key"]
    assert artifact["generation_metadata"]["prompt_version"]
    assert artifact["generation_metadata"]["model_id"]


def test_interview_prep_marks_workflow_step_done() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(f"/api/v1/applications/{application_id}/interview-prep/generate")
    assert response.status_code == 200

    workflow_response = client.get(f"/api/v1/applications/{application_id}/workflow-state")
    workflow_items = workflow_response.json()["data"]["workflow_state"]
    step = next(item for item in workflow_items if item["step"] == "interview_prep_generated")
    assert step["progress"] == "done"


def test_interview_prep_workspace_not_found() -> None:
    client = TestClient(app)

    response = client.post("/api/v1/applications/app_missing/interview-prep/generate")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "workspace_not_found"
