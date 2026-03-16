"""LLM client lifecycle and caching tests."""

from __future__ import annotations

from typing import Any

import httpx
from fastapi.testclient import TestClient

from app.core.config import settings
from app.infra.clients.factory import (
    build_llm_client,
    reset_client_caches_for_test,
)
from app.infra.clients.ollama_llm_client import OllamaLLMClient
from app.main import create_app


class _FakeResponse:
    status_code = 200

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, Any]:
        return {"response": '{"ok": true}'}


def test_build_llm_client_returns_singleton_per_process(monkeypatch) -> None:
    created: list[object] = []

    class _FakeLLM:
        def __init__(self, base_url: str, model: str, timeout_seconds: float) -> None:
            del base_url, model, timeout_seconds
            created.append(self)

    reset_client_caches_for_test()
    monkeypatch.setattr(settings, "llm_backend", "ollama")
    monkeypatch.setattr("app.infra.clients.factory.OllamaLLMClient", _FakeLLM)

    first = build_llm_client()
    second = build_llm_client()

    assert first is second
    assert len(created) == 1

    reset_client_caches_for_test()


def test_ollama_client_reuses_single_http_client(monkeypatch) -> None:
    created_clients: list[object] = []

    class _FakeHttpClient:
        def __init__(self, timeout: float) -> None:
            self.timeout = timeout
            self.post_calls = 0
            created_clients.append(self)

        def post(self, url: str, json: dict[str, Any]) -> _FakeResponse:  # noqa: A002
            del url, json
            self.post_calls += 1
            return _FakeResponse()

        def close(self) -> None:
            return None

    monkeypatch.setattr(httpx, "Client", _FakeHttpClient)

    client = OllamaLLMClient(base_url="http://localhost:11434", model="llama3:8b")
    first = client.generate_json(system_prompt="s", user_prompt="u")
    second = client.generate_json(system_prompt="s", user_prompt="u")

    assert first["ok"] is True
    assert second["ok"] is True
    assert len(created_clients) == 1
    assert created_clients[0].post_calls == 2


def test_fastapi_shutdown_closes_cached_llm_client(monkeypatch) -> None:
    closed = {"value": False}

    class _FakeLLM:
        def __init__(self, base_url: str, model: str, timeout_seconds: float) -> None:
            del base_url, model, timeout_seconds

        def close(self) -> None:
            closed["value"] = True

    reset_client_caches_for_test()
    monkeypatch.setattr(settings, "llm_backend", "ollama")
    monkeypatch.setattr("app.infra.clients.factory.OllamaLLMClient", _FakeLLM)

    build_llm_client()
    app = create_app()
    with TestClient(app):
        pass

    assert closed["value"] is True

    reset_client_caches_for_test()
