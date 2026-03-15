"""LLM client integration behavior tests for services."""

from typing import Any

from app.domain.services.job_description_service import JobDescriptionService
from app.domain.services.resume_polish_service import ResumePolishService
from app.infra.clients.ollama_llm_client import _extract_json_payload


class _StaticLLMClient:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        return self._payload


class _FailingLLMClient:
    def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        raise RuntimeError("ollama unavailable")


def test_extract_json_payload_parses_fenced_json() -> None:
    raw = """```json
{"salary":"$100k-$120k"}
```"""
    parsed = _extract_json_payload(raw)
    assert parsed["salary"] == "$100k-$120k"


def test_job_description_service_uses_llm_payload_when_valid() -> None:
    service = JobDescriptionService(
        llm_client=_StaticLLMClient(
            {
                "salary": "$100k-$120k",
                "location": "Remote",
                "requirements": [
                    {"text": "Must have Python", "priority": "must_have"}
                ],
                "responsibilities": ["Build APIs"],
                "keywords": ["python"],
                "suggestion_rate": 84,
                "suggestion_reason": "Strong fit",
            }
        )
    )

    result = service.analyze("any jd")

    assert result.salary == "$100k-$120k"
    assert result.requirements[0].priority.value == "must_have"
    assert result.suggestion_rate == 84


def test_job_description_service_falls_back_to_rules_when_llm_fails() -> None:
    service = JobDescriptionService(llm_client=_FailingLLMClient())

    result = service.analyze("Location: Remote\nSalary: $120k-$150k\nMust have Python")

    assert result.salary == "$120k-$150k"
    assert result.location == "Remote"
    assert result.suggestion_rate >= 0


def test_resume_polish_service_uses_llm_payload_when_valid() -> None:
    jd = JobDescriptionService(llm_client=_FailingLLMClient()).analyze(
        "Location: Remote\nMust have Python"
    )
    service = ResumePolishService(
        llm_client=_StaticLLMClient(
            {
                "profile_gaps": ["Missing production FastAPI story"],
                "improvement_points": ["Add quantified API reliability metric"],
            }
        )
    )

    result = service.polish(resume_text="Python developer", jd_analysis=jd)

    assert result.profile_gaps == ["Missing production FastAPI story"]
    assert result.improvement_points == ["Add quantified API reliability metric"]
