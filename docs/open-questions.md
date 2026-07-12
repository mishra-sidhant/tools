# Open questions

## OQ-M1-001 — Canonical-plan mismatch (resolved provisionally)

- **Observed:** The dispatch names `docs/implementation-plan.md` as the
  canonical “v2, 2026-07-12” specification. On branch `m1/foundation`, the
  file is instead the 1,125-line v1 plan (`Status: Proposed implementation
  plan`) whose first implementation action says “Begin with Phase 0 only.”
  The supplied `/Users/sidhantmishra/Downloads/implementation-plan-v2.md` is
  a distinct 580-line v2 plan (`Status: Proposed (supersedes v1 of
  2026-07-12)`).
- **Material conflict:** v1 has no M1 cut line, no DocForge pack/CAP-16,
  no S1/S2 spikes, and differs in phase ordering, deferrals, ADR-008/009,
  and the Tier 1/Tier 2 security statement. The dispatch requires those v2
  provisions and Phases 0–3 in this turn.
- **Resolution (2026-07-12):** The operator replaced the worktree copy of
  `docs/implementation-plan.md` with v2 and instructed the implementation to
  proceed. The update is currently an operator-owned, uncommitted worktree
  change; it is preserved untouched and excluded from implementation commits.
- **Remaining repository-state note:** Local `main` still points to the old
  commit. The operator must commit the v2 plan on `main` (or reconcile it
  before merge) so the eventual PR has the stated base.
