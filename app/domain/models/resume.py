"""Resume-related domain models."""

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.enums import ResumeSource


class ResumeProfile(BaseModel):
    """Selected resume information for an application workspace."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    resume_id: str = Field(min_length=1)
    source: ResumeSource
    raw_text: str | None = None
    file_name: str | None = None
    mime_type: str | None = None
    file_size_bytes: int | None = Field(default=None, ge=0)
