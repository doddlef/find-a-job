"""Client factory functions."""

from app.core.config import settings
from app.infra.clients.llm_client import LLMClient
from app.infra.clients.ollama_llm_client import OllamaLLMClient


def build_llm_client() -> LLMClient | None:
    """Build the configured LLM client.

    Returns None when LLM usage is disabled.
    """
    backend = settings.llm_backend.lower().strip()
    if backend in {"none", "disabled", "off"}:
        return None
    if backend == "ollama":
        return OllamaLLMClient(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            timeout_seconds=settings.ollama_timeout_seconds,
        )
    return None
