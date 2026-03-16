# Database Migration Runbook

This project uses Alembic for PostgreSQL schema migrations.

## Prerequisites

- Docker PostgreSQL is running:
  - `docker compose up -d postgres`
- Python env is active and dependencies installed:
  - `source .venv/bin/activate`
  - `pip install -r requirements.txt`
- `DATABASE_URL` points to target DB.
  - Default local: `postgresql://postgres:postgres@localhost:5432/find_a_job`

## Commands

- Canonical command:
  - `make migrate`
- Upgrade to latest schema:
  - `alembic upgrade head`
- Downgrade one revision:
  - `alembic downgrade -1`
- Show current revision:
  - `alembic current`
- Show migration history:
  - `alembic history`

## Task 22 Validation Sequence

Run this exact sequence for migration verification:

1. `alembic upgrade head`
2. API smoke test against migrated schema.
3. `alembic downgrade -1`
4. `alembic upgrade head`

## Notes

- Application startup no longer creates database tables.
- If schema is missing, run migrations before starting API writes.
