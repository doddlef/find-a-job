"""Workspace repository implementations and backend selection."""

from __future__ import annotations

from threading import Lock
from typing import Protocol

from app.core.config import settings
from app.domain.models.application_workspace import ApplicationWorkspace


class WorkspaceRepository(Protocol):
    """Storage contract for application workspaces."""

    def save(self, workspace: ApplicationWorkspace) -> ApplicationWorkspace:
        """Create or update a workspace."""

    def get(self, application_id: str) -> ApplicationWorkspace | None:
        """Read one workspace by ID."""

    def clear(self) -> None:
        """Clear data (used for tests/dev)."""


class InMemoryWorkspaceRepository:
    """In-process repository for tests and fallback scenarios."""

    def __init__(self) -> None:
        self._store: dict[str, ApplicationWorkspace] = {}
        self._lock = Lock()

    def save(self, workspace: ApplicationWorkspace) -> ApplicationWorkspace:
        with self._lock:
            self._store[workspace.application_id] = workspace
        return workspace

    def get(self, application_id: str) -> ApplicationWorkspace | None:
        with self._lock:
            return self._store.get(application_id)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


class PostgresWorkspaceRepository:
    """PostgreSQL repository storing workspace payload as JSONB."""

    def __init__(self, database_url: str) -> None:
        try:
            import psycopg
            from psycopg.types.json import Json
        except ImportError as exc:
            raise RuntimeError(
                "psycopg is required for postgres backend. Install with `pip install psycopg[binary]`."
            ) from exc

        self._psycopg = psycopg
        self._json_adapter = Json
        self._database_url = database_url
        self._ensure_schema()

    def save(self, workspace: ApplicationWorkspace) -> ApplicationWorkspace:
        payload = workspace.model_dump(mode="json")
        with self._psycopg.connect(self._database_url) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO application_workspaces (application_id, payload)
                    VALUES (%s, %s)
                    ON CONFLICT (application_id)
                    DO UPDATE SET payload = EXCLUDED.payload, updated_at = NOW()
                    """,
                    (workspace.application_id, self._json_adapter(payload)),
                )
            conn.commit()
        return workspace

    def get(self, application_id: str) -> ApplicationWorkspace | None:
        with self._psycopg.connect(self._database_url) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT payload FROM application_workspaces WHERE application_id = %s",
                    (application_id,),
                )
                row = cur.fetchone()

        if row is None:
            return None

        payload = row[0]
        return ApplicationWorkspace.model_validate(payload)

    def clear(self) -> None:
        with self._psycopg.connect(self._database_url) as conn:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE application_workspaces")
            conn.commit()

    def _ensure_schema(self) -> None:
        with self._psycopg.connect(self._database_url) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS application_workspaces (
                        application_id TEXT PRIMARY KEY,
                        payload JSONB NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    )
                    """
                )
            conn.commit()


def build_workspace_repository() -> WorkspaceRepository:
    """Build repository from environment-backed settings."""
    backend = settings.workspace_repository_backend.lower().strip()
    if backend == "memory":
        return InMemoryWorkspaceRepository()
    if backend == "postgres":
        return PostgresWorkspaceRepository(settings.database_url)
    raise ValueError(f"Unsupported workspace repository backend: {backend}")


workspace_repository = build_workspace_repository()
