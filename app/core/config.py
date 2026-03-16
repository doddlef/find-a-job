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
    prompt_version_job_description_analysis: str = "v1"
    prompt_version_resume_polish: str = "v1"
    prompt_version_company_intel: str = "v2"
    prompt_version_communication_cover_letter: str = "v1"
    prompt_version_communication_cold_message: str = "v1"
    prompt_version_interview_prep: str = "v1"
    web_search_backend: str = "tavily"
    tavily_api_key: str = ""
    tavily_timeout_seconds: float = 15.0
    idempotency_key_ttl_seconds: int = 3600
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
    prompt_version_job_description_analysis=os.environ.get(
        "PROMPT_VERSION_JOB_DESCRIPTION_ANALYSIS", "v1"
    ),
    prompt_version_resume_polish=os.environ.get("PROMPT_VERSION_RESUME_POLISH", "v1"),
    prompt_version_company_intel=os.environ.get("PROMPT_VERSION_COMPANY_INTEL", "v2"),
    prompt_version_communication_cover_letter=os.environ.get(
        "PROMPT_VERSION_COMMUNICATION_COVER_LETTER", "v1"
    ),
    prompt_version_communication_cold_message=os.environ.get(
        "PROMPT_VERSION_COMMUNICATION_COLD_MESSAGE", "v1"
    ),
    prompt_version_interview_prep=os.environ.get("PROMPT_VERSION_INTERVIEW_PREP", "v1"),
    web_search_backend=os.environ.get("WEB_SEARCH_BACKEND", "tavily"),
    tavily_api_key=os.environ.get("TAVILY_API_KEY", ""),
    tavily_timeout_seconds=float(os.environ.get("TAVILY_TIMEOUT_SECONDS", "15")),
    idempotency_key_ttl_seconds=int(os.environ.get("IDEMPOTENCY_KEY_TTL_SECONDS", "3600")),
    log_level=os.environ.get("LOG_LEVEL", "INFO"),
    resume_upload_max_bytes=int(os.environ.get("RESUME_UPLOAD_MAX_BYTES", str(5 * 1024 * 1024))),
    cors_allow_origins=_parse_cors_allow_origins(os.environ.get("CORS_ALLOW_ORIGINS")),
)
