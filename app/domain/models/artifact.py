"""Generated artifact domain models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.enums import ArtifactType, WorkflowStep
from app.domain.models.generation_metadata import GenerationMetadata


class GeneratedArtifact(BaseModel):
    """Generated content tied to an explicit workflow step."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    artifact_id: str = Field(min_length=1)
    application_id: str = Field(min_length=1)
    artifact_type: ArtifactType
    step_name: WorkflowStep
    content: str = Field(min_length=1)
    version: int = Field(ge=1)
    created_at: datetime
    generation_metadata: GenerationMetadata | None = None
