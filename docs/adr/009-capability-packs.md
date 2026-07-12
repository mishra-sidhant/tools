# ADR-009: Capability-pack contract

- Status: Proposed
- Date: 2026-07-12
- Decider: Operator

## Proposed decision

A pack provides standalone CLI entry points, bootstrap instructions, capability records,
verifier registrations, and tests. It may not import the substrate. The substrate discovers a
pack by explicit configuration and wraps its CLI with policy, artifacts, and evidence.

## Consequences

DocForge remains usable in a clean container with zero substrate code. Pack provenance is
recorded by the wrapping operation.
