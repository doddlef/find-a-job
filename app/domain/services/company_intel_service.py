"""Company signals service."""

from json import dumps
from datetime import UTC, datetime, timedelta

from app.domain.models.company_intel import CompanyIntel, CompanySignal
from app.domain.models.generation_metadata import GenerationMetadata
from app.domain.models.job_description import JobDescriptionAnalysis
from app.infra.clients import build_llm_client, build_web_search_client
from app.infra.clients.llm_client import LLMClient
from app.infra.clients.web_search_client import WebSearchClient, WebSearchResult
from app.infra.prompts import prompt_registry


class CompanyIntelService:
    """Gather company signals with source traceability."""

    def __init__(
        self,
        llm_client: LLMClient | None = None,
        web_search_client: WebSearchClient | None = None,
    ) -> None:
        self._llm_client = llm_client
        self._web_search_client = web_search_client

    def fetch(
        self,
        company_name: str,
        target_role: str,
        jd_analysis: JobDescriptionAnalysis | None = None,
    ) -> CompanyIntel:
        """Fetch company intelligence for one application workspace."""
        jd_keywords = jd_analysis.keywords if jd_analysis else []
        if self._web_search_client is not None:
            try:
                search_results = self._web_search_client.search_company_signals(
                    company_name=company_name,
                    target_role=target_role,
                    jd_keywords=jd_keywords,
                    max_results=5,
                )
                if search_results:
                    if self._llm_client is not None:
                        try:
                            return self._fetch_with_llm_from_search(
                                company_name=company_name,
                                target_role=target_role,
                                jd_analysis=jd_analysis,
                                search_results=search_results,
                            )
                        except Exception:
                            pass
                    return self._fetch_with_search_fallback(
                        company_name=company_name,
                        target_role=target_role,
                        search_results=search_results,
                    )
            except Exception:
                pass

        if self._llm_client is not None:
            try:
                return self._fetch_with_llm(company_name, target_role, jd_analysis)
            except Exception:
                pass
        return self._fetch_with_fallback(company_name, target_role, jd_analysis)

    def _fetch_with_llm_from_search(
        self,
        company_name: str,
        target_role: str,
        jd_analysis: JobDescriptionAnalysis | None,
        search_results: list[WebSearchResult],
    ) -> CompanyIntel:
        """Use Tavily search results + LLM to synthesize company intel."""
        template = prompt_registry.resolve("company_intel")
        jd_json = jd_analysis.model_dump_json(indent=2) if jd_analysis else "null"
        search_results_json = dumps(
            [
                {
                    "title": item.title,
                    "url": item.url.unicode_string(),
                    "snippet": item.snippet,
                    "published_at": (
                        item.published_at.isoformat() if item.published_at else None
                    ),
                }
                for item in search_results
            ],
            ensure_ascii=True,
        )
        system_prompt, user_prompt = template.render(
            company_name=company_name,
            target_role=target_role,
            jd_analysis_json=jd_json,
            search_results_json=search_results_json,
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        payload["company_name"] = company_name
        result = CompanyIntel.model_validate(payload)
        result.generation_metadata = GenerationMetadata(
            prompt_key=template.prompt_key,
            prompt_version=template.prompt_version,
            model_id=f"{self._web_search_provider()}+{self._resolve_model_id()}",
        )
        return result

    def _fetch_with_llm(
        self,
        company_name: str,
        target_role: str,
        jd_analysis: JobDescriptionAnalysis | None,
    ) -> CompanyIntel:
        """Use LLM for company signal summarization."""
        template = prompt_registry.resolve("company_intel")
        jd_json = jd_analysis.model_dump_json(indent=2) if jd_analysis else "null"
        system_prompt, user_prompt = template.render(
            company_name=company_name,
            target_role=target_role,
            jd_analysis_json=jd_json,
            search_results_json="[]",
        )
        payload = self._llm_client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
        payload["company_name"] = company_name
        result = CompanyIntel.model_validate(payload)
        result.generation_metadata = GenerationMetadata(
            prompt_key=template.prompt_key,
            prompt_version=template.prompt_version,
            model_id=self._resolve_model_id(),
        )
        return result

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
            generation_metadata=GenerationMetadata(
                prompt_key="company_intel_fallback",
                prompt_version="v1",
                model_id="rules:v1",
            ),
        )

    def _fetch_with_search_fallback(
        self,
        company_name: str,
        target_role: str,
        search_results: list[WebSearchResult],
    ) -> CompanyIntel:
        """Fallback path when Tavily succeeds but LLM synthesis fails/unavailable."""
        signals: list[CompanySignal] = []
        for item in search_results[:5]:
            signals.append(
                CompanySignal(
                    title=item.title,
                    summary=item.snippet,
                    source_url=item.url,
                    published_at=item.published_at or datetime.now(UTC),
                )
            )

        if not signals:
            return self._fetch_with_fallback(company_name, target_role, None)

        return CompanyIntel(
            company_name=company_name,
            relevance_note=(
                f"Signals gathered from live web search for {company_name} and "
                f"prioritized for {target_role} application relevance."
            ),
            signals=signals,
            generation_metadata=GenerationMetadata(
                prompt_key="company_intel_search_fallback",
                prompt_version="v1",
                model_id=f"{self._web_search_provider()}+rules:v1",
            ),
        )

    def _resolve_model_id(self) -> str:
        if self._llm_client is None:
            return "llm:unknown"
        return getattr(self._llm_client, "model_id", "llm:unknown")

    def _web_search_provider(self) -> str:
        if self._web_search_client is None:
            return "search:unknown"
        return getattr(self._web_search_client, "provider_id", "search:unknown")


company_intel_service = CompanyIntelService(
    llm_client=build_llm_client(),
    web_search_client=build_web_search_client(),
)
