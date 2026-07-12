# ADR-003: Artifact addressing and integrity

- Status: Proposed
- Date: 2026-07-12
- Decider: Operator

## Proposed decision

Address retained bytes as `artifact://sha256/<digest>`. Write to a temporary file, fsync,
hash, and atomically rename into `<home>/artifacts/sha256/<prefix>/<digest>`. A mismatch is
quarantined; finalization emits a manifest and checksum ledger.

## Consequences

Artifact references are immutable and content-addressed. Corruption fails closed rather than
being repaired in place.
