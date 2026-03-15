"""Application settings."""

from pydantic import BaseModel


class Settings(BaseModel):
    """Static app settings for bootstrap and metadata."""

    app_name: str = "Find a Job Backend"
    api_v1_prefix: str = "/api/v1"


settings = Settings()

