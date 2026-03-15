# Execution Guidance

## Mandatory Rules

- Before starting a task, update that task's `progress` field in `docs/task.md`.
- Before finishing a task, update that task's `progress` field in `docs/task.md`.
- Testing is mandatory for every task. No task can be marked complete without test execution.
- If any failure is caught, write a record in `docs/dairy.md`.
- When a task is finished, write a record in `docs/dairy.md`.
- When a huge change is made, write a record in `docs/dairy.md`.
- When any API endpoint is added/removed/updated, update `docs/endpoint.md` in the same change.
- For agent/orchestration design decisions, prefer internal explicit workflow code first; avoid adding framework dependencies unless complexity justifies it.
- If introducing an orchestration framework (for example LangGraph), document why explicit workflows are insufficient and how workflow gate rules remain enforced.

## Progress Status Standard

Use only:

- `pending`
- `in_progress`
- `blocked`
- `done`

## Required Task Flow

1. Pick next task from `docs/task.md` by `index` order.
2. Set task `progress` to `in_progress`.
3. Implement task changes.
4. Run required tests.
5. If test fails, set `progress` to `blocked` and log failure in `docs/dairy.md`.
6. If done, set `progress` to `done` and log completion in `docs/dairy.md`.

## Dairy Logging Format

- Write records in bullet points.
- Separate each record block with a separator line: `---`.
- Include at least:
  - date/time
  - task index + title
  - what happened (failure/completion/huge change)
  - test result summary
