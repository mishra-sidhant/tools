# ADR-008: Detached model hosts

- Status: Proposed
- Date: 2026-07-12
- Decider: Operator

## Proposed decision

Model hosts run in their own process groups with a pidfile, SQLite session row, and lease. An
authorized client adopts, health-checks, drains, or stops the host. A daemon is deferred.

## Invariant

A host is never orphaned and never outlives its lease unfenced.
