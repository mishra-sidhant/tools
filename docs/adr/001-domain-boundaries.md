# ADR-001: Domain boundaries and dependency direction

- Status: Proposed
- Date: 2026-07-12
- Decider: Operator

## Context

Contracts and lifecycle semantics must remain testable without adapters.

## Proposed decision

`contracts` imports no substrate adapter. `core` imports contracts only. Application
orchestration depends on core; persistence, artifacts, executors, policy, and interfaces
remain outward adapters. `packs/*` never imports `src/`.

## Consequences

Static import-boundary tests reject inward adapter imports. Pack integration uses CLI or
data contracts, never Python imports.
