"""Client factory functions."""

from __future__ import annotations

from app.core.config import settings
from app.infra.clients.llm_client import LLMClient
from app.infra.clients.ollama_llm_client import OllamaLLMClient
from app.infra.clients.tavily_web_search_client import TavilyWebSearchClient
from app.infra.clients.web_search_client import WebSearchClient

_UNSET = object()
_llm_client_cache: LLMClient | None | object = _UNSET
_web_search_client_cache: WebSearchClient | None | object = _UNSET


def build_llm_client() -> LLMClient | None:
    """Build the configured LLM client.

    Returns process-local singleton client; None when disabled.
    """
    global _llm_client_cache
    if _llm_client_cache is not _UNSET:
        return _llm_client_cache if _llm_client_cache is not _UNSET else None

    backend = settings.llm_backend.lower().strip()
    if backend in {"none", "disabled", "off"}:
        _llm_client_cache = None
        return None
    if backend == "ollama":
        _llm_client_cache = OllamaLLMClient(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            timeout_seconds=settings.ollama_timeout_seconds,
        )
        return _llm_client_cache
    _llm_client_cache = None
    return None


def build_web_search_client() -> WebSearchClient | None:
    """Build the configured web search client for company intelligence."""
    global _web_search_client_cache
    if _web_search_client_cache is not _UNSET:
        return _web_search_client_cache if _web_search_client_cache is not _UNSET else None

    backend = settings.web_search_backend.lower().strip()
    if backend in {"none", "disabled", "off"}:
        _web_search_client_cache = None
        return None
    if backend == "tavily":
        if not settings.tavily_api_key:
            _web_search_client_cache = None
            return None
        _web_search_client_cache = TavilyWebSearchClient(
            api_key=settings.tavily_api_key,
            timeout_seconds=settings.tavily_timeout_seconds,
        )
        return _web_search_client_cache
    _web_search_client_cache = None
    return None


def close_infra_clients() -> None:
    """Close cached infra clients and reset caches."""
    global _llm_client_cache, _web_search_client_cache

    for cached in (_llm_client_cache, _web_search_client_cache):
        if cached is _UNSET or cached is None:
            continue
        close = getattr(cached, "close", None)
        if callable(close):
            close()

    _llm_client_cache = _UNSET
    _web_search_client_cache = _UNSET


def reset_client_caches_for_test() -> None:
    """Reset caches for unit tests without invoking close hooks."""
    global _llm_client_cache, _web_search_client_cache
    _llm_client_cache = _UNSET
    _web_search_client_cache = _UNSET
