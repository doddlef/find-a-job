"""External prompt registry with key/version resolution."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.core.config import settings


class PromptRegistryError(Exception):
    """Stable prompt registry error with machine-readable code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class PromptTemplate:
    """Prompt template with structured system/user sections."""

    prompt_key: str
    prompt_version: str
    system_template: str
    user_template: str

    def render(self, **kwargs: str) -> tuple[str, str]:
        """Render both prompt sections with string formatting context."""
        return self.system_template.format(**kwargs), self.user_template.format(**kwargs)


class PromptRegistry:
    """Load prompts from `app/prompts/<key>/<version>.md`."""

    def __init__(self, base_dir: Path, defaults: dict[str, str]) -> None:
        self._base_dir = base_dir
        self._defaults = defaults

    def resolve(self, prompt_key: str, prompt_version: str | None = None) -> PromptTemplate:
        """Resolve one prompt template by key/version."""
        version = prompt_version or self._defaults.get(prompt_key)
        if not version:
            raise PromptRegistryError(
                code="prompt_template_not_found",
                message=f"Unknown prompt key: {prompt_key}",
            )

        prompt_path = self._base_dir / prompt_key / f"{version}.md"
        if not prompt_path.exists():
            raise PromptRegistryError(
                code="prompt_template_not_found",
                message=(
                    f"Prompt template not found for key={prompt_key}, version={version}"
                ),
            )

        text = prompt_path.read_text(encoding="utf-8")
        system_template, user_template = _parse_prompt_sections(text, prompt_path)
        return PromptTemplate(
            prompt_key=prompt_key,
            prompt_version=version,
            system_template=system_template,
            user_template=user_template,
        )


def _parse_prompt_sections(text: str, prompt_path: Path) -> tuple[str, str]:
    system_marker = "## System"
    user_marker = "## User"

    system_start = text.find(system_marker)
    user_start = text.find(user_marker)
    if system_start == -1 or user_start == -1 or user_start <= system_start:
        raise PromptRegistryError(
            code="invalid_prompt_template",
            message=(
                f"Prompt file must contain '## System' and '## User' sections: {prompt_path}"
            ),
        )

    system_text = text[system_start + len(system_marker) : user_start].strip()
    user_text = text[user_start + len(user_marker) :].strip()

    if not system_text or not user_text:
        raise PromptRegistryError(
            code="invalid_prompt_template",
            message=f"Prompt sections cannot be empty: {prompt_path}",
        )

    return system_text, user_text


prompt_registry = PromptRegistry(
    base_dir=Path(__file__).resolve().parents[2] / "prompts",
    defaults={
        "job_description_analysis": settings.prompt_version_job_description_analysis,
        "resume_polish": settings.prompt_version_resume_polish,
        "company_intel": settings.prompt_version_company_intel,
        "communication_cover_letter": settings.prompt_version_communication_cover_letter,
        "communication_cold_message": settings.prompt_version_communication_cold_message,
        "interview_prep": settings.prompt_version_interview_prep,
    },
)
