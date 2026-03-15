"""Application settings."""

import os

from pydantic import BaseModel


class Settings(BaseModel):
    """Static app settings for bootstrap and metadata."""

    app_name: str = "Find a Job Backend"
    api_v1_prefix: str = "/api/v1"
    workspace_repository_backend: str = "postgres"
    database_url: str = "postgresql://postgres:postgres@localhost:5432/find_a_job"
    llm_backend: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3:8b"
    ollama_timeout_seconds: float = 60.0
    log_level: str = "INFO"


settings = Settings(
    workspace_repository_backend=os.environ.get("WORKSPACE_REPOSITORY_BACKEND", "postgres"),
    database_url=os.environ.get(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/find_a_job",
    ),
    llm_backend=os.environ.get("LLM_BACKEND", "ollama"),
    ollama_base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"),
    ollama_model=os.environ.get("OLLAMA_MODEL", "llama3:8b"),
    ollama_timeout_seconds=float(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "60")),
    log_level=os.environ.get("LOG_LEVEL", "INFO"),
)
