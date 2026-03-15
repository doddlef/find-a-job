"""Interview prep package domain model."""

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.generation_metadata import GenerationMetadata


class InterviewPrepPackage(BaseModel):
    """Structured interview preparation package."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    classic_questions: list[str] = Field(default_factory=list)
    role_specific_questions: list[str] = Field(default_factory=list)
    star_story_prompts: list[str] = Field(default_factory=list)
    questions_for_interviewer: list[str] = Field(default_factory=list)
    prep_notes: list[str] = Field(default_factory=list)
    generation_metadata: GenerationMetadata | None = None
