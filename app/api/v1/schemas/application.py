"""Application workspace API schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.domain.models.enums import ArtifactType, PriorityLevel, ResumeSource, WorkflowProgress, WorkflowStep


class RequirementItemResponse(BaseModel):
    """Requirement row in job analysis response."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    text: str = Field(min_length=1)
    priority: PriorityLevel


class JobDescriptionAnalysisResponse(BaseModel):
    """JD analysis payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    salary: str | None = None
    location: str | None = None
    requirements: list[RequirementItemResponse] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    suggestion_rate: int = Field(ge=0, le=100)
    suggestion_reason: str = Field(min_length=1)


class ResumeResponse(BaseModel):
    """Selected resume payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    resume_id: str = Field(min_length=1)
    source: ResumeSource
    raw_text: str | None = None
    file_name: str | None = None


class WorkflowStepStateResponse(BaseModel):
    """Workflow step state payload."""

    model_config = ConfigDict(extra="forbid")

    step: WorkflowStep
    progress: WorkflowProgress
    updated_at: datetime


class CompanySignalResponse(BaseModel):
    """Company signal payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    source_url: HttpUrl
    published_at: datetime


class CompanyIntelResponse(BaseModel):
    """Company intelligence payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    company_name: str = Field(min_length=1)
    relevance_note: str = Field(min_length=1)
    signals: list[CompanySignalResponse] = Field(default_factory=list)


class ArtifactResponse(BaseModel):
    """Generated artifact payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    artifact_id: str = Field(min_length=1)
    application_id: str = Field(min_length=1)
    artifact_type: ArtifactType
    step_name: WorkflowStep
    content: str = Field(min_length=1)
    version: int = Field(ge=1)
    created_at: datetime


class ApplicationWorkspaceResponse(BaseModel):
    """Workspace response payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str = Field(min_length=1)
    target_role: str = Field(min_length=1)
    company_name: str = Field(min_length=1)
    created_at: datetime
    resume: ResumeResponse | None = None
    job_description_analysis: JobDescriptionAnalysisResponse | None = None
    workflow_state: list[WorkflowStepStateResponse] = Field(default_factory=list)
    company_intel: CompanyIntelResponse | None = None
    artifacts: list[ArtifactResponse] = Field(default_factory=list)
