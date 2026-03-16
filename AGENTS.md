# Repository Guidelines

## Project Structure & Module Organization
The current repository layout is minimal and backend-first:

- `main.py`: FastAPI entrypoint.
- `test_main.http`: quick manual API request checks.
- `docs/`: product and engineering references:
  - `domain.md` (product scope and workflow),
  - `contract.md` (coding standards),
  - `guidance.md` (task execution rules),
  - `task.md` (ordered delivery plan),
  - `dairy.md` (change/failure log).

Please read files in `docs/` for more details.

As the implementation grows, prefer:

- `app/api/v1/endpoints/` for HTTP routes
- `app/domain/services/` for business logic
- `app/infra/` for external integrations
- `tests/` for automated test suites

## Build, Test, and Development Commands

- `make setup`: install backend/frontend dependencies in a consistent way.
- `make db-up` / `make db-down`: start/stop local PostgreSQL 17.
- `make migrate`: run Alembic migrations to latest schema.
- `make dev-backend`: run backend at `http://127.0.0.1:8001`.
- `make dev-frontend`: run frontend Vite dev server.
- `make test-backend`: run backend automated tests.
- `make test-frontend`: run frontend lint + build checks.
- `make test`: run backend + frontend checks.
- `python -m venv .venv && source .venv/bin/activate`: create and activate local environment.
- `pip install -r requirements.txt` (when present): install dependencies.
- `docker compose up -d postgres`: start local PostgreSQL 17 service.
- `docker compose down`: stop local PostgreSQL service.
- `ollama pull llama3:8b`: download the local model used by backend generation.
- `ollama serve`: start Ollama local API server (`http://localhost:11434`).
- `uvicorn main:app --reload`: run local API server.
- `pytest -q`: run automated tests.

If tooling is added per `docs/contract.md`, also run:

- `ruff check .`
- `black .`
- `isort .`

## Coding Style & Naming Conventions

- Python 3.12+, 4-space indentation, type hints on public functions.
- Naming: modules/functions/variables `snake_case`, classes `PascalCase`, constants `UPPER_SNAKE_CASE`.
- Keep API endpoints under `/api/v1/...`.
- Keep handlers thin; move logic into services/workflows.
- Never auto-run downstream workflow steps without explicit user trigger.

## Testing Guidelines

- Framework: `pytest`.
- Test every task/change; do not mark work complete without test execution.
- Test files: `tests/test_<feature>_<behavior>.py`.
- Add regression tests for bug fixes.
- Validate both success and failure paths (e.g., invalid payloads, missing workspace).

## Commit & Pull Request Guidelines

- Current history uses concise imperative subjects (example: `Add initial project structure...`).
- Follow: `<Verb> <scope> <what changed>`.
- Keep commits focused (single concern per commit).
- PRs should include:
  - summary of behavior changes,
  - test evidence (commands + results),
  - docs update when contracts/API/workflows change.

## Security & Configuration Notes

- V1 is account-less; protect workspace access via opaque IDs/tokens.
- Do not log raw sensitive resume content.
- Keep secrets in environment variables; never commit credentials.
