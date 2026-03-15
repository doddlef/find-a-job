"""Idempotency key persistence models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class IdempotencyRecord(BaseModel):
    """One idempotency key record scoped by application and endpoint."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    key: str = Field(min_length=1)
    endpoint: str = Field(min_length=1)
    payload_hash: str = Field(min_length=1)
    artifact_id: str = Field(min_length=1)
    created_at: datetime
    expires_at: datetime
