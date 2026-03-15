# Engineering Contract (Frontend Consistency)

This document defines coding and delivery rules for the frontend application under `frontend/`.

## 1. Core Principles

- Keep workflow behavior explicit and user-triggered.
- Prefer predictable UI state over hidden side effects.
- Separate presentation, state orchestration, and API access.
- Keep components reusable and small.
- Optimize for readability and maintainability.

## 2. Language and Runtime

- Language: TypeScript
- Framework: React 19 + Vite
- UI: Tailwind CSS v4 + Shadcn UI
- Package manager: npm

## 3. Project Structure

Recommended structure:

```text
frontend/
  src/
    app/
    components/
      ui/
    features/
      <feature>/
    lib/
      api/
      utils/
    hooks/
    pages/
  docs/
```

Rules:

- `features/` owns feature-specific UI + logic.
- `components/ui/` contains shared low-level UI primitives.
- `lib/api/` contains typed API clients only.
- Do not call backend directly from random UI components.

## 4. Naming Conventions

- Files: `kebab-case.ts(x)` for components/pages; `snake_case` is not required in frontend.
- React components: `PascalCase`
- Variables/functions: `camelCase`
- Constants: `UPPER_SNAKE_CASE`
- CSS utility composition should use `cn(...)` from `src/lib/utils.ts`.

## 5. Formatting and Linting

- Formatter/lint baseline: ESLint + TypeScript strict mode.
- Keep line length readable (target <= 100 chars).
- Avoid unused exports and dead branches.
- Prefer explicit types for API payloads and complex props.

## 6. UI and UX Contract

- Respect backend explicit-step workflow; never auto-trigger next workflow step.
- Show clear loading, success, and error states per action.
- Keep forms validated and actionable.
- Ensure responsive behavior for desktop and mobile.
- Preserve accessibility basics: labels, semantic structure, keyboard focus.

## 7. API Contract Usage

- Use backend endpoints documented in root `docs/endpoint.md`.
- Keep request/response types centralized.
- Handle standard backend error schema (`error.code`, `error.message`, `error.details`).
- Forward and surface `X-Correlation-ID` for debugging when relevant.

## 8. Testing Standards

- Add tests for new frontend logic and critical UI flows.
- Minimum required checks per task:
  - `npm run build`
  - `npm run lint` (when lint config supports current code)
- Add targeted unit/component tests as features grow.

## 9. Documentation Contract

When behavior changes, update:

- `frontend/docs/frontend.md` for scope/architecture shifts
- `frontend/docs/contract.md` for engineering rule changes
- `frontend/docs/task.md` for roadmap/progress updates
- root `docs/endpoint.md` when frontend-driven API contract changes are introduced

## 10. Definition of Done

A frontend task is done only if:

1. Implementation follows this contract.
2. Required checks/tests were run and recorded.
3. Related documentation is updated.
4. No unintended auto-step behavior is introduced.
