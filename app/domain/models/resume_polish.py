"""Resume polish domain models."""

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.generation_metadata import GenerationMetadata


class ResumePolishResult(BaseModel):
    """Gap analysis and improvement recommendations."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    profile_gaps: list[str] = Field(default_factory=list)
    improvement_points: list[str] = Field(default_factory=list)
    generation_metadata: GenerationMetadata | None = None
