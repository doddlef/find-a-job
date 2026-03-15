"""Schema validation tests for task 2."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.api.v1.schemas.application import ApplicationWorkspaceResponse, JobDescriptionAnalysisResponse
from app.api.v1.schemas.common import ErrorResponse
from app.domain.models.application_workspace import ApplicationWorkspace
from app.domain.models.company_intel import CompanyIntel
from app.domain.models.enums import PriorityLevel, ResumeSource


def test_domain_workspace_model_valid_payload() -> None:
    payload = {
        "application_id": "app_123",
        "target_role": "Backend Engineer",
        "company_name": "Acme",
        "created_at": datetime.now(UTC),
    }

    workspace = ApplicationWorkspace.model_validate(payload)

    assert workspace.application_id == "app_123"
    assert workspace.workflow_state == []


def test_jd_analysis_schema_rejects_out_of_range_score() -> None:
    payload = {
        "salary": "$100k-$130k",
        "location": "Melbourne",
        "requirements": [{"text": "FastAPI", "priority": PriorityLevel.MUST_HAVE}],
        "responsibilities": ["Build APIs"],
        "keywords": ["python", "fastapi"],
        "suggestion_rate": 120,
        "suggestion_reason": "Strong fit",
    }

    with pytest.raises(ValidationError):
        JobDescriptionAnalysisResponse.model_validate(payload)


def test_company_intel_model_requires_non_empty_company_name() -> None:
    payload = {
        "company_name": "",
        "relevance_note": "Relevant because product expansion.",
        "signals": [],
    }

    with pytest.raises(ValidationError):
        CompanyIntel.model_validate(payload)


def test_error_response_schema_valid_payload() -> None:
    payload = {
        "error": {
            "code": "workspace_not_found",
            "message": "Application workspace does not exist.",
            "details": {"application_id": "app_404"},
        }
    }

    error = ErrorResponse.model_validate(payload)

    assert error.error.code == "workspace_not_found"
    assert error.error.details == {"application_id": "app_404"}


def test_resume_source_enum_rejects_invalid_value() -> None:
    with pytest.raises(ValidationError):
        ApplicationWorkspaceResponse.model_validate(
            {
                "application_id": "app_1",
                "target_role": "Backend Engineer",
                "company_name": "Acme",
                "created_at": datetime.now(UTC),
                "resume": {
                    "resume_id": "resume_1",
                    "source": "google_drive",
                    "raw_text": None,
                    "file_name": None,
                },
            }
        )


def test_resume_source_enum_accepts_defined_values() -> None:
    assert ResumeSource.UPLOAD.value == "upload"
    assert ResumeSource.PRE_STORED.value == "pre_stored"
