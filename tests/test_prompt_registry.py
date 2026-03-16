"""Prompt registry tests."""

from app.infra.prompts.prompt_registry import PromptRegistryError, PromptTemplate, prompt_registry


def test_prompt_registry_loads_external_prompt_by_key_and_version() -> None:
    template = prompt_registry.resolve("job_description_analysis", "v1")

    system_prompt, user_prompt = template.render(jd_text="Must have Python")

    assert template.prompt_key == "job_description_analysis"
    assert template.prompt_version == "v1"
    assert "JSON" in system_prompt
    assert "Must have Python" in user_prompt


def test_prompt_registry_returns_stable_error_for_unknown_key() -> None:
    try:
        prompt_registry.resolve("unknown_key")
    except PromptRegistryError as exc:
        assert exc.code == "prompt_template_not_found"
        assert "Unknown prompt key" in exc.message
    else:
        raise AssertionError("expected PromptRegistryError")


def test_prompt_registry_returns_stable_error_for_unknown_version() -> None:
    try:
        prompt_registry.resolve("job_description_analysis", "v999")
    except PromptRegistryError as exc:
        assert exc.code == "prompt_template_not_found"
        assert "version=v999" in exc.message
    else:
        raise AssertionError("expected PromptRegistryError")


def test_prompt_template_render_keeps_literal_json_braces() -> None:
    template = PromptTemplate(
        prompt_key="test_prompt",
        prompt_version="v1",
        system_template="Return strict JSON.",
        user_template='Schema: {"content": string}. Company: {company_name}',
    )

    _, user_prompt = template.render(company_name="Acme")

    assert '{"content": string}' in user_prompt
    assert "Company: Acme" in user_prompt


def test_prompt_template_render_missing_placeholder_raises_stable_error() -> None:
    template = PromptTemplate(
        prompt_key="test_prompt",
        prompt_version="v1",
        system_template="x",
        user_template="Role: {target_role}",
    )

    try:
        template.render(company_name="Acme")
    except PromptRegistryError as exc:
        assert exc.code == "invalid_prompt_template"
        assert "target_role" in exc.message
    else:
        raise AssertionError("expected PromptRegistryError")
