# Frontend Project Introduction

## Goal

The frontend is a web application for job-application workflow orchestration.  
All workflow actions are explicit (no auto-step), and the UI enforces prerequisite gates before users can run downstream actions.

## Tech Stack

- Vite
- React
- TypeScript
- React Router
- TanStack Query
- Tailwind CSS v4
- Shadcn UI

## Scope (V1)

- Route-based flow:
  - `/` index page
  - `/workspace` choose/create/load workspace
  - `/resume` drag/drop file upload (PDF/DOCX), extracted-text preview/edit, and pre-stored resume selection
  - `/analysis` tabbed execution page
- Analysis tabs:
  - JD analysis
  - Resume polish + optional PDF export
  - Company signals
  - Communication assets
  - Interview prep package
- Tab-level workflow state indicators (pending/in-progress/done/blocked) and compact overall progress bar.
- UI-level workflow gate messaging and disabled controls for blocked actions.
- Request-level toast notifications for mutation outcomes.
- Reusable error boundary and loading skeleton patterns.

## Architecture Notes

- App lives under `frontend/`.
- Use feature-oriented folders under `src/features/*` as UI grows.
- Keep API contracts aligned with `docs/endpoint.md`.
- Centralize HTTP and typed response handling in a shared API client layer.
- Keep presentation components and workflow action logic separated.
- Persist active `application_id` in a shared workspace session context.
- Use route-level lazy loading via `React.lazy` + `Suspense`.

## Local Commands

- `make setup` to install backend/frontend dependencies.
- `make dev-frontend` to run Vite dev server.
- `make test-frontend` to run frontend lint + build checks.

## Non-Goals (Current Stage)

- Authentication/account system.
- Automatic step progression.
- Tight coupling of UI with backend internals.
