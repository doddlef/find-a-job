"""Ollama-backed LLM client implementation."""

import json
from threading import Lock
from time import perf_counter
from typing import Any

import httpx

from app.core.logging import get_logger, log_event

_logger = get_logger(__name__)


class OllamaLLMClient:
    """Call local Ollama `/api/generate` and parse JSON responses."""

    def __init__(self, base_url: str, model: str, timeout_seconds: float = 60.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout_seconds = timeout_seconds
        self._client: httpx.Client | None = None
        self._lock = Lock()

    @property
    def model_id(self) -> str:
        """Return stable provider/model identifier."""
        return f"ollama:{self._model}"

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Generate and parse one JSON object from Ollama."""
        prompt = f"System:\n{system_prompt}\n\nUser:\n{user_prompt}"
        start = perf_counter()
        status_code = 0
        response = self._get_or_create_client().post(
            f"{self._base_url}/api/generate",
            json={
                "model": self._model,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.2},
            },
        )
        status_code = response.status_code
        response.raise_for_status()
        duration_ms = round((perf_counter() - start) * 1000, 3)
        log_event(
            _logger,
            level=20,
            event="external_api_call",
            provider="ollama",
            endpoint="/api/generate",
            model=self._model,
            status_code=status_code,
            duration_ms=duration_ms,
        )

        raw_text = response.json().get("response", "")
        payload = _extract_json_payload(raw_text)
        if not isinstance(payload, dict):
            raise ValueError("Ollama did not return a JSON object")
        return payload

    def close(self) -> None:
        """Close the underlying HTTP client if initialized."""
        with self._lock:
            if self._client is None:
                return
            self._client.close()
            self._client = None

    def _get_or_create_client(self) -> httpx.Client:
        with self._lock:
            if self._client is None:
                self._client = httpx.Client(timeout=self._timeout_seconds)
            return self._client


def _extract_json_payload(raw_text: str) -> Any:
    """Extract JSON from plain text or fenced markdown responses."""
    text = raw_text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3:
            text = "\n".join(lines[1:-1]).strip()
            if text.lower().startswith("json"):
                text = text[4:].strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        candidate = text[start : end + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            return json.loads(_escape_control_chars_in_json_strings(candidate))


def _escape_control_chars_in_json_strings(value: str) -> str:
    """Escape raw control characters within JSON strings.

    Some models occasionally emit literal newlines/tabs in string values, which
    breaks strict JSON parsing. This keeps semantics while repairing formatting.
    """
    escaped_chars: list[str] = []
    in_string = False
    is_escaped = False
    replacements = {
        "\b": "\\b",
        "\f": "\\f",
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
    }

    for char in value:
        if in_string:
            if is_escaped:
                escaped_chars.append(char)
                is_escaped = False
                continue
            if char == "\\":
                escaped_chars.append(char)
                is_escaped = True
                continue
            if char == '"':
                escaped_chars.append(char)
                in_string = False
                continue
            if ord(char) < 0x20:
                escaped_chars.append(replacements.get(char, f"\\u{ord(char):04x}"))
                continue
            escaped_chars.append(char)
            continue

        escaped_chars.append(char)
        if char == '"':
            in_string = True

    return "".join(escaped_chars)
