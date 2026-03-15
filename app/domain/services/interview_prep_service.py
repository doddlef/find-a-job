"""Interview preparation service."""

from app.domain.models.interview_prep import InterviewPrepPackage
from app.domain.models.job_description import JobDescriptionAnalysis
from app.infra.clients import build_llm_client
from app.infra.clients.llm_client import LLMClient


class InterviewPrepService:
    """Generate interview prep packages on explicit request."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm_client = llm_client

    def generate(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> InterviewPrepPackage:
        """Generate one interview prep package."""
        if self._llm_client is not None:
            try:
                return self._generate_with_llm(
                    company_name=company_name,
                    target_role=target_role,
                    resume_text=resume_text,
                    jd_analysis=jd_analysis,
                )
            except Exception:
                pass
        return self._generate_fallback(
            company_name=company_name,
            target_role=target_role,
            jd_analysis=jd_analysis,
        )

    def _generate_with_llm(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> InterviewPrepPackage:
        """Use LLM to produce structured interview prep JSON."""
        system_prompt = (
            "You are an interview coach. Return strict JSON only. No markdown."
        )
        jd_json = jd_analysis.model_dump_json(indent=2) if jd_analysis else "null"
        user_prompt = (
            "Return one JSON object with schema: "
            "{"
            '\"classic_questions\": [string], '
            '\"role_specific_questions\": [string], '
            '\"star_story_prompts\": [string], '
            '\"questions_for_interviewer\": [string], '
            '\"prep_notes\": [string]'
            "}."
            "\nInclude at least 3 classic questions and ensure one is exactly 'Why this company?'."
            f"\nCompany: {company_name}"
            f"\nRole: {target_role}"
            f"\nResume: {resume_text or ''}"
            f"\nJD analysis: {jd_json}"
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        return InterviewPrepPackage.model_validate(payload)

    @staticmethod
    def _generate_fallback(
        company_name: str,
        target_role: str,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> InterviewPrepPackage:
        """Build deterministic interview prep package fallback."""
        keyword = jd_analysis.keywords[0] if jd_analysis and jd_analysis.keywords else "core backend"
        classic_questions = [
            "Why this company?",
            "Tell me about yourself.",
            "Why are you interested in this role?",
            "Describe a challenging project and how you handled it.",
        ]
        role_specific_questions = [
            f"How would you design a reliable {keyword} service for high traffic?",
            f"How do you prioritize trade-offs for {target_role} roadmap delivery?",
            "How do you debug and improve API latency regressions?",
        ]
        star_story_prompts = [
            "Prepare one STAR story about conflict resolution across engineering and product.",
            "Prepare one STAR story about improving reliability with measurable outcomes.",
            "Prepare one STAR story about shipping under tight deadlines.",
        ]
        questions_for_interviewer = [
            f"What are the top success metrics for this {target_role} role in the first 90 days?",
            f"How is the {company_name} team structured for cross-functional delivery?",
            "What technical risks are highest priority this quarter?",
        ]
        prep_notes = [
            "Practice concise 60-second and 3-minute role narrative versions.",
            "Map experience bullets to requirements and quantify outcomes.",
            "Prepare one example for leadership, ownership, and collaboration.",
        ]
        return InterviewPrepPackage(
            classic_questions=classic_questions,
            role_specific_questions=role_specific_questions,
            star_story_prompts=star_story_prompts,
            questions_for_interviewer=questions_for_interviewer,
            prep_notes=prep_notes,
        )


interview_prep_service = InterviewPrepService(llm_client=build_llm_client())
