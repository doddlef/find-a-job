```json
[
  {
    "index": 1,
    "title": "Initialize Backend Skeleton",
    "instruction": "Create FastAPI app structure, app entrypoint, v1 router mount, base settings, and health endpoint.",
    "progress": "done",
    "test_requirement": "Run basic app startup test and health endpoint test.",
    "deliverables": [
      "App package structure",
      "FastAPI bootstrap",
      "GET /api/v1/health endpoint"
    ]
  },
  {
    "index": 2,
    "title": "Define Domain Models and Schemas",
    "instruction": "Create Pydantic schemas and internal models for ApplicationWorkspace, Resume, JobDescriptionAnalysis, WorkflowStepState, CompanyIntel, and GeneratedArtifact.",
    "progress": "done",
    "test_requirement": "Run schema validation tests for valid/invalid payloads.",
    "deliverables": [
      "Request/response schemas",
      "Enum/status definitions",
      "Shared error schema"
    ]
  },
  {
    "index": 3,
    "title": "Implement Workspace Lifecycle APIs",
    "instruction": "Implement APIs to create/read application workspace and read workflow state in account-less mode.",
    "progress": "done",
    "test_requirement": "Run API tests for create workspace, get workspace, get workflow state.",
    "deliverables": [
      "POST /api/v1/applications",
      "GET /api/v1/applications/{id}",
      "GET /api/v1/applications/{id}/workflow-state"
    ]
  },
  {
    "index": 4,
    "title": "Implement Resume Source Selection",
    "instruction": "Add endpoint/service for selecting resume source (upload or pre-stored) and persist selection under workspace.",
    "progress": "done",
    "test_requirement": "Run API and service tests for both source types and invalid source handling.",
    "deliverables": [
      "POST /api/v1/applications/{id}/resume/select",
      "Resume source state persistence"
    ]
  },
  {
    "index": 5,
    "title": "Implement JD Analysis Step",
    "instruction": "Implement explicit trigger for JD analysis and return structured key points: salary, requirement, location, priorities, and suggestion rate.",
    "progress": "done",
    "test_requirement": "Run tests verifying response schema and required output fields.",
    "deliverables": [
      "POST /api/v1/applications/{id}/job-descriptions/analyze",
      "Priority matrix output",
      "Suggestion rate output"
    ]
  },
  {
    "index": 6,
    "title": "Implement Resume Polish Step",
    "instruction": "Implement explicit trigger for profile gap detection and point-form resume improvements. Keep PDF generation as separate optional endpoint.",
    "progress": "done",
    "test_requirement": "Run tests for polish output and optional PDF export path.",
    "deliverables": [
      "POST /api/v1/applications/{id}/resumes/polish",
      "POST /api/v1/applications/{id}/resumes/export-pdf",
      "Gap + improvement payload"
    ]
  },
  {
    "index": 7,
    "title": "Implement Company Signals Step",
    "instruction": "Implement explicit trigger to gather and summarize company signals with timestamped sources and relevance notes.",
    "progress": "done",
    "test_requirement": "Run tests for source/timestamp presence and relevance summary fields.",
    "deliverables": [
      "POST /api/v1/applications/{id}/company-intel/fetch",
      "Company signal summary payload"
    ]
  },
  {
    "index": 8,
    "title": "Implement Communication Asset Generation",
    "instruction": "Implement explicit user-triggered generation for cover letter and cold message; do not auto-generate.",
    "progress": "done",
    "test_requirement": "Run tests verifying generation only occurs on explicit API call.",
    "deliverables": [
      "POST /api/v1/applications/{id}/artifacts/cover-letter/generate",
      "POST /api/v1/applications/{id}/artifacts/cold-message/generate"
    ]
  },
  {
    "index": 9,
    "title": "Implement Interview Prep Package",
    "instruction": "Implement explicit trigger to generate interview prep package including classic questions such as 'Why this company?' and role-tailored questions.",
    "progress": "done",
    "test_requirement": "Run tests for classic-question inclusion and package schema validation.",
    "deliverables": [
      "POST /api/v1/applications/{id}/interview-prep/generate",
      "Interview prep package schema"
    ]
  },
  {
    "index": 10,
    "title": "Enforce Workflow Gate and No Auto-Step",
    "instruction": "Implement workflow state machine checks to block implicit next-step execution across all services/endpoints.",
    "progress": "done",
    "test_requirement": "Run integration tests proving downstream artifacts are not generated without explicit user trigger.",
    "deliverables": [
      "Workflow gate validator",
      "Step transition checks",
      "No-auto-step integration tests"
    ]
  },
  {
    "index": 11,
    "title": "Operational Hardening",
    "instruction": "Add logging, error handling, and observability standards from contract.md; ensure stable error format and correlation IDs.",
    "progress": "done",
    "test_requirement": "Run tests for error schema and key logging hooks.",
    "deliverables": [
      "Structured error responses",
      "Request correlation ID support",
      "Workflow transition logs"
    ]
  },
  {
    "index": 12,
    "title": "Final Verification and Documentation Sync",
    "instruction": "Run full test suite, verify API contracts, and synchronize docs/domain.md, docs/contract.md, docs/guidance.md, docs/task.md.",
    "progress": "done",
    "test_requirement": "Run full test command and confirm all tests pass.",
    "deliverables": [
      "Passing test report",
      "Docs synchronized with implementation"
    ]
  },
  {
    "index": 13,
    "title": "Integrate Ollama LLM Client",
    "instruction": "Introduce an Ollama-backed provider-agnostic LLM client and wire JD/resume generation paths to use it with safe fallback behavior.",
    "progress": "done",
    "test_requirement": "Run tests for LLM JSON parsing plus service fallback behavior, then full suite.",
    "deliverables": [
      "OllamaLLMClient implementation",
      "Configurable env-based LLM settings",
      "Service integration with fallback",
      "Updated docs and env example"
    ]
  },
  {
    "index": 14,
    "title": "Initialize Frontend Application",
    "instruction": "Create a Vite + React + TypeScript frontend under `frontend`, integrate Tailwind CSS v4 and Shadcn UI baseline, and add frontend project documentation.",
    "progress": "done",
    "test_requirement": "Run frontend build to verify scaffold and toolchain integration.",
    "deliverables": [
      "frontend/docs/frontend.md",
      "Vite React TypeScript app scaffold in frontend/",
      "Tailwind CSS v4 integration",
      "Shadcn UI baseline setup"
    ]
  },
  {
    "index": 15,
    "title": "Implement Resume File Upload API (PDF/DOCX)",
    "instruction": "Add multipart upload endpoint so user can upload resume files directly. Support PDF and DOCX, validate file type/size, and persist file metadata in workspace.",
    "progress": "done",
    "test_requirement": "Run API tests for successful PDF/DOCX upload, unsupported file type rejection, and file-size validation.",
    "deliverables": [
      "POST /api/v1/applications/{id}/resume/upload",
      "Upload validation rules (type/size)",
      "Workspace resume file metadata persistence"
    ]
  },
  {
    "index": 16,
    "title": "Implement Resume Text Extraction Pipeline",
    "instruction": "Build server-side extraction for uploaded resumes. Use PDF parser with fallback strategy and DOCX parser, then persist extracted text for downstream model steps.",
    "progress": "done",
    "test_requirement": "Run unit tests covering PDF extraction, DOCX extraction, empty-text fallback behavior, and extraction failure handling.",
    "deliverables": [
      "Resume extraction service",
      "PDF extraction primary + fallback path",
      "DOCX extraction path",
      "Extracted text saved into workspace resume model"
    ]
  },
  {
    "index": 17,
    "title": "Wire Upload-Based Resume Flow Into Existing Steps",
    "instruction": "Update resume selection and downstream services so JD/polish/communication/interview steps consume extracted upload text without manual paste.",
    "progress": "done",
    "test_requirement": "Run integration tests proving uploaded resume text is used by polish and generation steps end-to-end.",
    "deliverables": [
      "Upload flow integrated with workflow gate transitions",
      "Backward compatibility with existing resume/select endpoint",
      "End-to-end upload-to-analysis coverage"
    ]
  },
  {
    "index": 18,
    "title": "Upgrade Polished Resume PDF Generation",
    "instruction": "Replace placeholder PDF payload generation with formatted PDF rendering from polish output and include stable file naming/metadata.",
    "progress": "done",
    "test_requirement": "Run tests validating exported content is a valid PDF payload and contains expected sections from polish output.",
    "deliverables": [
      "Improved resume PDF renderer",
      "Formatted sections for gaps and improvements",
      "Validated export response contract"
    ]
  },
  {
    "index": 19,
    "title": "Build Frontend Resume Upload Experience",
    "instruction": "Add file upload UI (PDF/DOCX) with drag-and-drop or picker, validation feedback, upload progress, and extracted-text preview/edit support.",
    "progress": "done",
    "test_requirement": "Run frontend build/lint and component/integration checks for upload success, validation errors, and extracted text preview.",
    "deliverables": [
      "Resume upload component in workflow",
      "Client-side type/size validation UX",
      "Extracted text preview and optional edit before save"
    ]
  },
  {
    "index": 20,
    "title": "Embed Step State Into Analysis Tabs",
    "instruction": "Refactor analysis tab headers to show per-step state icons/badges (pending/in_progress/done/blocked) and remove dependence on separate workflow state table.",
    "progress": "done",
    "test_requirement": "Run frontend build/lint and verify tab-state rendering against workflow transitions and gated states.",
    "deliverables": [
      "Tab state icon/badge mapping",
      "Inline status indicators for each analysis step",
      "Optional compact overall progress indicator"
    ]
  },
  {
    "index": 21,
    "title": "Phase Verification and Documentation Sync",
    "instruction": "Run full backend/frontend verification for upload-to-prep flow and sync docs/endpoint.md and frontend/docs with new upload endpoints and UX behavior.",
    "progress": "done",
    "test_requirement": "Run full backend test suite plus frontend build/lint and manual E2E smoke from upload to interview prep.",
    "deliverables": [
      "Verified upload-to-analysis E2E flow",
      "Updated endpoint documentation",
      "Updated frontend docs for tab-state and upload UX"
    ]
  },
  {
    "index": 22,
    "title": "Add Database Migration Framework",
    "instruction": "Introduce Alembic migrations for PostgreSQL schema management and replace repository-side runtime schema creation. App startup must not execute CREATE TABLE side effects.",
    "progress": "done",
    "test_requirement": "Run `alembic upgrade head`, run API smoke tests on migrated schema, run `alembic downgrade -1` then `alembic upgrade head` to verify reversible migration path.",
    "deliverables": [
      "Alembic setup and initial migration",
      "Removal of runtime schema creation from repository initialization",
      "Startup path without CREATE TABLE side effects",
      "Migration runbook in docs with upgrade/downgrade commands"
    ]
  },
  {
    "index": 23,
    "title": "Add Prompt and Model Version Registry",
    "instruction": "Version and centralize prompts and model settings per workflow step using external prompt files (for example `app/prompts/<step>/<version>.md`). Implement a registry that resolves `(prompt_key, prompt_version)` and persist/return `prompt_key`, `prompt_version`, and `model_id` on generated outputs.",
    "progress": "done",
    "test_requirement": "Run tests validating external prompt file loading by key/version, generated artifact storage and API responses include `prompt_key`, `prompt_version`, and `model_id`, and unknown prompt key/version returns stable errors.",
    "deliverables": [
      "Prompt files under `app/prompts/<step>/<version>.md` with versioned content",
      "Prompt registry module with step-keyed prompt versions",
      "Per-step config keys",
      "Artifact and domain schema updates for prompt and model traceability"
    ]
  },
  {
    "index": 24,
    "title": "Implement Idempotency Keys for Mutating APIs",
    "instruction": "Support `Idempotency-Key` on POST generation endpoints to prevent duplicate artifacts on retries and timeouts. Scope keys by endpoint and application_id.",
    "progress": "done",
    "test_requirement": "Run API tests for same key + same payload (same response/version), same key + different payload (`409` conflict), and key expiration behavior.",
    "deliverables": [
      "Idempotency request handling with `Idempotency-Key` header",
      "Persistence for idempotency records",
      "Defined TTL policy for idempotency records",
      "Coverage for cover-letter, cold-message, and interview-prep endpoints"
    ]
  },
  {
    "index": 25,
    "title": "Standardize Local Dev Commands and Environment",
    "instruction": "Add consistent local developer commands and environment bootstrapping to reduce test/runtime drift across shells and virtual environments.",
    "progress": "pending",
    "test_requirement": "Run standardized setup/test commands from a clean shell and verify backend tests and frontend lint/build succeed using documented workflow.",
    "deliverables": [
      "One-command setup and test entrypoints (for example Makefile targets)",
      "Documented required virtual environment activation and dependency install flow",
      "Updated docs with canonical backend/frontend run and test commands"
    ]
  },
  {
    "index": 26,
    "title": "Integrate Tavily Web Search for Company Intel",
    "instruction": "Add a Tavily-backed web search client and integrate it into company-intel fetch flow so company signals are grounded in real web results with source links and timestamps. Keep explicit trigger behavior and fallback path when search fails.",
    "progress": "pending",
    "test_requirement": "Run tests for successful Tavily search integration, LLM synthesis from search results, source_url/published_at presence, and fallback behavior when Tavily is unavailable or returns invalid data.",
    "deliverables": [
      "Provider-agnostic web search client interface under app/infra/clients",
      "Tavily client implementation with env-based API key and timeout settings",
      "CompanyIntelService flow updated: Tavily search -> LLM synthesis -> structured CompanyIntel payload",
      "Config and .env.example updates for Tavily settings",
      "Unit/integration tests for normal, partial, and failure scenarios"
    ]
  },
  {
    "index": 27,
    "title": "Optimize LLM Client Lifecycle and Reuse",
    "instruction": "Refactor LLM client construction to avoid duplicate provider clients and per-request HTTP client creation. Implement process-local lazy singleton behavior for `build_llm_client` and persistent HTTP connection reuse inside `OllamaLLMClient`.",
    "progress": "pending",
    "test_requirement": "Run tests verifying repeated `build_llm_client` calls return the same instance per process, `OllamaLLMClient` reuses one HTTP client across calls, and FastAPI shutdown cleanly closes client resources.",
    "deliverables": [
      "Cached/lazy `build_llm_client` implementation",
      "Persistent `httpx.Client` lifecycle in `OllamaLLMClient`",
      "Client close hook integrated with FastAPI app shutdown/lifespan",
      "Unit tests for singleton and connection reuse behavior",
      "Docs update describing process-local singleton scope in multi-worker deployments"
    ]
  },
  {
    "index": 28,
    "title": "Add Bullet-Level Resume Rewrite Suggestions",
    "instruction": "Upgrade resume polish output from high-level guidance to edit-level rewrites. For each selected resume bullet, return structured original-to-rewritten mapping aligned to JD requirements and measurable impact language.",
    "progress": "pending",
    "test_requirement": "Run tests validating polish response includes at least one rewrite mapping with `source_bullet`, `rewritten_bullet`, `why_this_change`, and `jd_requirement_linked`, plus fallback behavior when source bullets are insufficient.",
    "deliverables": [
      "Resume polish schema updates for bullet rewrite mappings",
      "Service logic to generate before/after bullet rewrites",
      "Requirement linkage from each rewrite to JD priority items",
      "API response examples and docs updates",
      "Regression tests for rewrite quality structure and validation"
    ]
  }
]
```
