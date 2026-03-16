# Endpoint Reference (Frontend)

Base URL prefix: `/api/v1`

## Conventions
- Success response shape: `{ "data": ... }`
- Error response shape: `{ "error": { "code", "message", "details" } }`
- Correlation header: send optional `X-Correlation-ID`; backend always returns `X-Correlation-ID`.
- Generated outputs include `generation_metadata`:
  - `prompt_key`
  - `prompt_version`
  - `model_id`
- Mutating generation endpoints support optional `Idempotency-Key` header.
  - Scope: `application_id` + endpoint path.
  - Same key + same effective payload returns the original generated artifact response.
  - Same key + different effective payload returns `409` with `idempotency_key_conflict`.
  - Key TTL is controlled by `IDEMPOTENCY_KEY_TTL_SECONDS`.

## Health
- `GET /health`
- Purpose: service liveness check.
- Response: `{ "status": "ok" }`

## Application Workspace
- `POST /applications`
- Body: `{ "target_role": string, "company_name": string }`
- Response: workspace object (`application_id`, workflow state, etc.)

- `GET /applications/{application_id}`
- Purpose: read full workspace snapshot.

- `GET /applications/{application_id}/workflow-state`
- Purpose: read all step statuses.

## Resume + JD
- `POST /applications/{application_id}/resume/upload`
- Content-Type: `multipart/form-data`
- Body:
  - `file`: resume file (`.pdf` or `.docx`)
- Purpose: upload resume file and persist file metadata under workspace.
- Response: updated workspace (`resume.source = "upload"`, `file_name`, `mime_type`, `file_size_bytes`, extracted `raw_text`).

- `POST /applications/{application_id}/resume/select`
- Body:
  - upload: `{ "source": "upload", "raw_text"?: string, "file_name"?: string }`
  - pre-stored: `{ "source": "pre_stored", "resume_id": string }`

- `POST /applications/{application_id}/job-descriptions/analyze`
- Body: `{ "jd_text": string }`
- Returns structured JD analysis (`salary`, `location`, requirements with priority, `suggestion_rate`, etc.) plus `analysis.generation_metadata`.

- `POST /applications/{application_id}/resumes/polish`
- Purpose: explicit trigger for gap analysis + improvement points.
- Response includes:
  - `profile_gaps[]`
  - `improvement_points[]`
  - `rewrite_mappings[]` with `source_bullet`, `rewritten_bullet`, `why_this_change`, `jd_requirement_linked`
  - `generation_metadata`

- `POST /applications/{application_id}/resumes/export-pdf`
- Purpose: explicit trigger to export polished resume.
- Response includes `content_base64`, `file_name`, `mime_type` with formatted sections for polish summary (`Profile Gaps`, `Improvement Points`).

## Company Signals
- `POST /applications/{application_id}/company-intel/fetch`
- Purpose: explicit trigger for company signals.
- Returns `relevance_note` + `signals[]` (`title`, `summary`, `source_url`, `published_at`) plus `intel.generation_metadata`.
- Backend flow: Tavily web search (when configured) -> LLM synthesis -> structured intel payload.
- Fallback: if Tavily/LLM fails, deterministic fallback still returns valid `signals[]`.

## Communication Assets
- `POST /applications/{application_id}/artifacts/cover-letter/generate`
- Purpose: explicit trigger for cover letter draft.
- Supports optional `Idempotency-Key` header.

- `POST /applications/{application_id}/artifacts/cold-message/generate`
- Purpose: explicit trigger for cold message draft.
- Supports optional `Idempotency-Key` header.

Both return generated `artifact` data (`artifact_id`, `artifact_type`, `content`, `version`, `created_at`).
Artifact payload includes `generation_metadata`.

## Interview Prep
- `POST /applications/{application_id}/interview-prep/generate`
- Purpose: explicit trigger for interview prep package.
- Supports optional `Idempotency-Key` header.
- Returns:
  - `interview_prep` (`classic_questions`, `role_specific_questions`, `star_story_prompts`, `questions_for_interviewer`, `prep_notes`, `generation_metadata`)
  - generated `artifact` (`artifact_type = "interview_prep"`, includes `generation_metadata`)

## Common Error Codes
- `workspace_not_found`
- `resume_not_selected`
- `jd_analysis_required`
- `resume_polish_required`
- `invalid_workspace_state` (state mismatch)
- `resume_file_missing`
- `unsupported_resume_type`
- `resume_file_too_large`
- `resume_file_empty`
- `resume_extraction_failed`
- `resume_extraction_empty_text`
- `resume_extraction_dependency_missing`
- `prompt_template_not_found` (registry key/version missing)
- `invalid_prompt_template` (prompt file missing required sections)
- `idempotency_key_conflict` (`409`, same key used with different effective payload)
