"""Resume upload API tests."""

from fastapi.testclient import TestClient
import pytest

from app.core.config import settings
from app.domain.models.enums import WorkflowProgress, WorkflowStep
from app.domain.services.resume_extraction_service import resume_extraction_service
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


def test_upload_resume_pdf_success() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    original_extract = resume_extraction_service.extract_text
    resume_extraction_service.extract_text = lambda content, extension: "Extracted PDF text"

    try:
        response = client.post(
            f"/api/v1/applications/{application_id}/resume/upload",
            files={
                "file": (
                    "resume.pdf",
                    b"%PDF-1.4 mock resume content",
                    "application/pdf",
                )
            },
        )
    finally:
        resume_extraction_service.extract_text = original_extract

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["resume"]["source"] == "upload"
    assert payload["resume"]["file_name"] == "resume.pdf"
    assert payload["resume"]["mime_type"] == "application/pdf"
    assert payload["resume"]["file_size_bytes"] > 0
    assert payload["resume"]["raw_text"] == "Extracted PDF text"
    resume_selected = next(
        item for item in payload["workflow_state"] if item["step"] == WorkflowStep.RESUME_SELECTED.value
    )
    assert resume_selected["progress"] == WorkflowProgress.DONE.value


def test_upload_resume_docx_success() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    original_extract = resume_extraction_service.extract_text
    resume_extraction_service.extract_text = lambda content, extension: "Extracted DOCX text"

    try:
        response = client.post(
            f"/api/v1/applications/{application_id}/resume/upload",
            files={
                "file": (
                    "resume.docx",
                    b"PK\x03\x04 mock docx bytes",
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
    finally:
        resume_extraction_service.extract_text = original_extract

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["resume"]["file_name"] == "resume.docx"
    assert payload["resume"]["mime_type"] == (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


def test_upload_resume_rejects_unsupported_type() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(
        f"/api/v1/applications/{application_id}/resume/upload",
        files={"file": ("resume.txt", b"plain text", "text/plain")},
    )

    assert response.status_code == 400
    payload = response.json()["error"]
    assert payload["code"] == "unsupported_resume_type"


def test_upload_resume_rejects_large_file(monkeypatch: pytest.MonkeyPatch) -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    monkeypatch.setattr(settings, "resume_upload_max_bytes", 10)

    response = client.post(
        f"/api/v1/applications/{application_id}/resume/upload",
        files={"file": ("resume.pdf", b"01234567890", "application/pdf")},
    )

    assert response.status_code == 400
    payload = response.json()["error"]
    assert payload["code"] == "resume_file_too_large"


def test_upload_resume_returns_extraction_failure() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    original_extract = resume_extraction_service.extract_text
    from app.domain.services.resume_extraction_service import ResumeExtractionError

    resume_extraction_service.extract_text = lambda content, extension: (_ for _ in ()).throw(
        ResumeExtractionError("resume_extraction_failed", "Failed to parse uploaded resume.")
    )

    try:
        response = client.post(
            f"/api/v1/applications/{application_id}/resume/upload",
            files={"file": ("resume.pdf", b"%PDF mock", "application/pdf")},
        )
    finally:
        resume_extraction_service.extract_text = original_extract

    assert response.status_code == 400
    payload = response.json()["error"]
    assert payload["code"] == "resume_extraction_failed"
