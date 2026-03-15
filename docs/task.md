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
  }
]
```
