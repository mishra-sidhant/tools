# Repository guidance

- Read `docs/implementation-plan.md` before changing behavior.
- Keep `contracts/` and `core/` pure: they must not import adapters,
  persistence, executors, interfaces, or capability packs.
- Treat every packet, path, command, and artifact as untrusted input.
- Public mutations require a stable idempotency key once Phase 1 contracts
  land; do not create silent-success placeholders.
- Run the relevant verification command before claiming a result.
- Do not add work below the plan’s M1 cut line.
