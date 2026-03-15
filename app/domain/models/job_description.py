"""Job description analysis domain models."""

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.enums import PriorityLevel
from app.domain.models.generation_metadata import GenerationMetadata


class RequirementItem(BaseModel):
    """Single requirement extracted from job description."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    text: str = Field(min_length=1)
    priority: PriorityLevel


class JobDescriptionAnalysis(BaseModel):
    """Structured job description analysis output."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    salary: str | None = None
    location: str | None = None
    requirements: list[RequirementItem] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    suggestion_rate: int = Field(ge=0, le=100)
    suggestion_reason: str = Field(min_length=1)
    generation_metadata: GenerationMetadata | None = None
