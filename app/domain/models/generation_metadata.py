"""Generation trace metadata models."""

from pydantic import BaseModel, ConfigDict, Field


class GenerationMetadata(BaseModel):
    """Prompt and model traceability data for generated outputs."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    prompt_key: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)
    model_id: str = Field(min_length=1)
