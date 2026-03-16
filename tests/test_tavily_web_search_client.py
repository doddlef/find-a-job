"""Tavily web search client tests."""

from typing import Any

import httpx

from app.infra.clients.tavily_web_search_client import TavilyWebSearchClient


class _FakeResponse:
    def __init__(self, payload: dict[str, Any], status_code: int = 200) -> None:
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise httpx.HTTPStatusError(
                "error",
                request=httpx.Request("POST", "https://api.tavily.com/search"),
                response=httpx.Response(self.status_code),
            )

    def json(self) -> dict[str, Any]:
        return self._payload


class _FakeClient:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None

    def post(self, url: str, json: dict[str, Any]) -> _FakeResponse:  # noqa: A002
        assert url == "https://api.tavily.com/search"
        assert "query" in json
        return _FakeResponse(self._payload)


def test_tavily_client_parses_search_results(monkeypatch) -> None:
    payload = {
        "results": [
            {
                "title": "Acme raises Series C",
                "url": "https://news.example.com/acme-series-c",
                "content": "Acme announced new funding for platform expansion.",
                "published_date": "2026-03-10T09:00:00Z",
            }
        ]
    }

    monkeypatch.setattr(httpx, "Client", lambda timeout: _FakeClient(payload))

    client = TavilyWebSearchClient(api_key="test-key", timeout_seconds=5)
    results = client.search_company_signals(
        company_name="Acme", target_role="Backend Engineer", jd_keywords=["python"]
    )

    assert client.provider_id == "tavily"
    assert len(results) == 1
    assert results[0].title == "Acme raises Series C"
    assert results[0].url.unicode_string() == "https://news.example.com/acme-series-c"
    assert results[0].published_at is not None


def test_tavily_client_ignores_invalid_rows(monkeypatch) -> None:
    payload = {
        "results": [
            {"title": "", "url": "https://example.com", "content": "x"},
            {"title": "Valid", "url": "https://example.com/v", "content": "snippet"},
            "bad-row",
        ]
    }

    monkeypatch.setattr(httpx, "Client", lambda timeout: _FakeClient(payload))

    client = TavilyWebSearchClient(api_key="test-key")
    results = client.search_company_signals(
        company_name="Acme", target_role="Backend Engineer", jd_keywords=[]
    )

    assert len(results) == 1
    assert results[0].title == "Valid"
