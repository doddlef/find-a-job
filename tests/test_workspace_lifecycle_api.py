"""Workspace lifecycle API tests."""

from fastapi.testclient import TestClient
import pytest

from app.infra.repositories.workspace_repository import workspace_repository
from app.main import app


@pytest.fixture(autouse=True)
def clear_workspace_store() -> None:
    workspace_repository.clear()


def test_create_application_workspace() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/v1/applications",
        json={"target_role": "Backend Engineer", "company_name": "Acme"},
    )

    assert response.status_code == 201
    payload = response.json()["data"]
    assert payload["application_id"].startswith("app_")
    assert payload["target_role"] == "Backend Engineer"
    assert payload["company_name"] == "Acme"
    assert len(payload["workflow_state"]) == 6


def test_get_application_workspace() -> None:
    client = TestClient(app)
    create_response = client.post(
        "/api/v1/applications",
        json={"target_role": "Data Analyst", "company_name": "Globex"},
    )
    application_id = create_response.json()["data"]["application_id"]

    response = client.get(f"/api/v1/applications/{application_id}")

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["application_id"] == application_id
    assert payload["target_role"] == "Data Analyst"


def test_get_workflow_state() -> None:
    client = TestClient(app)
    create_response = client.post(
        "/api/v1/applications",
        json={"target_role": "ML Engineer", "company_name": "Initech"},
    )
    application_id = create_response.json()["data"]["application_id"]

    response = client.get(f"/api/v1/applications/{application_id}/workflow-state")

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["application_id"] == application_id
    assert len(payload["workflow_state"]) == 6
    assert {item["progress"] for item in payload["workflow_state"]} == {"pending"}


def test_get_workspace_not_found() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/applications/app_missing")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "workspace_not_found"
