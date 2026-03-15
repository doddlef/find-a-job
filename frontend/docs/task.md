```json
[
  {
    "index": 1,
    "title": "Initialize Frontend Foundation",
    "instruction": "Scaffold Vite + React + TypeScript app under frontend/, integrate Tailwind CSS v4 and Shadcn UI baseline setup.",
    "progress": "done",
    "test_requirement": "Run frontend build to validate scaffold and toolchain integration.",
    "deliverables": [
      "frontend/docs/frontend.md",
      "frontend app scaffold",
      "Tailwind CSS v4 baseline",
      "Shadcn UI baseline"
    ]
  },
  {
    "index": 2,
    "title": "Set Up Frontend API Client Layer",
    "instruction": "Implement typed HTTP client, shared request/response models, and backend error mapping based on docs/endpoint.md.",
    "progress": "done",
    "test_requirement": "Run build/lint; add tests for error mapping and response parsing.",
    "deliverables": [
      "Typed API client",
      "Error handling utility",
      "Shared DTO definitions"
    ]
  },
  {
    "index": 3,
    "title": "Build Workspace Bootstrap Flow",
    "instruction": "Implement UI flow for create workspace and load workspace state.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test create and load workflow success/failure states.",
    "deliverables": [
      "Workspace creation form",
      "Workspace retrieval state",
      "Workflow state display"
    ]
  },
  {
    "index": 4,
    "title": "Build Resume Source Selection UI",
    "instruction": "Add upload/pre-stored resume selection UI and connect to resume-select endpoint.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test both source flows and invalid input handling.",
    "deliverables": [
      "Resume source selector",
      "Upload + pre-stored flows",
      "Validation messages"
    ]
  },
  {
    "index": 5,
    "title": "Build Job Description Analysis UI",
    "instruction": "Implement JD input and structured analysis result panel including salary, requirements, location, priority, and suggestion rate.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test response rendering and empty/error states.",
    "deliverables": [
      "JD input module",
      "Analysis result cards",
      "Priority and fit display"
    ]
  },
  {
    "index": 6,
    "title": "Build Resume Polish and PDF UI",
    "instruction": "Implement explicit trigger for resume polish and optional explicit trigger for PDF export.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test no-auto-step behavior and export action.",
    "deliverables": [
      "Gap analysis renderer",
      "Improvement points renderer",
      "PDF export action"
    ]
  },
  {
    "index": 7,
    "title": "Build Company Signals UI",
    "instruction": "Implement explicit company-intel fetch UI and source-backed signal list.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test source metadata rendering and failure states.",
    "deliverables": [
      "Fetch action and loading state",
      "Signals list",
      "Relevance note display"
    ]
  },
  {
    "index": 8,
    "title": "Build Communication Assets UI",
    "instruction": "Implement explicit generation actions for cover letter and cold message with artifact version display.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test explicit-trigger behavior and output rendering.",
    "deliverables": [
      "Cover letter generation UI",
      "Cold message generation UI",
      "Artifact version metadata"
    ]
  },
  {
    "index": 9,
    "title": "Build Interview Prep UI",
    "instruction": "Implement explicit interview prep generation UI and package viewer for classic and role-specific questions.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test package section rendering and empty/error states.",
    "deliverables": [
      "Interview prep trigger",
      "Prep package viewer",
      "Question category sections"
    ]
  },
  {
    "index": 10,
    "title": "Enforce Frontend Workflow Gate UX",
    "instruction": "Enforce UI-level step gating so downstream actions remain disabled until prerequisite step completion.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test gate behavior across full flow.",
    "deliverables": [
      "Step gate state logic",
      "Guarded action controls",
      "Gate explanation messages"
    ]
  },
  {
    "index": 11,
    "title": "Frontend Quality Hardening",
    "instruction": "Add reusable error boundary, request-level notifications, and loading skeleton patterns.",
    "progress": "pending",
    "test_requirement": "Run build/lint; test fallback and notification behavior.",
    "deliverables": [
      "Error boundary",
      "Global status patterns",
      "Shared loading/error components"
    ]
  },
  {
    "index": 12,
    "title": "Frontend Final Verification and Docs Sync",
    "instruction": "Run full frontend checks and sync frontend docs plus any changed endpoint references.",
    "progress": "pending",
    "test_requirement": "Run build/lint and any added test suites; confirm green status.",
    "deliverables": [
      "Passing frontend checks",
      "Synced frontend docs",
      "Updated endpoint docs if needed"
    ]
  }
]
```
