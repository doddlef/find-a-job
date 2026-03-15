"""Application workspace domain model."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.artifact import GeneratedArtifact
from app.domain.models.company_intel import CompanyIntel
from app.domain.models.idempotency import IdempotencyRecord
from app.domain.models.job_description import JobDescriptionAnalysis
from app.domain.models.resume_polish import ResumePolishResult
from app.domain.models.resume import ResumeProfile
from app.domain.models.workflow import WorkflowStepState


class ApplicationWorkspace(BaseModel):
    """Workspace as the core unit for one target application."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str = Field(min_length=1)
    target_role: str = Field(min_length=1)
    company_name: str = Field(min_length=1)
    created_at: datetime
    resume: ResumeProfile | None = None
    job_description_analysis: JobDescriptionAnalysis | None = None
    resume_polish_result: ResumePolishResult | None = None
    workflow_state: list[WorkflowStepState] = Field(default_factory=list)
    company_intel: CompanyIntel | None = None
    artifacts: list[GeneratedArtifact] = Field(default_factory=list)
    idempotency_records: list[IdempotencyRecord] = Field(default_factory=list)
