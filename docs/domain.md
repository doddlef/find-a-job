# Domain: AI Job Application Copilot (Backend)

## 1. Project Introduction

This project is a FastAPI-based backend for a job-application copilot.  
The goal is to help users tailor applications to specific jobs with clear, controllable steps: JD analysis, resume polishing, company signal collection, communication asset generation, and interview preparation.

V1 is intentionally account-less: no sign-in requirement and no account management features.

Core user value:

- Analyze a job description and extract structured hiring signals.
- Evaluate fit and provide a job suggestion rate with rationale.
- Identify profile gaps and propose resume improvements.
- Collect company signals for targeted preparation.
- Generate communication assets only when user requests them.
- Generate interview prep package with classic and role-specific questions.

## 2. Product Vision

Build a workflow-oriented assistant where each application has a user-controlled lifecycle.

### V1 End-to-End Flow

0. Resume source selection:
   - User uploads a resume, or
   - User chooses a pre-stored resume.
1. User pastes job description.
2. System analyzes JD and returns key points, including:
   - salary (if available),
   - requirements,
   - location,
   - other extracted role signals,
   - requirement priority,
   - suggestion rate (fit recommendation score with explanation).
3. User chooses "Polish Resume".
   - System identifies profile gaps.
   - System proposes resume improvements as point-by-point suggestions.
   - User can choose whether to generate a PDF version.
4. System gathers company signals.
5. User requests communication assets.
   - Cover letter, cold message, and optional variants.
6. System provides interview prep package.
   - Includes classic questions (for example: "Why this company?")
   - Includes role- and company-tailored preparation prompts.

### Workflow Control Rule (Critical)

The backend must avoid automatic step-forward behavior.  
No downstream artifact should be generated unless the user explicitly triggers that action.  
Example: do not generate a cover letter automatically after resume polishing.

## 3. Primary Users

- Early-career candidates needing structure and speed.
- Mid/senior professionals applying selectively and optimizing fit.
- Career switchers who need gap analysis and narrative support.

## 4. Domain Capabilities

### 4.1 Job Description Analysis

Inputs:

- Raw JD text (v1 required), optional URL in future.

Outputs:

- Structured key points:
  - salary range (if detectable),
  - requirements,
  - location,
  - seniority,
  - responsibilities,
  - domain/stack keywords.
- Prioritized requirement matrix (`must-have`, `important`, `nice-to-have`).
- Suggestion rate (job-fit recommendation score + concise explanation).
- Missing-info checklist (ambiguities, unavailable data).

### 4.2 Resume Fit and Polishing

Inputs:

- Current resume content + structured profile data.
- JD analysis output.

Outputs:

- Match score with explainable factors aligned with JD priorities.
- Gap analysis (missing skill/evidence/metrics).
- Bullet-level rewrite suggestions aligned to JD language.
- Section-level recommendations (summary, experience, projects, skills).
- Optional export-ready resume rendering (PDF) only when requested.

### 4.3 Company News Intelligence

Inputs:

- Company name, website, optional ticker.

Outputs:

- Recent relevant updates (product, funding, leadership, market moves, hiring signals).
- Structured summary with source links and timestamps.
- “Application relevance” notes (why this matters for this role).

### 4.4 Application Content Generation

Outputs:

- Role-specific cover letter draft.
- Cold outreach message variants (LinkedIn/email short-form).
- Optional follow-up message templates.

Behavior rule:

- Generate assets only on explicit user action.

### 4.5 Interview Preparation

Outputs:

- Likely interview question sets (behavioral + role-specific).
- Classic interview questions (for example: "Why this company?", "Tell me about yourself").
- Suggested STAR story mapping from resume history.
- 30/60/90 day plan draft.
- Company/role-tailored questions candidate should ask interviewer.

## 5. Backend Scope (FastAPI)

### 5.1 API Layer

- REST endpoints for all major workflows.
- Request validation with Pydantic models.
- Versioned APIs (`/api/v1/...`) for compatibility.

### 5.2 Orchestration Layer

- Step-gated workflow services:
  - each step has explicit trigger endpoint,
  - each step reads prior step outputs from the application workspace,
  - no implicit execution of future steps.
- Async tasks for long-running operations (news fetch, multi-pass generation) while preserving explicit trigger semantics.

### 5.3 Data Layer

Suggested core entities:

- `Resume`
- `JobPosting`
- `ApplicationProject` (application workspace)
- `WorkflowStepState` (tracks user-triggered progression)
- `FitAnalysis`
- `CompanyIntel`
- `GeneratedArtifact` (cover letter, messages, interview packs)

Persistence baseline:

- Use PostgreSQL 17 as the primary datastore.
- In early iterations, workspace payload can be stored as JSONB with explicit versioning.

### 5.4 External Integrations

- LLM provider(s) for analysis/generation.
- Optional web/news providers for company intelligence.
- Optional ATS/job-board ingestion connectors.

LLM integration strategy for MVP:

- Start with a provider-agnostic internal client abstraction (for example: `LLMClient`) under `app/infra/clients/`.
- Use Ollama as the default local runtime in v1 (`llama3:8b` via `OLLAMA_MODEL`).
- Keep orchestration explicit in project workflows/services; avoid framework-driven hidden chaining.
- Do not adopt LangChain as a default dependency in MVP.
- Consider LangGraph only when workflow complexity requires branching graphs, durable execution, or human-in-the-loop checkpoints that are hard to maintain with explicit service code.

### 5.5 Security and Governance

- Account-less access model in v1 (no authentication dependency).
- Workspace-level access via opaque workspace IDs (and optional edit tokens).
- PII-aware logging policy.
- Audit trail for generated outputs and source references.
- Rate limits and retry/circuit-breaker policies for external APIs.

## 6. Suggested First Version (MVP)

MVP features:

1. Select resume source (upload or pre-stored).
2. Paste and analyze JD with priority + suggestion rate output.
3. Trigger resume polishing with profile-gap suggestions.
4. Optional PDF generation for polished resume.
5. Trigger company signal collection.
6. Trigger communication asset generation.
7. Trigger interview prep package generation with classic questions.

MVP non-goals:

- Authentication/account system.
- Full resume editor UI logic in backend.
- Deep social graph automation.
- Highly customized multi-industry prompt packs.

## 7. Initial API Ideas

- `POST /api/v1/applications`
- `POST /api/v1/applications/{id}/resume/select`
- `POST /api/v1/applications/{id}/job-descriptions/analyze`
- `POST /api/v1/applications/{id}/resumes/polish`
- `POST /api/v1/applications/{id}/resumes/export-pdf`
- `POST /api/v1/applications/{id}/company-intel/fetch`
- `POST /api/v1/applications/{id}/artifacts/cover-letter/generate`
- `POST /api/v1/applications/{id}/artifacts/cold-message/generate`
- `POST /api/v1/applications/{id}/interview-prep/generate`
- `GET /api/v1/applications/{id}/workflow-state`
- `GET /api/v1/applications/{id}`

## 8. Quality Principles

- Explainability over black-box scoring.
- Deterministic structure in outputs (JSON schemas where possible).
- Source traceability for company/news summaries.
- Human-editable drafts: optimize for strong first draft, not final output lock-in.
- Incremental extensibility (new providers/models should be swappable).
- Explicit user control between steps; no hidden automation.

## 9. My Idea: “Application Workspace” as the Core Unit

Treat each target role as an `Application Workspace` that stores:

- JD analysis
- Resume fit snapshots
- Company context snapshots
- Generated assets
- Interview prep versions
- Current workflow step state and user-trigger history

Why this model:

- Keeps all context in one place.
- Makes regeneration and iteration easy.
- Enables timeline/versioning and future analytics (“what improved interview conversion?”).

This domain model gives a clear path from MVP to advanced features (collaboration, coaching memory, personalization over time).
