"""Resume polish service."""

import base64
from io import BytesIO

from app.domain.models.generation_metadata import GenerationMetadata
from app.domain.models.job_description import JobDescriptionAnalysis
from app.domain.models.resume_polish import ResumeBulletRewrite, ResumePolishResult
from app.infra.clients import build_llm_client
from app.infra.clients.llm_client import LLMClient
from app.infra.prompts import prompt_registry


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
        template = prompt_registry.resolve("resume_polish")
        system_prompt, user_prompt = template.render(
            resume_text=resume_text,
            jd_analysis_json=jd_analysis.model_dump_json(indent=2),
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        result = ResumePolishResult.model_validate(payload)
        if not result.rewrite_mappings:
            result.rewrite_mappings = self._build_rewrite_mappings(resume_text, jd_analysis)
        result.generation_metadata = GenerationMetadata(
            prompt_key=template.prompt_key,
            prompt_version=template.prompt_version,
            model_id=self._resolve_model_id(),
        )
        return result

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

        rewrite_mappings = self._build_rewrite_mappings(resume_text, jd_analysis)

        return ResumePolishResult(
            profile_gaps=profile_gaps[:8],
            improvement_points=improvement_points[:8],
            rewrite_mappings=rewrite_mappings,
            generation_metadata=GenerationMetadata(
                prompt_key="resume_polish_fallback",
                prompt_version="v1",
                model_id="rules:v1",
            ),
        )

    def _resolve_model_id(self) -> str:
        if self._llm_client is None:
            return "llm:unknown"
        return getattr(self._llm_client, "model_id", "llm:unknown")

    def render_pdf_base64(
        self,
        application_id: str,
        polish_result: ResumePolishResult,
    ) -> str:
        """Render a formatted PDF payload as base64 string."""
        try:
            from reportlab.lib.pagesizes import LETTER
            from reportlab.pdfgen import canvas
        except ImportError as exc:
            raise RuntimeError("reportlab is required for PDF rendering.") from exc

        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=LETTER)

        width, height = LETTER
        left_margin = 54
        line_height = 16
        y = height - 60

        def draw_line(text: str, *, indent: int = 0, heading: bool = False) -> float:
            nonlocal y
            font_name = "Helvetica-Bold" if heading else "Helvetica"
            font_size = 13 if heading else 10
            pdf.setFont(font_name, font_size)
            max_chars = 94 - indent
            chunks = _wrap_text(text, max_chars=max_chars)
            for chunk in chunks:
                if y < 60:
                    pdf.showPage()
                    y = height - 60
                    pdf.setFont(font_name, font_size)
                pdf.drawString(left_margin + (indent * 8), y, chunk)
                y -= line_height
            return y

        draw_line("Resume Polish Summary", heading=True)
        y -= 6
        draw_line(f"Application ID: {application_id}")
        y -= 6
        draw_line("Profile Gaps", heading=True)
        for gap in polish_result.profile_gaps:
            draw_line(f"- {gap}", indent=1)
        y -= 4
        draw_line("Improvement Points", heading=True)
        for point in polish_result.improvement_points:
            draw_line(f"- {point}", indent=1)
        if polish_result.rewrite_mappings:
            y -= 4
            draw_line("Bullet Rewrites", heading=True)
            for item in polish_result.rewrite_mappings[:6]:
                draw_line(f"- Source: {item.source_bullet}", indent=1)
                draw_line(f"  Rewrite: {item.rewritten_bullet}", indent=1)
                draw_line(f"  Why: {item.why_this_change}", indent=1)
                draw_line(f"  Linked JD: {item.jd_requirement_linked}", indent=1)

        pdf.save()
        pdf_content = buffer.getvalue()
        buffer.close()
        return base64.b64encode(pdf_content).decode("utf-8")

    def _build_rewrite_mappings(
        self,
        resume_text: str,
        jd_analysis: JobDescriptionAnalysis,
    ) -> list[ResumeBulletRewrite]:
        """Build deterministic source-to-rewrite mappings aligned to JD requirements."""
        source_bullets = _extract_resume_bullets(resume_text)
        if not source_bullets:
            source_bullets = [
                "Delivered backend features with cross-functional collaboration."
            ]

        requirement_texts = [item.text for item in jd_analysis.requirements]
        if not requirement_texts:
            requirement_texts = ["role-relevant engineering delivery"]

        rewrites: list[ResumeBulletRewrite] = []
        max_items = min(3, len(source_bullets))
        for index in range(max_items):
            source = source_bullets[index]
            linked_requirement = requirement_texts[index % len(requirement_texts)]
            rewritten = _rewrite_bullet(source, linked_requirement)
            rewrites.append(
                ResumeBulletRewrite(
                    source_bullet=source,
                    rewritten_bullet=rewritten,
                    why_this_change=(
                        "Aligns resume language with JD requirement and adds measurable impact framing."
                    ),
                    jd_requirement_linked=linked_requirement,
                )
            )
        return rewrites


def _wrap_text(text: str, max_chars: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    chunks: list[str] = []
    current = words[0]
    for word in words[1:]:
        if len(current) + 1 + len(word) <= max_chars:
            current = f"{current} {word}"
            continue
        chunks.append(current)
        current = word
    chunks.append(current)
    return chunks


def _extract_resume_bullets(resume_text: str) -> list[str]:
    bullets: list[str] = []
    for line in resume_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(("-", "*", "•")):
            bullets.append(stripped.lstrip("-*• ").strip())
            continue
        lower = stripped.lower()
        if lower.startswith(("built ", "led ", "implemented ", "designed ", "improved ")):
            bullets.append(stripped)
    return bullets[:6]


def _rewrite_bullet(source_bullet: str, requirement_text: str) -> str:
    base = source_bullet.rstrip(".")
    return (
        f"{base}, directly supporting requirement '{requirement_text}', "
        "and delivered measurable impact through improved reliability and performance."
    )


resume_polish_service = ResumePolishService(llm_client=build_llm_client())
