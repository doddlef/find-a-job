"""Integration tests for upload-based resume flow."""

from fastapi.testclient import TestClient
import pytest

from app.domain.models.enums import PriorityLevel
from app.domain.models.job_description import JobDescriptionAnalysis, RequirementItem
from app.domain.services.communication_service import communication_service
from app.domain.services.job_description_service import job_description_service
from app.domain.services.resume_extraction_service import resume_extraction_service
from app.domain.services.resume_polish_service import resume_polish_service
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


def _mock_analysis() -> JobDescriptionAnalysis:
    return JobDescriptionAnalysis(
        salary="$100k-$140k",
        location="Remote",
        requirements=[RequirementItem(text="quantum networking", priority=PriorityLevel.MUST_HAVE)],
        responsibilities=["Build backend APIs"],
        keywords=["Python", "FastAPI"],
        suggestion_rate=85,
        suggestion_reason="Strong role alignment",
    )


def test_uploaded_extracted_text_is_used_for_resume_polish(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    monkeypatch.setattr(
        resume_extraction_service,
        "extract_text",
        lambda content, extension: "Experienced in quantum networking and Python APIs.",
    )
    monkeypatch.setattr(job_description_service, "analyze", lambda jd_text: _mock_analysis())
    monkeypatch.setattr(resume_polish_service, "_llm_client", None)

    upload = client.post(
        f"/api/v1/applications/{application_id}/resume/upload",
        files={"file": ("resume.pdf", b"%PDF mock", "application/pdf")},
    )
    assert upload.status_code == 200
    assert "quantum networking" in upload.json()["data"]["resume"]["raw_text"].lower()

    analyze = client.post(
        f"/api/v1/applications/{application_id}/job-descriptions/analyze",
        json={"jd_text": "mock jd"},
    )
    assert analyze.status_code == 200

    polish = client.post(f"/api/v1/applications/{application_id}/resumes/polish")
    assert polish.status_code == 200
    profile_gaps = polish.json()["data"]["profile_gaps"]
    assert all("quantum networking" not in item.lower() for item in profile_gaps)


def test_uploaded_extracted_text_is_passed_to_communication_generation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    resume_token = "UPLOAD_TOKEN_ABC_123"
    monkeypatch.setattr(
        resume_extraction_service,
        "extract_text",
        lambda content, extension: f"Resume includes {resume_token}",
    )

    class EchoTokenLLM:
        def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, str]:
            return {
                "content": "token_seen"
                if resume_token in user_prompt
                else "token_missing"
            }

    monkeypatch.setattr(communication_service, "_llm_client", EchoTokenLLM())

    upload = client.post(
        f"/api/v1/applications/{application_id}/resume/upload",
        files={"file": ("resume.pdf", b"%PDF mock", "application/pdf")},
    )
    assert upload.status_code == 200

    cover = client.post(
        f"/api/v1/applications/{application_id}/artifacts/cover-letter/generate"
    )
    assert cover.status_code == 200
    assert cover.json()["data"]["content"] == "token_seen"
