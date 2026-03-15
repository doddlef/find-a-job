"""Tests for PostgreSQL workspace repository behavior."""

from __future__ import annotations

import sys
import types

from app.infra.repositories.workspace_repository import PostgresWorkspaceRepository


class _FakeCursor:
    def __init__(self, executed_sql: list[str]) -> None:
        self._executed_sql = executed_sql

    def __enter__(self) -> _FakeCursor:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None

    def execute(self, sql: str, params=None) -> None:
        del params
        self._executed_sql.append(sql.strip())

    def fetchone(self):
        return None


class _FakeConnection:
    def __init__(self, executed_sql: list[str]) -> None:
        self._executed_sql = executed_sql

    def __enter__(self) -> _FakeConnection:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None

    def cursor(self) -> _FakeCursor:
        return _FakeCursor(self._executed_sql)

    def commit(self) -> None:
        return None


class _FakeJson:
    def __init__(self, payload) -> None:
        self.payload = payload


def _install_fake_psycopg(monkeypatch):
    connect_calls: list[str] = []
    executed_sql: list[str] = []

    def _fake_connect(dsn: str) -> _FakeConnection:
        connect_calls.append(dsn)
        return _FakeConnection(executed_sql)

    fake_psycopg = types.ModuleType("psycopg")
    fake_psycopg.connect = _fake_connect

    fake_psycopg_types = types.ModuleType("psycopg.types")
    fake_psycopg_types_json = types.ModuleType("psycopg.types.json")
    fake_psycopg_types_json.Json = _FakeJson

    monkeypatch.setitem(sys.modules, "psycopg", fake_psycopg)
    monkeypatch.setitem(sys.modules, "psycopg.types", fake_psycopg_types)
    monkeypatch.setitem(sys.modules, "psycopg.types.json", fake_psycopg_types_json)

    return connect_calls, executed_sql


def test_postgres_repository_init_has_no_schema_side_effect(monkeypatch) -> None:
    connect_calls, _ = _install_fake_psycopg(monkeypatch)

    PostgresWorkspaceRepository("postgresql://postgres:postgres@localhost:5432/find_a_job")

    assert connect_calls == []
