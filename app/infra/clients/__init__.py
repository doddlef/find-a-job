"""Infrastructure clients package."""

from app.infra.clients.factory import (
    build_llm_client,
    build_web_search_client,
    close_infra_clients,
)
from app.infra.clients.llm_client import LLMClient
from app.infra.clients.ollama_llm_client import OllamaLLMClient
from app.infra.clients.tavily_web_search_client import TavilyWebSearchClient
from app.infra.clients.web_search_client import WebSearchClient, WebSearchResult

__all__ = [
    "build_llm_client",
    "build_web_search_client",
    "close_infra_clients",
    "LLMClient",
    "OllamaLLMClient",
    "TavilyWebSearchClient",
    "WebSearchClient",
    "WebSearchResult",
]
