"""Resume polish domain models."""

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.generation_metadata import GenerationMetadata


class ResumeBulletRewrite(BaseModel):
    """One bullet-level rewrite mapping tied to JD requirement context."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    source_bullet: str = Field(min_length=1)
    rewritten_bullet: str = Field(min_length=1)
    why_this_change: str = Field(min_length=1)
    jd_requirement_linked: str = Field(min_length=1)


class ResumePolishResult(BaseModel):
    """Gap analysis and improvement recommendations."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    profile_gaps: list[str] = Field(default_factory=list)
    improvement_points: list[str] = Field(default_factory=list)
    rewrite_mappings: list[ResumeBulletRewrite] = Field(default_factory=list)
    generation_metadata: GenerationMetadata | None = None
