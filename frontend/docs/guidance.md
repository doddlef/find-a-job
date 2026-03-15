# Frontend Execution Guidance

## Mandatory Rules

- Before starting a task, update that task's `progress` in `frontend/docs/task.md`.
- Before finishing a task, update that task's `progress` in `frontend/docs/task.md`.
- Testing is mandatory for each task.
- If any failure is caught, write a record in `docs/dairy.md`.
- When a task is finished, write a record in `docs/dairy.md`.
- When a huge frontend change is made, write a record in `docs/dairy.md`.
- If API endpoint usage/contract changes during frontend work, update root `docs/endpoint.md`.

## Progress Status Standard

Use only:

- `pending`
- `in_progress`
- `blocked`
- `done`

## Required Task Flow

1. Pick next task from `frontend/docs/task.md` by `index` order.
2. Set task `progress` to `in_progress`.
3. Implement task changes.
4. Run required checks/tests.
5. If checks fail, set `progress` to `blocked` and log failure in `docs/dairy.md`.
6. If done, set `progress` to `done` and log completion in `docs/dairy.md`.

## Required Checks

At minimum for each task:

- `cd frontend && npm run build`
- `cd frontend && npm run lint` (or document why temporarily skipped/blocked)

## Dairy Logging Format

Use this exact template for each record:

```md
### {date time} - {task}

{description}

---
```

Recommended: include test/check summary in `{description}`.
