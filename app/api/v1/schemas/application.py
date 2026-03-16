"""Application workspace API schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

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
    generation_metadata: "GenerationMetadataResponse | None" = None


class ResumeResponse(BaseModel):
    """Selected resume payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    resume_id: str = Field(min_length=1)
    source: ResumeSource
    raw_text: str | None = None
    file_name: str | None = None
    mime_type: str | None = None
    file_size_bytes: int | None = Field(default=None, ge=0)


class ResumePolishResultResponse(BaseModel):
    """Resume polish payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    class RewriteMappingResponse(BaseModel):
        """Bullet-level rewrite mapping response item."""

        model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

        source_bullet: str = Field(min_length=1)
        rewritten_bullet: str = Field(min_length=1)
        why_this_change: str = Field(min_length=1)
        jd_requirement_linked: str = Field(min_length=1)

    profile_gaps: list[str] = Field(default_factory=list)
    improvement_points: list[str] = Field(default_factory=list)
    rewrite_mappings: list[RewriteMappingResponse] = Field(default_factory=list)
    generation_metadata: "GenerationMetadataResponse | None" = None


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
    generation_metadata: "GenerationMetadataResponse | None" = None


class GenerationMetadataResponse(BaseModel):
    """Prompt and model trace payload for generated outputs."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    prompt_key: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)
    model_id: str = Field(min_length=1)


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
    generation_metadata: GenerationMetadataResponse | None = None


class ApplicationWorkspaceResponse(BaseModel):
    """Workspace response payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str = Field(min_length=1)
    target_role: str = Field(min_length=1)
    company_name: str = Field(min_length=1)
    created_at: datetime
    resume: ResumeResponse | None = None
    job_description_analysis: JobDescriptionAnalysisResponse | None = None
    resume_polish_result: ResumePolishResultResponse | None = None
    workflow_state: list[WorkflowStepStateResponse] = Field(default_factory=list)
    company_intel: CompanyIntelResponse | None = None
    artifacts: list[ArtifactResponse] = Field(default_factory=list)


class ApplicationCreateRequest(BaseModel):
    """Create a workspace request payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    target_role: str = Field(min_length=1)
    company_name: str = Field(min_length=1)


class ResumeSelectRequest(BaseModel):
    """Resume source selection request payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    source: ResumeSource
    resume_id: str | None = None
    raw_text: str | None = None
    file_name: str | None = None

    @model_validator(mode="after")
    def validate_source_requirements(self) -> "ResumeSelectRequest":
        """Enforce source-specific required fields."""
        if self.source == ResumeSource.UPLOAD:
            if not self.raw_text and not self.file_name:
                raise ValueError("upload source requires raw_text or file_name")
            return self

        if not self.resume_id:
            raise ValueError("pre_stored source requires resume_id")
        return self


class JobDescriptionAnalyzeRequest(BaseModel):
    """JD analysis request payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    jd_text: str = Field(min_length=1)


class WorkflowStateResponse(BaseModel):
    """Workflow state read response payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str = Field(min_length=1)
    workflow_state: list[WorkflowStepStateResponse] = Field(default_factory=list)


class ApplicationWorkspaceDataResponse(BaseModel):
    """Workspace response envelope."""

    model_config = ConfigDict(extra="forbid")

    data: ApplicationWorkspaceResponse


class WorkflowStateDataResponse(BaseModel):
    """Workflow state response envelope."""

    model_config = ConfigDict(extra="forbid")

    data: WorkflowStateResponse


class JobDescriptionAnalysisResultResponse(BaseModel):
    """JD analysis result payload tied to one workspace."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str = Field(min_length=1)
    analysis: JobDescriptionAnalysisResponse


class JobDescriptionAnalysisDataResponse(BaseModel):
    """JD analysis response envelope."""

    model_config = ConfigDict(extra="forbid")

    data: JobDescriptionAnalysisResultResponse


class ResumePolishResultDataResponse(BaseModel):
    """Resume polish response envelope."""

    model_config = ConfigDict(extra="forbid")

    data: ResumePolishResultResponse


class ResumeExportPdfResponse(BaseModel):
    """Polished resume PDF export payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str = Field(min_length=1)
    file_name: str = Field(min_length=1)
    mime_type: str = Field(min_length=1)
    content_base64: str = Field(min_length=1)


class ResumeExportPdfDataResponse(BaseModel):
    """PDF export response envelope."""

    model_config = ConfigDict(extra="forbid")

    data: ResumeExportPdfResponse


class CompanyIntelResultResponse(BaseModel):
    """Company intel result payload tied to one workspace."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str = Field(min_length=1)
    intel: CompanyIntelResponse


class CompanyIntelDataResponse(BaseModel):
    """Company intel response envelope."""

    model_config = ConfigDict(extra="forbid")

    data: CompanyIntelResultResponse


class ArtifactDataResponse(BaseModel):
    """Generated artifact response envelope."""

    model_config = ConfigDict(extra="forbid")

    data: ArtifactResponse


class InterviewPrepPackageResponse(BaseModel):
    """Interview prep package payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    classic_questions: list[str] = Field(default_factory=list)
    role_specific_questions: list[str] = Field(default_factory=list)
    star_story_prompts: list[str] = Field(default_factory=list)
    questions_for_interviewer: list[str] = Field(default_factory=list)
    prep_notes: list[str] = Field(default_factory=list)
    generation_metadata: GenerationMetadataResponse | None = None


class InterviewPrepResultResponse(BaseModel):
    """Interview prep result payload tied to one workspace."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str = Field(min_length=1)
    interview_prep: InterviewPrepPackageResponse
    artifact: ArtifactResponse


class InterviewPrepDataResponse(BaseModel):
    """Interview prep response envelope."""

    model_config = ConfigDict(extra="forbid")

    data: InterviewPrepResultResponse
