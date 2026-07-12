"""Minimal durable state with short transactions and idempotency fencing."""

# ruff: noqa: E501

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TypeVar, cast

from agent_substrate.core.lifecycle import IdempotencyConflict, canonical_payload_hash

T = TypeVar("T")


class SQLiteState:
    def __init__(self, home: Path) -> None:
        home.mkdir(parents=True, exist_ok=True)
        self.path = home / "state.sqlite3"
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=5, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        connection.execute("PRAGMA journal_mode = WAL")
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, status TEXT NOT NULL, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES runs(id), status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS attempts (id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(id));
                CREATE TABLE IF NOT EXISTS leases (id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES runs(id), holder TEXT NOT NULL, expires_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES runs(id), event_type TEXT NOT NULL, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS artifacts (digest TEXT PRIMARY KEY, run_id TEXT, metadata TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS idempotency_keys (key TEXT PRIMARY KEY, payload_hash TEXT NOT NULL, result TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS model_sessions (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS policy_decisions (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS handoffs (id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES runs(id), payload TEXT NOT NULL);
                """
            )

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def record_run(self, run_id: str, status: str, payload: dict[str, object]) -> None:
        with self.transaction() as connection:
            connection.execute(
                "INSERT INTO runs (id, status, payload) VALUES (?, ?, ?)",
                (run_id, status, json.dumps(payload, sort_keys=True)),
            )

    def event(
        self, event_id: str, run_id: str, event_type: str, payload: dict[str, object]
    ) -> None:
        with self.transaction() as connection:
            connection.execute(
                "INSERT INTO events (id, run_id, event_type, payload) VALUES (?, ?, ?, ?)",
                (event_id, run_id, event_type, json.dumps(payload, sort_keys=True)),
            )

    def execute_idempotent(self, key: str, payload: object, operation: Callable[[], T]) -> T:
        digest = canonical_payload_hash(payload)
        with self.transaction() as connection:
            existing = connection.execute(
                "SELECT payload_hash, result FROM idempotency_keys WHERE key = ?", (key,)
            ).fetchone()
            if existing is not None:
                if existing["payload_hash"] != digest:
                    raise IdempotencyConflict("idempotency key replayed with a different payload")
                return cast(T, json.loads(existing["result"]))
            result = operation()
            connection.execute(
                "INSERT INTO idempotency_keys (key, payload_hash, result) VALUES (?, ?, ?)",
                (key, digest, json.dumps(result, sort_keys=True)),
            )
            return result

    def has_active_lease(self, lease_id: str) -> bool:
        with self._connect() as connection:
            return (
                connection.execute("SELECT 1 FROM leases WHERE id = ?", (lease_id,)).fetchone()
                is not None
            )

    def database_hash(self) -> str:
        return hashlib.sha256(self.path.read_bytes()).hexdigest()
