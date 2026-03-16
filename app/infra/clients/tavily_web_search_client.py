"""Tavily-backed web search client implementation."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import httpx

from app.infra.clients.web_search_client import WebSearchResult


class TavilyWebSearchClient:
    """Use Tavily search API and normalize response payloads."""

    def __init__(self, api_key: str, timeout_seconds: float = 15.0) -> None:
        self._api_key = api_key
        self._timeout_seconds = timeout_seconds

    @property
    def provider_id(self) -> str:
        return "tavily"

    def search_company_signals(
        self,
        company_name: str,
        target_role: str,
        jd_keywords: list[str],
        max_results: int = 5,
    ) -> list[WebSearchResult]:
        query = self._build_query(company_name, target_role, jd_keywords)
        with httpx.Client(timeout=self._timeout_seconds) as client:
            response = client.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": self._api_key,
                    "query": query,
                    "search_depth": "advanced",
                    "max_results": max(1, min(max_results, 10)),
                    "include_answer": False,
                },
            )
            response.raise_for_status()

        payload = response.json()
        return self._parse_results(payload)

    @staticmethod
    def _build_query(company_name: str, target_role: str, jd_keywords: list[str]) -> str:
        keywords = ", ".join(jd_keywords[:4]) if jd_keywords else "engineering"
        return (
            f"{company_name} news product updates leadership funding hiring strategy "
            f"for {target_role} context with focus on {keywords}"
        )

    @staticmethod
    def _parse_results(payload: dict[str, Any]) -> list[WebSearchResult]:
        raw_results = payload.get("results")
        if not isinstance(raw_results, list):
            return []

        normalized: list[WebSearchResult] = []
        for item in raw_results:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()
            url = str(item.get("url") or "").strip()
            snippet = str(item.get("content") or item.get("snippet") or "").strip()
            if not title or not url or not snippet:
                continue
            published_at = TavilyWebSearchClient._parse_datetime(item.get("published_date"))
            try:
                normalized.append(
                    WebSearchResult(
                        title=title,
                        url=url,
                        snippet=snippet,
                        published_at=published_at,
                    )
                )
            except Exception:
                continue

        return normalized

    @staticmethod
    def _parse_datetime(value: Any) -> datetime | None:
        if not value:
            return None
        if isinstance(value, datetime):
            return value if value.tzinfo else value.replace(tzinfo=UTC)
        if not isinstance(value, str):
            return None
        text = value.strip()
        if not text:
            return None
        if text.endswith("Z"):
            text = text.replace("Z", "+00:00")
        try:
            parsed = datetime.fromisoformat(text)
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)
        except ValueError:
            return None
