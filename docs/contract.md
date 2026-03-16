# Engineering Contract (Backend Consistency)

This document defines coding and formatting rules for the FastAPI backend so the project stays consistent as it grows.

## 1. Core Principles

- Prefer clarity over cleverness.
- Keep modules small and single-purpose.
- Make behavior explicit; avoid hidden side effects.
- Keep v1 account-less and workspace-driven.
- Never auto-run downstream workflow steps unless explicitly requested.

## 2. Language and Runtime

- Language: Python 3.12+
- Framework: FastAPI
- Data validation: Pydantic
- Database: PostgreSQL 17 (Docker for local development)
- Default local LLM provider: Ollama (`llama3:8b`)
- Async-first for I/O-bound operations

## 3. Project Structure

Recommended structure:

```text
app/
  api/
    v1/
      endpoints/
      schemas/
  core/
    config.py
    logging.py
  domain/
    models/
    services/
  infra/
    repositories/
    clients/
  workflows/
tests/
docs/
```

Rules:

- `api` handles HTTP concerns only.
- `domain/services` holds business logic.
- `infra` handles external systems (DB, LLM, news APIs, file storage).
- `workflows` orchestrates multi-step application flow.

## 4. Naming Conventions

- Files/modules: `snake_case.py`
- Classes: `PascalCase`
- Functions/variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- Endpoint paths: plural resource nouns where possible
- JSON fields: `snake_case`

Examples:

- `application_workspace_service.py`
- `ResumePolishRequest`
- `suggestion_rate`

## 5. Formatting and Linting

- Formatter: `black`
- Import sorting: `isort` (black profile)
- Linting: `ruff`
- Type checking: `mypy` (incremental strictness)

Baseline:

- Max line length: 88
- Use double quotes for strings unless single quote improves readability.
- Keep one logical responsibility per function.

## 6. Type Hints and Docstrings

- All public functions must include type hints.
- Prefer concrete types over `Any`.
- Use `TypedDict`/Pydantic models for structured payloads.
- Add docstrings to public modules, classes, and non-trivial functions.
- Keep docstrings short and practical (what, input, output).

## 7. FastAPI API Contract

- Prefix all v1 endpoints with `/api/v1`.
- Always define request and response schemas.
- Return structured error payloads with stable error codes.
- Use explicit status codes (`200`, `201`, `400`, `404`, `422`, `500`).
- Keep endpoints thin; delegate logic to services/workflows.

Response style:

- Success responses include `data`.
- Error responses include `error` object:
  - `code`
  - `message`
  - optional `details`

## 8. Workflow Contract (Critical)

- Flow is step-gated and user-triggered.
- No implicit generation of next-step artifacts.
- Every generated output must be tied to:
  - `application_id`
  - `step_name`
  - `version`
  - `created_at`

## 8.1 LLM Orchestration Contract

- Default implementation uses internal service/workflow orchestration plus a thin provider-agnostic client abstraction.
- Default local provider configuration:
  - `LLM_BACKEND=ollama`
  - `OLLAMA_BASE_URL=http://localhost:11434`
  - `OLLAMA_MODEL=llama3:8b`
  - `OLLAMA_TIMEOUT_SECONDS=60`
- LLM client construction uses process-local lazy singleton caching.
- In multi-worker deployments, each worker process owns its own singleton client instance (no cross-process sharing).
- Keep LLM framework dependencies optional; do not require LangChain for core MVP flows.
- If a framework is introduced, wrap it behind internal interfaces so API/domain layers stay framework-agnostic.
- Framework-driven automatic chaining is not allowed to bypass explicit user-triggered workflow gates.
- Prompt templates and model settings must be versioned and traceable for each generated artifact.

## 9. Logging and Observability

- Use structured logging (JSON preferred in production).
- Never log sensitive resume raw content unless redacted.
- Include correlation IDs in request logs.
- Support `X-Correlation-ID` request header and return `X-Correlation-ID` in responses.
- Log workflow transitions and external API calls with latency/status.
- Default log level is controlled by `LOG_LEVEL` (for example `INFO`, `DEBUG`).

## 10. Testing Standards

- Unit tests for domain services and workflow rules.
- API tests for endpoint contract and validation behavior.
- Add regression tests for bug fixes.
- Minimum expectation for PRs:
  - new logic includes tests
  - existing tests stay green

Suggested test naming:

- `test_<feature>_<expected_behavior>.py`

## 11. Git and Change Hygiene

- Small, focused commits.
- One concern per PR.
- Do not mix refactor + feature + formatting in one change unless necessary.
- Update docs when API or workflow behavior changes.

## 12. Documentation Contract

When adding or changing behavior, update:

- `docs/domain.md` for product/domain changes
- `docs/contract.md` for engineering rules changes
- API examples if request/response schema changed

## 13. Definition of Done

A task is done only if:

1. Code follows this contract.
2. Tests for changed behavior are added/updated and passing.
3. API/schema changes are documented.
4. No unintended automatic step-forward behavior is introduced.

## 14. Canonical Local Commands

Use root `Makefile` targets as canonical local workflow to reduce shell drift:

- `make setup`
- `make db-up`
- `make migrate`
- `make dev-backend`
- `make dev-frontend`
- `make test-backend`
- `make test-frontend`
- `make test`
