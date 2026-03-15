"""Common API schema contracts."""

from pydantic import BaseModel, ConfigDict, Field


class ErrorObject(BaseModel):
    """Stable error payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    code: str = Field(min_length=1)
    message: str = Field(min_length=1)
    details: dict[str, str] | None = None


class ErrorResponse(BaseModel):
    """Top-level error response envelope."""

    model_config = ConfigDict(extra="forbid")

    error: ErrorObject
