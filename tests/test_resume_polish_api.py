"""Resume polish and export API tests."""

import base64
from io import BytesIO

from fastapi.testclient import TestClient
import pytest
from pypdf import PdfReader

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


def _prepare_workspace(client: TestClient, application_id: str) -> None:
    client.post(
        f"/api/v1/applications/{application_id}/resume/select",
        json={
            "source": "upload",
            "raw_text": "Built Python APIs and optimized SQL performance by 30%.",
            "file_name": "resume.pdf",
        },
    )
    client.post(
        f"/api/v1/applications/{application_id}/job-descriptions/analyze",
        json={
            "jd_text": """
            Location: Remote
            Salary: $110k-$140k
            Requirements:
            - Must have Python and FastAPI experience.
            - Required: SQL proficiency.
            - Preferred: AWS experience.
            """.strip()
        },
    )


def test_resume_polish_returns_gap_and_improvement_points() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    _prepare_workspace(client, application_id)

    response = client.post(f"/api/v1/applications/{application_id}/resumes/polish")

    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data["profile_gaps"]) >= 1
    assert len(data["improvement_points"]) >= 1
    assert len(data["rewrite_mappings"]) >= 1
    first_rewrite = data["rewrite_mappings"][0]
    assert first_rewrite["source_bullet"]
    assert first_rewrite["rewritten_bullet"]
    assert first_rewrite["why_this_change"]
    assert first_rewrite["jd_requirement_linked"]
    assert data["generation_metadata"]["prompt_key"]
    assert data["generation_metadata"]["prompt_version"]
    assert data["generation_metadata"]["model_id"]

    workflow_response = client.get(f"/api/v1/applications/{application_id}/workflow-state")
    workflow_items = workflow_response.json()["data"]["workflow_state"]
    resume_step = next(item for item in workflow_items if item["step"] == "resume_polished")
    assert resume_step["progress"] == "done"


def test_resume_polish_requires_resume_and_jd_analysis() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)

    response = client.post(f"/api/v1/applications/{application_id}/resumes/polish")

    assert response.status_code == 400
    assert response.json()["error"]["code"] in {
        "resume_not_selected",
        "jd_analysis_required",
    }


def test_export_pdf_success_after_polish() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    _prepare_workspace(client, application_id)
    client.post(f"/api/v1/applications/{application_id}/resumes/polish")

    response = client.post(f"/api/v1/applications/{application_id}/resumes/export-pdf")

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["mime_type"] == "application/pdf"
    decoded = base64.b64decode(data["content_base64"])
    assert decoded.startswith(b"%PDF-")
    reader = PdfReader(BytesIO(decoded))
    extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert "Resume Polish Summary" in extracted_text
    assert "Profile Gaps" in extracted_text
    assert "Improvement Points" in extracted_text


def test_export_pdf_requires_polish_first() -> None:
    client = TestClient(app)
    application_id = _create_workspace(client)
    _prepare_workspace(client, application_id)

    response = client.post(f"/api/v1/applications/{application_id}/resumes/export-pdf")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "resume_polish_required"
