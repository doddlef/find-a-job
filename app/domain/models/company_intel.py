"""Company intelligence domain models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.domain.models.generation_metadata import GenerationMetadata


class CompanySignal(BaseModel):
    """Single company signal with source traceability."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    source_url: HttpUrl
    published_at: datetime


class CompanyIntel(BaseModel):
    """Aggregated company intelligence for one workspace."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    company_name: str = Field(min_length=1)
    relevance_note: str = Field(min_length=1)
    signals: list[CompanySignal] = Field(default_factory=list)
    generation_metadata: GenerationMetadata | None = None
