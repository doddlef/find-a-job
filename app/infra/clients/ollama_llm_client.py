"""Ollama-backed LLM client implementation."""

import json
from typing import Any

import httpx


class OllamaLLMClient:
    """Call local Ollama `/api/generate` and parse JSON responses."""

    def __init__(self, base_url: str, model: str, timeout_seconds: float = 60.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout_seconds = timeout_seconds

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Generate and parse one JSON object from Ollama."""
        prompt = f"System:\n{system_prompt}\n\nUser:\n{user_prompt}"
        with httpx.Client(timeout=self._timeout_seconds) as client:
            response = client.post(
                f"{self._base_url}/api/generate",
                json={
                    "model": self._model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.2},
                },
            )
            response.raise_for_status()

        raw_text = response.json().get("response", "")
        payload = _extract_json_payload(raw_text)
        if not isinstance(payload, dict):
            raise ValueError("Ollama did not return a JSON object")
        return payload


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
        return json.loads(text[start : end + 1])
