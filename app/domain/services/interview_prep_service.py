"""Interview preparation service."""

from app.domain.models.generation_metadata import GenerationMetadata
from app.domain.models.interview_prep import InterviewPrepPackage
from app.domain.models.job_description import JobDescriptionAnalysis
from app.infra.clients import build_llm_client
from app.infra.clients.llm_client import LLMClient
from app.infra.prompts import prompt_registry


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
        package, _ = self.generate_with_trace(
            company_name=company_name,
            target_role=target_role,
            resume_text=resume_text,
            jd_analysis=jd_analysis,
        )
        return package

    def generate_with_trace(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> tuple[InterviewPrepPackage, GenerationMetadata]:
        """Generate interview prep package plus prompt/model trace metadata."""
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
        package = self._generate_fallback(
            company_name=company_name, target_role=target_role, jd_analysis=jd_analysis
        )
        metadata = GenerationMetadata(
            prompt_key="interview_prep_fallback",
            prompt_version="v1",
            model_id="rules:v1",
        )
        package.generation_metadata = metadata
        return package, metadata

    def _generate_with_llm(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> tuple[InterviewPrepPackage, GenerationMetadata]:
        """Use LLM to produce structured interview prep JSON."""
        template = prompt_registry.resolve("interview_prep")
        jd_json = jd_analysis.model_dump_json(indent=2) if jd_analysis else "null"
        system_prompt, user_prompt = template.render(
            company_name=company_name,
            target_role=target_role,
            resume_text=resume_text or "",
            jd_analysis_json=jd_json,
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        package = InterviewPrepPackage.model_validate(payload)
        metadata = GenerationMetadata(
            prompt_key=template.prompt_key,
            prompt_version=template.prompt_version,
            model_id=self._resolve_model_id(),
        )
        package.generation_metadata = metadata
        return package, metadata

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

    def _resolve_model_id(self) -> str:
        if self._llm_client is None:
            return "llm:unknown"
        return getattr(self._llm_client, "model_id", "llm:unknown")


interview_prep_service = InterviewPrepService(llm_client=build_llm_client())
