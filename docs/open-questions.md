# Open questions

## OQ-M1-001 — Canonical-plan mismatch (blocking)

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
- **Fail-closed interpretation:** `docs/implementation-plan.md` remains the
  authority named by the dispatch until the operator commits or explicitly
  authorizes replacement with v2. Therefore no implementation, contract,
  persistence, executor, DocForge, security, or ADR work may begin: doing so
  would choose between incompatible specifications.
- **Operator ruling required:** Commit the supplied v2 file to
  `docs/implementation-plan.md` on `main` (or explicitly designate it as the
  canonical spec), then request a fresh M1 dispatch from that resolved base.
