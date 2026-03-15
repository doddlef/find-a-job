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
    resume_upload_max_bytes: int = 5 * 1024 * 1024
    cors_allow_origins: list[str] = [
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ]


def _parse_cors_allow_origins(value: str | None) -> list[str]:
    """Parse comma-separated CORS origins from environment variable."""
    if not value:
        return ["http://127.0.0.1:5173", "http://localhost:5173"]
    return [item.strip() for item in value.split(",") if item.strip()]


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
    resume_upload_max_bytes=int(os.environ.get("RESUME_UPLOAD_MAX_BYTES", str(5 * 1024 * 1024))),
    cors_allow_origins=_parse_cors_allow_origins(os.environ.get("CORS_ALLOW_ORIGINS")),
)
