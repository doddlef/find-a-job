"""API schemas for v1 endpoints."""

from app.api.v1.schemas.application import (
    ApplicationWorkspaceResponse,
    ArtifactResponse,
    CompanyIntelResponse,
    JobDescriptionAnalysisResponse,
    ResumeResponse,
    WorkflowStepStateResponse,
)
from app.api.v1.schemas.common import ErrorObject, ErrorResponse

__all__ = [
    "ApplicationWorkspaceResponse",
    "ArtifactResponse",
    "CompanyIntelResponse",
    "ErrorObject",
    "ErrorResponse",
    "JobDescriptionAnalysisResponse",
    "ResumeResponse",
    "WorkflowStepStateResponse",
]
