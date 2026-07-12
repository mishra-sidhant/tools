# ADR-002: SQLite state model and concurrent writers

- Status: Proposed
- Date: 2026-07-12
- Decider: Operator

## Context

CLI and future MCP processes can mutate local state concurrently and may die mid-operation.

## Proposed decision

Use standard-library `sqlite3`, one short-lived connection per operation, WAL mode, foreign
keys, a five-second busy timeout, and `BEGIN IMMEDIATE` transactions. Concurrent processes
are supported writers; leases fence completion and idempotency records share the transaction.

## Consequences

No `aiosqlite` dependency is required. Cross-process contention returns a database error after
the bounded busy timeout rather than silently dropping mutations.
