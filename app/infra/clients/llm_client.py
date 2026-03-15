"""LLM client contract."""

from typing import Any, Protocol


class LLMClient(Protocol):
    """Provider-agnostic LLM client contract for structured generation."""

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Generate one JSON payload from prompts."""
