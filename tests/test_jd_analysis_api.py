"""Job description analysis API tests."""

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


def test_jd_analysis_returns_key_points_with_priority_and_suggestion_rate() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    jd_text = """
    Senior Backend Engineer
    Location: Melbourne, Australia
    Salary: $120k-$150k

    Responsibilities:
    - You will build and maintain high-throughput APIs.
    - Collaborate with product and data teams.

    Requirements:
    - Must have 5+ years Python experience.
    - Required: FastAPI and SQL proficiency.
    - Preferred: AWS and Docker.
    """.strip()

    response = client.post(
        f"/api/v1/applications/{application_id}/job-descriptions/analyze",
        json={"jd_text": jd_text},
    )

    assert response.status_code == 200
    payload = response.json()["data"]
    analysis = payload["analysis"]

    assert payload["application_id"] == application_id
    assert analysis["salary"] == "$120k-$150k"
    assert analysis["location"] == "Melbourne, Australia"
    assert len(analysis["requirements"]) >= 2
    assert {item["priority"] for item in analysis["requirements"]} >= {"must_have"}
    assert 0 <= analysis["suggestion_rate"] <= 100
    assert analysis["generation_metadata"]["prompt_key"]
    assert analysis["generation_metadata"]["prompt_version"]
    assert analysis["generation_metadata"]["model_id"]


def test_jd_analysis_marks_workflow_step_done() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(
        f"/api/v1/applications/{application_id}/job-descriptions/analyze",
        json={"jd_text": "Location: Remote\nMust have Python experience."},
    )
    assert response.status_code == 200

    workflow_response = client.get(f"/api/v1/applications/{application_id}/workflow-state")

    assert workflow_response.status_code == 200
    workflow_items = workflow_response.json()["data"]["workflow_state"]
    jd_step = next(item for item in workflow_items if item["step"] == "jd_analyzed")
    assert jd_step["progress"] == "done"


def test_jd_analysis_rejects_empty_text() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(
        f"/api/v1/applications/{application_id}/job-descriptions/analyze",
        json={"jd_text": ""},
    )

    assert response.status_code == 422


def test_jd_analysis_workspace_not_found() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/v1/applications/app_missing/job-descriptions/analyze",
        json={"jd_text": "Must have SQL"},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "workspace_not_found"
