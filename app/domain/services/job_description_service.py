"""Job description analysis service."""

import re

from app.domain.models.enums import PriorityLevel
from app.domain.models.generation_metadata import GenerationMetadata
from app.domain.models.job_description import JobDescriptionAnalysis, RequirementItem
from app.infra.clients import build_llm_client
from app.infra.clients.llm_client import LLMClient
from app.infra.prompts import prompt_registry

_KEYWORDS = [
    "python",
    "fastapi",
    "sql",
    "aws",
    "docker",
    "kubernetes",
    "machine learning",
    "data analysis",
]


class JobDescriptionService:
    """Extract structured key points from raw JD text."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm_client = llm_client

    def analyze(self, jd_text: str) -> JobDescriptionAnalysis:
        """Analyze one job description text block."""
        if self._llm_client is not None:
            try:
                return self._analyze_with_llm(jd_text)
            except Exception:
                pass
        return self._analyze_with_rules(jd_text)

    def _analyze_with_llm(self, jd_text: str) -> JobDescriptionAnalysis:
        """Use LLM for structured JD analysis."""
        template = prompt_registry.resolve("job_description_analysis")
        system_prompt, user_prompt = template.render(
            jd_text=jd_text,
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        result = JobDescriptionAnalysis.model_validate(payload)
        result.generation_metadata = GenerationMetadata(
            prompt_key=template.prompt_key,
            prompt_version=template.prompt_version,
            model_id=self._resolve_model_id(),
        )
        return result

    def _analyze_with_rules(self, jd_text: str) -> JobDescriptionAnalysis:
        """Use deterministic extraction as fallback."""
        lines = [line.strip() for line in jd_text.splitlines() if line.strip()]
        text = "\n".join(lines)

        salary = self._extract_salary(text)
        location = self._extract_location(text)
        requirements = self._extract_requirements(lines)
        responsibilities = self._extract_responsibilities(lines)
        keywords = self._extract_keywords(text)
        suggestion_rate, suggestion_reason = self._build_suggestion(requirements, salary, location)

        return JobDescriptionAnalysis(
            salary=salary,
            location=location,
            requirements=requirements,
            responsibilities=responsibilities,
            keywords=keywords,
            suggestion_rate=suggestion_rate,
            suggestion_reason=suggestion_reason,
            generation_metadata=GenerationMetadata(
                prompt_key="job_description_analysis_fallback",
                prompt_version="v1",
                model_id="rules:v1",
            ),
        )

    def _resolve_model_id(self) -> str:
        if self._llm_client is None:
            return "llm:unknown"
        return getattr(self._llm_client, "model_id", "llm:unknown")

    @staticmethod
    def _extract_salary(text: str) -> str | None:
        patterns = [
            r"\$\s?\d{2,3}[kK]\s?-\s?\$\s?\d{2,3}[kK]",
            r"\$\s?\d{2,3},?\d{3}\s?-\s?\$\s?\d{2,3},?\d{3}",
            r"salary\s*:\s*[^\n]+",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                return match.group(0).strip()
        return None

    @staticmethod
    def _extract_location(text: str) -> str | None:
        patterns = [
            r"location\s*:\s*([^\n]+)",
            r"based in\s+([^\n,.]+)",
            r"remote|hybrid|on[- ]site",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if not match:
                continue
            if match.lastindex:
                return match.group(1).strip()
            return match.group(0).strip()
        return None

    def _extract_requirements(self, lines: list[str]) -> list[RequirementItem]:
        requirements: list[RequirementItem] = []
        for line in lines:
            normalized = line.lower()
            if not self._is_requirement_line(normalized):
                continue
            requirements.append(
                RequirementItem(
                    text=line,
                    priority=self._priority_from_line(normalized),
                )
            )

        return requirements[:10]

    @staticmethod
    def _is_requirement_line(normalized_line: str) -> bool:
        requirement_markers = [
            "must",
            "required",
            "requirement",
            "experience",
            "proficient",
            "knowledge",
            "familiar",
            "preferred",
            "nice to have",
            "plus",
        ]
        bullet_prefixes = ("-", "*", "•", "1.", "2.", "3.", "4.", "5.")
        return normalized_line.startswith(bullet_prefixes) or any(
            marker in normalized_line for marker in requirement_markers
        )

    @staticmethod
    def _priority_from_line(normalized_line: str) -> PriorityLevel:
        if any(token in normalized_line for token in ["must", "required", "requirement"]):
            return PriorityLevel.MUST_HAVE
        if any(token in normalized_line for token in ["nice to have", "preferred", "plus"]):
            return PriorityLevel.NICE_TO_HAVE
        return PriorityLevel.IMPORTANT

    @staticmethod
    def _extract_responsibilities(lines: list[str]) -> list[str]:
        responsibilities: list[str] = []
        for line in lines:
            normalized = line.lower()
            if "responsibilit" in normalized or normalized.startswith("you will"):
                responsibilities.append(line)
        return responsibilities[:8]

    @staticmethod
    def _extract_keywords(text: str) -> list[str]:
        normalized = text.lower()
        return [keyword for keyword in _KEYWORDS if keyword in normalized]

    @staticmethod
    def _build_suggestion(
        requirements: list[RequirementItem],
        salary: str | None,
        location: str | None,
    ) -> tuple[int, str]:
        score = 50
        must_have_count = sum(1 for item in requirements if item.priority == PriorityLevel.MUST_HAVE)
        if must_have_count > 0:
            score += 15
        if len(requirements) >= 4:
            score += 10
        if salary:
            score += 10
        if location:
            score += 10

        score = min(100, score)
        reason = (
            "Recommendation based on requirement clarity, key constraints availability, "
            "and overall JD completeness."
        )
        return score, reason


job_description_service = JobDescriptionService(llm_client=build_llm_client())
