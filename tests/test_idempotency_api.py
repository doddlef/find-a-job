"""Idempotency behavior tests for mutating generation endpoints."""

from fastapi.testclient import TestClient
import pytest

from app.core.config import settings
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


def test_idempotency_same_key_same_payload_returns_same_artifact() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    headers = {"Idempotency-Key": "idem-key-1"}
    first = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate",
        headers=headers,
    )
    second = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate",
        headers=headers,
    )

    assert first.status_code == 200
    assert second.status_code == 200
    first_data = first.json()["data"]
    second_data = second.json()["data"]
    assert first_data["artifact_id"] == second_data["artifact_id"]
    assert first_data["version"] == second_data["version"] == 1


def test_idempotency_same_key_different_payload_returns_conflict() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    headers = {"Idempotency-Key": "idem-key-2"}
    first = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate",
        headers=headers,
    )
    assert first.status_code == 200

    client.post(
        f"/api/v1/applications/{application_id}/resume/select",
        json={
            "source": "upload",
            "raw_text": "Completely different resume payload to change idempotency hash.",
            "file_name": "resume.pdf",
        },
    )

    second = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate",
        headers=headers,
    )

    assert second.status_code == 409
    payload = second.json()["error"]
    assert payload["code"] == "idempotency_key_conflict"


def test_idempotency_key_expiration_allows_new_generation(monkeypatch) -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    monkeypatch.setattr(settings, "idempotency_key_ttl_seconds", 0)

    headers = {"Idempotency-Key": "idem-key-3"}
    first = client.post(
        f"/api/v1/applications/{application_id}/interview-prep/generate",
        headers=headers,
    )
    second = client.post(
        f"/api/v1/applications/{application_id}/interview-prep/generate",
        headers=headers,
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["data"]["artifact"]["artifact_id"] != second.json()["data"]["artifact"]["artifact_id"]
    assert first.json()["data"]["artifact"]["version"] == 1
    assert second.json()["data"]["artifact"]["version"] == 2
