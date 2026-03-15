"""Resume polish service."""

import base64

from app.domain.models.job_description import JobDescriptionAnalysis
from app.domain.models.resume_polish import ResumePolishResult
from app.infra.clients import build_llm_client
from app.infra.clients.llm_client import LLMClient


class ResumePolishService:
    """Generate resume gap and improvement suggestions from JD context."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm_client = llm_client

    def polish(self, resume_text: str, jd_analysis: JobDescriptionAnalysis) -> ResumePolishResult:
        """Create gap analysis and improvements for one resume."""
        if self._llm_client is not None:
            try:
                return self._polish_with_llm(resume_text, jd_analysis)
            except Exception:
                pass
        return self._polish_with_rules(resume_text, jd_analysis)

    def _polish_with_llm(
        self,
        resume_text: str,
        jd_analysis: JobDescriptionAnalysis,
    ) -> ResumePolishResult:
        """Use LLM for gap analysis and improvement points."""
        system_prompt = (
            "You are a resume optimization assistant. "
            "Return strict JSON only. No markdown."
        )
        user_prompt = (
            "Given resume text and JD analysis, return one JSON object with schema:\n"
            "{"
            '\"profile_gaps\": [string], '
            '\"improvement_points\": [string]'
            "}."
            "\nKeep each list between 3 and 8 concise items."
            f"\n\nRESUME:\n{resume_text}\n\nJD_ANALYSIS:\n{jd_analysis.model_dump_json(indent=2)}"
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        return ResumePolishResult.model_validate(payload)

    def _polish_with_rules(
        self,
        resume_text: str,
        jd_analysis: JobDescriptionAnalysis,
    ) -> ResumePolishResult:
        """Use deterministic resume polishing as a fallback."""
        normalized_resume = resume_text.lower()

        profile_gaps: list[str] = []
        for requirement in jd_analysis.requirements:
            key_phrase = requirement.text.lower()
            if key_phrase not in normalized_resume:
                profile_gaps.append(
                    f"Missing direct evidence for requirement: {requirement.text}"
                )

        if not profile_gaps:
            profile_gaps.append(
                "No major requirement gaps detected; strengthen quantified impact metrics."
            )

        improvement_points = [
            "Rewrite top 3 experience bullets to mirror must-have requirement keywords.",
            "Add measurable outcomes (%, $, latency, scale) for each relevant project.",
            "Move most relevant technical stack near top of resume summary section.",
        ]

        if jd_analysis.location:
            improvement_points.append(
                f"Clarify location/work authorization alignment with '{jd_analysis.location}'."
            )

        if jd_analysis.salary:
            improvement_points.append(
                "Prepare one bullet showing level/impact alignment with salary band expectations."
            )

        return ResumePolishResult(
            profile_gaps=profile_gaps[:8],
            improvement_points=improvement_points[:8],
        )

    def render_pdf_base64(
        self,
        application_id: str,
        polish_result: ResumePolishResult,
    ) -> str:
        """Render a minimal PDF payload as base64 string."""
        lines = [
            "%PDF-1.4",
            f"% Application: {application_id}",
            "% Resume Polish Summary",
            "% Gaps:",
        ]
        lines.extend([f"% - {gap}" for gap in polish_result.profile_gaps])
        lines.append("% Improvements:")
        lines.extend([f"% - {item}" for item in polish_result.improvement_points])
        lines.append("%%EOF")

        pdf_content = "\n".join(lines).encode("utf-8")
        return base64.b64encode(pdf_content).decode("utf-8")


resume_polish_service = ResumePolishService(llm_client=build_llm_client())
