# ADR-004: Execution and sandbox boundary

- Status: Proposed
- Date: 2026-07-12
- Decider: Operator

## Proposed decision

M1 provides Tier 1 accident/honest-agent controls: canonical paths, argv allowlists,
environment reduction, output caps, timeouts, process-group cleanup, and lease fencing. Tier 2
adversarial containment (OS sandboxing and enforced network denial) is deferred.

## Consequences

Executed project code still has user privileges. Documentation must describe prompt-injection
exfiltration as detected at best, never prevented.
