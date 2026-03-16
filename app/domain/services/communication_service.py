"""Communication asset generation service."""
import logging

from fastapi import logger

from app.domain.models.generation_metadata import GenerationMetadata
from app.domain.models.job_description import JobDescriptionAnalysis
from app.infra.clients import build_llm_client
from app.infra.clients.llm_client import LLMClient
from app.infra.prompts import prompt_registry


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
        content, _ = self.generate_cover_letter_with_trace(
            company_name=company_name,
            target_role=target_role,
            resume_text=resume_text,
            jd_analysis=jd_analysis,
        )
        return content

    def generate_cover_letter_with_trace(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> tuple[str, GenerationMetadata]:
        """Generate cover letter plus prompt/model trace metadata."""
        if self._llm_client is not None:
            try:
                logging.info("---- Generating cover letter with LLM ----")
                return self._generate_with_llm(
                    asset_type="cover_letter",
                    company_name=company_name,
                    target_role=target_role,
                    resume_text=resume_text,
                    jd_analysis=jd_analysis,
                )
            except Exception:
                logging.exception("---- LLM generation failed ----")
                pass
        return (
            self._cover_letter_fallback(company_name, target_role, resume_text, jd_analysis),
            GenerationMetadata(
                prompt_key="communication_cover_letter_fallback",
                prompt_version="v1",
                model_id="rules:v1",
            ),
        )

    def generate_cold_message(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> str:
        """Generate a concise outreach cold message draft."""
        content, _ = self.generate_cold_message_with_trace(
            company_name=company_name,
            target_role=target_role,
            resume_text=resume_text,
            jd_analysis=jd_analysis,
        )
        return content

    def generate_cold_message_with_trace(
        self,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> tuple[str, GenerationMetadata]:
        """Generate cold message plus prompt/model trace metadata."""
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
        return (
            self._cold_message_fallback(company_name, target_role, jd_analysis),
            GenerationMetadata(
                prompt_key="communication_cold_message_fallback",
                prompt_version="v1",
                model_id="rules:v1",
            ),
        )

    def _generate_with_llm(
        self,
        asset_type: str,
        company_name: str,
        target_role: str,
        resume_text: str | None,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> tuple[str, GenerationMetadata]:
        """Generate one communication artifact with LLM."""
        prompt_key = (
            "communication_cover_letter"
            if asset_type == "cover_letter"
            else "communication_cold_message"
        )
        template = prompt_registry.resolve(prompt_key)
        jd_json = jd_analysis.model_dump_json(indent=2) if jd_analysis else "null"
        system_prompt, user_prompt = template.render(
            company_name=company_name,
            target_role=target_role,
            resume_text=resume_text or "",
            jd_analysis_json=jd_json,
        )
        logging.info(f"---- LLM prompt:\n {system_prompt} \n LLM user prompt:\n {user_prompt} ----")
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        content = payload.get("content")
        logging.info("---- LLM response:\n{content} ----")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("invalid communication content")
        return (
            content.strip(),
            GenerationMetadata(
                prompt_key=template.prompt_key,
                prompt_version=template.prompt_version,
                model_id=self._resolve_model_id(),
            ),
        )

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

    def _resolve_model_id(self) -> str:
        if self._llm_client is None:
            return "llm:unknown"
        return getattr(self._llm_client, "model_id", "llm:unknown")


communication_service = CommunicationService(llm_client=build_llm_client())
