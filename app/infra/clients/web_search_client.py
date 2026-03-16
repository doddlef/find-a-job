"""Web search client contracts for company intelligence."""

from datetime import datetime
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class WebSearchResult(BaseModel):
    """One web search result normalized for downstream synthesis."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1)
    url: HttpUrl
    snippet: str = Field(min_length=1)
    published_at: datetime | None = None


class WebSearchClient(Protocol):
    """Provider-agnostic contract for web search."""

    @property
    def provider_id(self) -> str:
        """Stable provider identifier for traceability."""

    def search_company_signals(
        self,
        company_name: str,
        target_role: str,
        jd_keywords: list[str],
        max_results: int = 5,
    ) -> list[WebSearchResult]:
        """Return recent company-related results for job application context."""
