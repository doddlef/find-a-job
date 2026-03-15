"""Communication asset generation service."""

from app.domain.models.job_description import JobDescriptionAnalysis
from app.infra.clients import build_llm_client
from app.infra.clients.llm_client import LLMClient


class CommunicationService:
    """Generate user-requested communication assets."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm_client = llm_client

    def generate_cover_letter(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> str:
        """Generate a role-specific cover letter draft."""
        if self._llm_client is not None:
            try:
                return self._generate_with_llm(
                    asset_type="cover_letter",
                    company_name=company_name,
                    target_role=target_role,
                    resume_text=resume_text,
                    jd_analysis=jd_analysis,
                )
            except Exception:
                pass
        return self._cover_letter_fallback(company_name, target_role, resume_text, jd_analysis)

    def generate_cold_message(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> str:
        """Generate a concise outreach cold message draft."""
        if self._llm_client is not None:
            try:
                return self._generate_with_llm(
                    asset_type="cold_message",
                    company_name=company_name,
                    target_role=target_role,
                    resume_text=resume_text,
                    jd_analysis=jd_analysis,
                )
            except Exception:
                pass
        return self._cold_message_fallback(company_name, target_role, jd_analysis)

    def _generate_with_llm(
        self,
        asset_type: str,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> str:
        """Generate one communication artifact with LLM."""
        system_prompt = (
            "You generate professional communication assets for job applications. "
            "Return strict JSON only. No markdown."
        )
        jd_json = jd_analysis.model_dump_json(indent=2) if jd_analysis else "null"
        user_prompt = (
            "Return one JSON object with schema: {\"content\": string}."
            f"\nAsset type: {asset_type}"
            f"\nCompany: {company_name}"
            f"\nRole: {target_role}"
            f"\nResume text: {resume_text or ''}"
            f"\nJD analysis: {jd_json}"
            "\nWrite concise, concrete, professional output with role-company alignment."
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        content = payload.get("content")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("invalid communication content")
        return content.strip()

    @staticmethod
    def _cover_letter_fallback(
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> str:
        """Build deterministic fallback cover letter."""
        keyword_hint = "deliver measurable engineering impact"
        if jd_analysis and jd_analysis.keywords:
            keyword_hint = f"deliver measurable impact with {jd_analysis.keywords[0]}"

        experience_hint = "I bring relevant backend experience."
        if resume_text:
            experience_hint = "I have led backend projects and shipped production improvements."

        return (
            f"Dear Hiring Team at {company_name},\n\n"
            f"I am applying for the {target_role} role. {experience_hint} "
            f"I am excited to {keyword_hint} while partnering across product and engineering.\n\n"
            "Thank you for your consideration."
        )

    @staticmethod
    def _cold_message_fallback(
        company_name: str,
        target_role: str,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> str:
        """Build deterministic fallback cold message."""
        focus = "backend delivery"
        if jd_analysis and jd_analysis.keywords:
            focus = jd_analysis.keywords[0]

        return (
            f"Hi, I am interested in the {target_role} opportunity at {company_name}. "
            f"I have hands-on experience in {focus} and would value a quick conversation "
            "about how I can contribute."
        )


communication_service = CommunicationService(llm_client=build_llm_client())
