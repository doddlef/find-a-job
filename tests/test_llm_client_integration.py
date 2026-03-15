"""LLM client integration behavior tests for services."""

from typing import Any

from app.domain.services.job_description_service import JobDescriptionService
from app.domain.services.resume_polish_service import ResumePolishService
from app.domain.services.company_intel_service import CompanyIntelService
from app.domain.services.communication_service import CommunicationService
from app.domain.services.interview_prep_service import InterviewPrepService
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


def test_company_intel_service_uses_llm_payload_when_valid() -> None:
    service = CompanyIntelService(
        llm_client=_StaticLLMClient(
            {
                "company_name": "Acme",
                "relevance_note": "Momentum in API platform investments.",
                "signals": [
                    {
                        "title": "Acme announces platform update",
                        "summary": "New API features align with backend scaling focus.",
                        "source_url": "https://example.com/acme/platform-update",
                        "published_at": "2026-03-01T09:00:00Z",
                    }
                ],
            }
        )
    )

    result = service.fetch(company_name="Acme", target_role="Backend Engineer")

    assert result.company_name == "Acme"
    assert len(result.signals) == 1
    assert result.signals[0].source_url.unicode_string().startswith("https://")


def test_company_intel_service_falls_back_when_llm_fails() -> None:
    service = CompanyIntelService(llm_client=_FailingLLMClient())

    result = service.fetch(company_name="Acme", target_role="Backend Engineer")

    assert result.company_name == "Acme"
    assert len(result.signals) >= 1


def test_communication_service_uses_llm_payload_when_valid() -> None:
    service = CommunicationService(
        llm_client=_StaticLLMClient({"content": "Custom generated draft"})
    )

    content = service.generate_cover_letter(
        company_name="Acme",
        target_role="Backend Engineer",
        resume_text="Python engineer",
        jd_analysis=None,
    )

    assert content == "Custom generated draft"


def test_communication_service_falls_back_when_llm_fails() -> None:
    service = CommunicationService(llm_client=_FailingLLMClient())

    content = service.generate_cold_message(
        company_name="Acme",
        target_role="Backend Engineer",
        resume_text=None,
        jd_analysis=None,
    )

    assert "Acme" in content


def test_interview_prep_service_uses_llm_payload_when_valid() -> None:
    service = InterviewPrepService(
        llm_client=_StaticLLMClient(
            {
                "classic_questions": ["Why this company?", "Tell me about yourself."],
                "role_specific_questions": ["How do you design reliable APIs?"],
                "star_story_prompts": ["Share a STAR story on ownership."],
                "questions_for_interviewer": ["What are the first 90-day expectations?"],
                "prep_notes": ["Practice concise impact narrative."],
            }
        )
    )

    result = service.generate(
        company_name="Acme",
        target_role="Backend Engineer",
        resume_text="Python developer",
        jd_analysis=None,
    )

    assert "Why this company?" in result.classic_questions
    assert len(result.role_specific_questions) == 1


def test_interview_prep_service_falls_back_when_llm_fails() -> None:
    service = InterviewPrepService(llm_client=_FailingLLMClient())

    result = service.generate(
        company_name="Acme",
        target_role="Backend Engineer",
        resume_text=None,
        jd_analysis=None,
    )

    assert "Why this company?" in result.classic_questions
