# Frontend Project Introduction

## Goal

The frontend is a web application for job-application workflow orchestration. It lets users run each step explicitly (no auto-step), from JD analysis to resume polish, company intel, communication assets, and interview prep.

## Tech Stack

- Vite
- React
- TypeScript
- React Router
- TanStack Query
- Tailwind CSS v4
- Shadcn UI

## Scope (V1)

- Create/select workspace context from backend workspace APIs.
- Submit job descriptions and display structured analysis results.
- Trigger resume polish and optional PDF export.
- Trigger company signal collection and present source-backed summaries.
- Trigger cover letter/cold message generation on explicit user action.
- Trigger interview prep package generation.

## Architecture Notes

- App lives under `frontend/`.
- Use feature-oriented folders under `src/features/*` as UI grows.
- Keep API contracts aligned with `docs/endpoint.md`.
- Centralize HTTP and typed response handling in a shared API client layer.
- Keep presentation components and workflow action logic separated.

## Non-Goals (Current Stage)

- Authentication/account system.
- Automatic step progression.
- Tight coupling of UI with backend internals.
