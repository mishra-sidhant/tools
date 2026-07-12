# Implementation log

## M1 / Turn 1 — canonical-plan reconciliation

- **Built:** No Phase 0–3 or spike deliverable while the canonical-plan
  conflict was active.
- **Decided:** Applied the dispatch’s authority order and fail-closed rule.
  The committed canonical plan and the requested M1 scope are materially
  inconsistent; see `docs/open-questions.md` OQ-M1-001.
- **Deferred:** All requested work until the operator establishes the v2 plan
  as canonical. ADRs 001–004, 008, and 009 are intentionally not drafted:
  their required contents depend on the unresolved plan.
- **Verification evidence:**
  - `wc -l docs/implementation-plan.md` → exit 0; reports 1,125 lines.
- `rg -n "DocForge|Spike S[12]|15\\.2|cut line|First implementation action|Phase 0" /Users/sidhantmishra/Downloads/implementation-plan-v2.md docs/implementation-plan.md` → exit 0; locates the required v2 sections only in the supplied file and the v1 Phase 0-only instruction in the committed file.

## M1 / Turn 1 — Phase 0 foundation (locally verified; CI pending)

- **Built:** Python 3.12 package skeleton, `agent-substrate` CLI with
  `--version` and `doctor`, locked `uv` environment, Apache-2.0 license,
  repository guidance, security/contribution policy, ADR template, CI
  workflow, and static import-boundary checker.
- **Decided:** The import-boundary check scans `contracts/` and `core/` for
  imports of adapter packages. Its test creates a temporary illegal import
  and asserts detection, then leaves the source tree unchanged.
- **Deferred:** CI has not run on GitHub; the dispatch requires a hard stop
  before network/credential-requiring work. Phase 1 is not started.
- **Verification evidence:**
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv sync --locked --all-extras --python /Users/sidhantmishra/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3` → exit 0.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run pytest` → exit 0;
    3 passed, including the temporary boundary violation proof.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run ruff check src tests` → exit 0.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run ruff format --check src tests` → exit 0.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run mypy src` → exit 0.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv build` → exit 0;
    `dist/agent_substrate-0.0.0-py3-none-any.whl`.
  - `.wheel-test/bin/python -m pip install --no-index --find-links dist agent-substrate && .wheel-test/bin/agent-substrate --version && .wheel-test/bin/agent-substrate doctor` → exit 0; clean venv wheel installation and both CLI checks pass.

## M1 / Turn 1 — Phases 1–3 and spikes (local-only implementation)

- **Built:** Versioned Pydantic contracts and committed schemas; pure lifecycle,
  lease fence, idempotency replay/conflict behavior; all six workflow templates
  plus `packet scaffold`; SQLite WAL state, events, idempotency persistence,
  atomic content-addressed artifacts, quarantine, manifests and checksums;
  argv-allowlisted subprocess and inventory executors; Proposed ADRs 001–004,
  008, and 009; S1 memo template; S2 offline fake-backend harness and CLI.
- **Decided:** The current persistence implementation uses one standard-library
  SQLite connection per operation and `BEGIN IMMEDIATE`, as drafted in ADR-002.
  Executor controls are Tier 1 only, as drafted in ADR-004.
- **Deferred:** DocForge v0 and the dummy dossier are not implemented. No
  reference sources existed under `packs/docforge/reference/`, but no faithful
  port or safe reimplementation has yet been completed. Cross-process crash
  recovery, real endpoint S2 runs, GitHub CI, commits, push, and PR are also
  unattempted in this local-only pass.
- **Verification evidence:**
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run pytest` → exit 0;
    16 passed.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run ruff check src tests evals` → exit 0.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run ruff format --check src tests evals` → exit 0.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run mypy src` → exit 0.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run python evals/model-routing/run.py --offline` → exit 0; score 3/3.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv run agent-substrate evals run --offline` → exit 0; score 3/3.
  - `UV_CACHE_DIR=.uv-cache .venv-bootstrap/bin/uv build` → exit 0.
