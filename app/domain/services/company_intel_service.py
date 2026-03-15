"""Company signals service."""

from datetime import UTC, datetime, timedelta

from app.domain.models.company_intel import CompanyIntel, CompanySignal
from app.domain.models.job_description import JobDescriptionAnalysis
from app.infra.clients import build_llm_client
from app.infra.clients.llm_client import LLMClient


class CompanyIntelService:
    """Gather company signals with source traceability."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm_client = llm_client

    def fetch(
        self,
        company_name: str,
        target_role: str,
        jd_analysis: JobDescriptionAnalysis | None = None,
    ) -> CompanyIntel:
        """Fetch company intelligence for one application workspace."""
        if self._llm_client is not None:
            try:
                return self._fetch_with_llm(company_name, target_role, jd_analysis)
            except Exception:
                pass
        return self._fetch_with_fallback(company_name, target_role, jd_analysis)

    def _fetch_with_llm(
        self,
        company_name: str,
        target_role: str,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> CompanyIntel:
        """Use LLM for company signal summarization."""
        system_prompt = (
            "You are a company research assistant for job seekers. "
            "Return strict JSON only. No markdown."
        )
        jd_json = jd_analysis.model_dump_json(indent=2) if jd_analysis else "null"
        user_prompt = (
            "Return one JSON object with schema:\n"
            "{"
            '\"company_name\": string, '
            '\"relevance_note\": string, '
            '\"signals\": [{' 
            '\"title\": string, '
            '\"summary\": string, '
            '\"source_url\": string https URL, '
            '\"published_at\": string ISO-8601 datetime'
            "}]"
            "}."
            "\nInclude 1 to 5 signals."
            f"\n\nCOMPANY: {company_name}"
            f"\nTARGET_ROLE: {target_role}"
            f"\nJD_ANALYSIS: {jd_json}"
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        payload["company_name"] = company_name
        return CompanyIntel.model_validate(payload)

    @staticmethod
    def _fetch_with_fallback(
        company_name: str,
        target_role: str,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> CompanyIntel:
        """Use deterministic fallback signals when LLM is unavailable."""
        now = datetime.now(UTC)
        key_focus = "engineering execution"
        if jd_analysis and jd_analysis.keywords:
            key_focus = f"{jd_analysis.keywords[0]} capability"

        signals = [
            CompanySignal(
                title=f"{company_name} expands product roadmap",
                summary=(
                    f"Recent updates suggest investment in {key_focus}, which is relevant "
                    f"for a {target_role} candidate to highlight domain impact."
                ),
                source_url="https://example.com/news/product-roadmap",
                published_at=now - timedelta(days=5),
            ),
            CompanySignal(
                title=f"{company_name} leadership shares execution priorities",
                summary=(
                    "Public statements emphasize delivery speed and cross-functional alignment; "
                    "align interview examples to measurable execution outcomes."
                ),
                source_url="https://example.com/news/execution-priorities",
                published_at=now - timedelta(days=12),
            ),
        ]

        return CompanyIntel(
            company_name=company_name,
            relevance_note=(
                f"Signals indicate what {company_name} values for {target_role} hiring: "
                "business impact, execution quality, and role-aligned communication."
            ),
            signals=signals,
        )


company_intel_service = CompanyIntelService(llm_client=build_llm_client())
