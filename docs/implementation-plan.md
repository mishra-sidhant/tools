# Agent Substrate — Veteran Engineering Implementation Plan

Status: Proposed implementation plan  
Target repository: `/Users/sidhantmishra/Code/tools`  
Initial branch: `main`  
Prepared: 2026-07-12  

## 1. Executive intent

Build a local-first, model-neutral execution substrate that frontier models and local models can invoke through a stable MCP or CLI interface. The substrate will perform deterministic control-plane work, run bounded local-model agents, enforce permissions, persist evidence, and return compact structured handoffs rather than raw logs.

The system is not another autonomous architect. Sol, Terra, Luna, or another frontier model remains responsible for decomposition, difficult semantic decisions, and final acceptance. This repository makes their decisions cheap and repeatable to execute.

The finished product must provide four guarantees:

1. **Deterministic mechanics:** state transitions, permissions, process lifecycle, verification, accounting, artifacts, and handoffs are code-governed.
2. **Model neutrality:** local and remote orchestrators integrate through MCP, CLI, or a Python API without importing provider-specific logic into the core.
3. **Evidence over narration:** every operation produces machine-verifiable evidence with artifact references, hashes, commands, exit codes, and policy decisions.
4. **Bounded delegation:** local agents operate inside explicit read/write/tool/resource limits and escalate ambiguity rather than silently redefining the task.

## 2. Product boundary

### 2.1 In scope

- Typed work packets, acceptance criteria, evidence, handoffs, review findings, and run manifests.
- Durable task/run lifecycle with cancellation, retries, leases, checkpoints, idempotency, and recovery.
- Deterministic repository, filesystem, shell, Git, test, lint, build, packaging, security, artifact, and ingestion operations.
- Policy compilation and enforcement at dispatch, context, tool, filesystem, process, and commit boundaries.
- Content-addressed artifact storage and SQLite-backed run state.
- Local model registry, memory-fit planning, load/health/drain/unload lifecycle, and backend adapters.
- Bounded local-agent execution against approved work packets.
- Compact handoff generation and validation.
- CLI, Python API, and MCP interfaces over one application-service layer.
- Codex plugin packaging with skills, hooks, and MCP configuration.
- Replay/evaluation harness using representative Universal Orchestrator tasks.

### 2.2 Explicitly out of scope for v1

- Replacing frontier-model architectural judgment.
- Training, fine-tuning, or quantizing models.
- Hosting a public multi-tenant service.
- Distributed scheduling across several machines.
- Kubernetes, Temporal, Redis, or an external message broker.
- A graphical dashboard beyond machine-readable status and optional local HTML reports.
- Automatic Git commit, push, merge, or pull-request creation by local agents.
- Arbitrary network access from local agents.
- Semantic claims that a test suite cannot support.

## 3. Engineering principles

1. **Pure core, impure edges.** Domain contracts and state transitions must not import MCP, CLI, shell, model, or persistence implementations.
2. **One authoritative execution path.** CLI, MCP, tests, and Python callers invoke the same application services.
3. **Fail closed.** Missing policy, malformed packets, unknown tools, stale leases, and absent evidence block mutation or finalization.
4. **Least privilege per packet.** Access is granted by task, path, command, network, duration, and output limit.
5. **Artifacts by reference.** Large outputs are stored once and returned as bounded excerpts plus content-addressed references.
6. **Idempotent mutations.** Every mutating public operation requires a caller-stable idempotency key.
7. **Explicit versioning.** Contracts, database schema, artifacts, model profiles, policies, and tool protocols carry versions.
8. **Observable state.** Every transition and side effect emits a structured event.
9. **No hidden model decisions.** Model selection and permissions are explainable from declared roles and profiles.
10. **Tests prove claims.** Every security, lifecycle, cost, or delivery claim receives a failing-first regression or mutation test.

## 4. Technology decisions

### 4.1 Initial implementation stack

- Python 3.12 as the implementation language.
- `uv` for environment, locking, running, and packaging.
- Pydantic v2 for runtime contracts and JSON Schema generation.
- SQLite in WAL mode for local durable state.
- `asyncio` and `asyncio.subprocess` for supervision and cancellation.
- MCP Python SDK for the stdio server; pin the selected version in `uv.lock` after a compatibility spike.
- `pytest`, `pytest-asyncio`, Hypothesis, Ruff, and mypy for validation.
- Standard-library `tomllib` for configuration; write TOML through a small tested serializer or a narrowly selected dependency.
- `psutil` only if native process/resource inspection proves insufficient during Phase 6.

### 4.2 Deferred implementation choices

- Rust helper for stronger process isolation on macOS.
- HTTP MCP transport; v1 starts with local stdio.
- MLX-specific optimizations beyond launching a configured backend command.
- macOS `sandbox-exec` or Endpoint Security integration; begin with workspace, environment, command, and process controls that can be tested portably.

### 4.3 Architecture decision records

Create and approve these ADRs before their dependent phases:

- ADR-001: domain boundaries and dependency direction.
- ADR-002: SQLite state model and event persistence.
- ADR-003: artifact URI and content-addressing scheme.
- ADR-004: command execution and sandbox boundary.
- ADR-005: local model process lifecycle and backend contract.
- ADR-006: MCP tool granularity and large-output policy.
- ADR-007: plugin/hooks enforcement versus core policy enforcement.

## 5. Target repository layout

```text
tools/
├── README.md
├── AGENTS.md
├── LICENSE
├── SECURITY.md
├── CONTRIBUTING.md
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .codex-plugin/
│   └── plugin.json
├── .mcp.json
├── skills/
│   ├── delegate-local-work/SKILL.md
│   ├── run-verified-operation/SKILL.md
│   ├── review-local-handoff/SKILL.md
│   └── manage-local-models/SKILL.md
├── hooks/
│   ├── hooks.json
│   ├── pre_tool_policy.py
│   └── post_tool_audit.py
├── src/agent_substrate/
│   ├── contracts/
│   ├── core/
│   ├── application/
│   ├── policy/
│   ├── workspace/
│   ├── executors/
│   ├── model_runtime/
│   ├── local_agents/
│   ├── verification/
│   ├── handoffs/
│   ├── artifacts/
│   ├── persistence/
│   ├── observability/
│   ├── interfaces/
│   └── configuration/
├── config/
│   ├── model-profiles/
│   ├── permission-profiles/
│   ├── workflows/
│   └── policies/
├── schemas/
├── migrations/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   ├── concurrency/
│   ├── mutation/
│   ├── mcp/
│   └── fixtures/
├── evals/
│   ├── deterministic-tools/
│   ├── handoff-quality/
│   ├── model-routing/
│   ├── patch-discipline/
│   └── historical-replay/
├── examples/
│   ├── python-project/
│   ├── typescript-project/
│   └── universal-orchestrator/
└── docs/
    ├── architecture.md
    ├── implementation-plan.md
    ├── threat-model.md
    ├── contracts.md
    ├── tool-catalog.md
    ├── model-routing.md
    ├── operations.md
    └── integrations/
```

Dependency direction is mandatory:

```text
contracts → core → application
                    ↓
 policy / workspace / executors / persistence / artifacts
                    ↓
       model_runtime / local_agents / verification
                    ↓
             CLI / MCP / daemon / plugin
```

CI must include an import-boundary test so inner layers cannot begin depending on adapters.

## 6. Domain contracts

### 6.1 Required v1 types

- `WorkPacket`
- `TaskScope`
- `AcceptanceCriterion`
- `EscalationRule`
- `ExecutionPolicy`
- `PermissionGrant`
- `ResourceBudget`
- `ModelRole`
- `ModelProfile`
- `ToolDescriptor`
- `ToolInvocation`
- `CommandEvidence`
- `FileEvidence`
- `PatchEvidence`
- `AcceptanceResult`
- `Handoff`
- `ReviewFinding`
- `RunRecord`
- `TaskRecord`
- `LeaseRecord`
- `StructuredEvent`
- `ArtifactDescriptor`
- `RunManifest`

### 6.2 Contract invariants

- IDs are opaque, stable strings generated once.
- Timestamps are UTC RFC 3339.
- Paths are repository-relative after canonicalization; public contracts never accept unresolved `..` traversal.
- Commands are structured argv arrays, never shell strings, unless a policy explicitly authorizes a shell.
- Every acceptance criterion declares a machine-checkable evaluator or `frontier_review_required`.
- Every write grant is narrower than or equal to the read grant.
- `completed` does not mean `accepted`; acceptance is a separate frontier or deterministic gate.
- Handoffs contain artifact references and bounded excerpts, not unbounded stdout.
- Unknown enum values fail validation until a schema migration explicitly accepts them.

### 6.3 Versioning

- Begin all public contracts at `schema_version = "1.0"`.
- Generate JSON Schemas from the runtime models and check generated files into `schemas/`.
- CI fails if generated schemas differ from committed schemas.
- Migrations are append-only and independently tested.

## 7. Public tool surface

Do not expose every internal primitive as an MCP tool. Tool-schema volume itself consumes frontier tokens and increases selection errors. Expose a compact public surface:

1. `inspect_workspace`
2. `validate_work_packet`
3. `run_verified_operation`
4. `run_local_agent`
5. `review_local_result`
6. `validate_handoff`
7. `get_run_status`
8. `read_artifact_excerpt`
9. `cancel_run`
10. `finalize_run`

Administrative model lifecycle stays in the CLI and behind `run_local_agent`:

```text
agent-substrate models list
agent-substrate models status
agent-substrate models verify <profile>
agent-substrate models load <profile>
agent-substrate models unload
agent-substrate runs inspect <run-id>
agent-substrate artifacts verify <run-id>
```

### 7.1 MCP result rules

Every MCP result returns:

- `schema_version`
- operation/run/task ID
- status
- concise summary with a strict character ceiling
- policy decision
- acceptance summary
- artifact references
- escalation flags

Full logs, diffs, repository maps, test reports, and manifests are MCP resources or content-addressed local artifacts read only on demand.

## 8. Persistence and artifact design

### 8.1 Runtime home

Default project state:

```text
<workspace>/.agent-substrate/
├── state.sqlite3
├── runs/<run-id>/
├── artifacts/sha256/<prefix>/<digest>
├── workspaces/<task-id>/
├── logs/
└── quarantine/
```

Support `AGENT_SUBSTRATE_HOME` for an explicit alternate location.

### 8.2 SQLite requirements

- WAL mode and configured busy timeout.
- Foreign keys enabled.
- Explicit transactions for state transitions and idempotency records.
- Tables for runs, tasks, attempts, leases, events, artifacts, idempotency keys, model sessions, policy decisions, and handoffs.
- No large stdout or binary content in SQLite; store artifact metadata and digests only.
- Crash recovery test after every transaction boundary used in execution.

### 8.3 Artifact protocol

- URI form: `artifact://sha256/<digest>`.
- Atomic write to temporary path, fsync where material, hash, then rename.
- Metadata records media type, size, producer, run/task, created time, sensitivity, and schema version.
- Secret scanner runs before artifacts become readable to a model.
- Run finalization writes a manifest and checksum ledger covering every retained artifact.

## 9. Policy and security model

### 9.1 Enforcement boundaries

Policy is checked independently at:

1. Packet validation.
2. Workspace/context preparation.
3. Model selection and launch.
4. Tool invocation.
5. Filesystem mutation.
6. Process execution.
7. Artifact publication.
8. Handoff acceptance.

### 9.2 Permission profiles

Ship these profiles:

- `inspect-only`: repository reads and deterministic analysis; no writes or network.
- `test-author`: write only declared test/fixture paths; no production changes.
- `patch-bounded`: write declared paths; focused commands; no commit.
- `reviewer`: read patch and evidence; no workspace mutation.
- `verification-only`: run allowlisted commands; no source writes.
- `docs-only`: write declared documentation paths.

### 9.3 Threats to address before v1

- Prompt injection in repository files and test output.
- Secret leakage into model prompts, logs, artifacts, or handoffs.
- Path traversal and symlink escape.
- Command injection through shell strings.
- Archive traversal and decompression bombs.
- Stale or forged work packets.
- Local model returning tool calls outside its grant.
- Late model completion committing after timeout/cancellation.
- Artifact reference substitution.
- Duplicate mutation after client retry.
- Process leaks after model switching.
- Unbounded output exhausting memory or context.

The threat model must state what is prevented, detected, deferred, and operator-controlled.

## 10. Local model runtime

### 10.1 Backend contract

Each backend implements:

- `verify_installation()`
- `inspect_model(profile)`
- `estimate_memory(profile, context)`
- `start(profile, resource_budget)`
- `health(session)`
- `invoke(session, request)`
- `drain(session, deadline)`
- `stop(session, force_after)`
- `verify_released(session)`

Start with configurable command adapters for llama.cpp, MLX, Ollama, and generic OpenAI-compatible endpoints. Do not embed backend-specific inference libraries into the core.

### 10.2 Model profiles

Profiles declare role rather than merely a model name:

- `quality-worker`: Qwen3.6-27B Q5_K_M.
- `throughput-worker`: Qwen3.6-35B-A3B Q4_K_M or Q5_K_M.
- `patch-specialist`: Devstral Small 2 24B Q6_K.
- `independent-reviewer`: GLM-4.7-Flash Q5_K_M.
- `structured-worker`: gpt-oss-20b native MXFP4.
- `tiny-tool-router`: LFM2.5/LFM2 1.2B tool profile, optional.

No model files are committed to this repository. Profiles reference operator-managed absolute paths or backend model identifiers.

### 10.3 Lifecycle rules

- One large model resident by default.
- Batch tasks by role to minimize model churn.
- Terminate the server process to guarantee unload instead of relying solely on an in-process unload API.
- Health check after start and before assignment.
- Drain active requests before normal stop.
- Force kill after bounded grace period.
- Confirm process exit and memory-pressure recovery.
- Fence all completion commits with an active execution lease.
- Record load time, warm-up time, peak memory, tokens/second, and stop outcome.

## 11. Local-agent execution

### 11.1 Execution sequence

```text
validate packet
  → compile policy
  → create isolated workspace
  → build bounded context
  → select model profile
  → start/reuse healthy model session
  → launch agent with tool grants
  → execute until completion/escalation/timeout
  → run deterministic acceptance gates
  → build and validate handoff
  → persist evidence
  → clean or retain workspace by policy
```

### 11.2 Agent constraints

- The system prompt includes objective, scope, invariants, forbidden actions, required return schema, and escalation conditions.
- The agent never receives secrets by default.
- It cannot change acceptance criteria.
- It cannot widen its path or tool grants.
- It cannot commit or merge.
- It stops when ambiguity matches an escalation rule.
- Its narrative is non-authoritative; filesystem and command evidence are authoritative.

## 12. Codex and generic integrations

### 12.1 Codex plugin

Package at repository root:

- Required `.codex-plugin/plugin.json`.
- `.mcp.json` pointing to the local stdio server.
- Skills for delegation, verified operations, model management, and handoff review.
- Hooks for pre-tool policy and post-tool evidence checks.

Codex configuration must default mutation tools to approval or writes-only policy and allow read/status tools automatically. Keep the allowlist explicit.

Reference documentation:

- `https://developers.openai.com/codex/concepts/customization`
- `https://developers.openai.com/codex/plugins/build#plugin-structure`
- `https://developers.openai.com/codex/config-advanced#hooks`
- `https://developers.openai.com/codex/config-reference#configtoml`

### 12.2 Other models

- Any MCP-capable frontier client uses the same server.
- Non-MCP clients invoke the CLI with JSON input/output.
- Python applications import the application service API.
- Provider-specific prompt or tool formatting is isolated in client adapters, never in domain contracts.

## 13. Verification strategy

### 13.1 Test pyramid

- Pure unit tests for contracts, state transitions, policy, routing, and accounting.
- Property tests for path canonicalization, idempotency, state machines, and serialization.
- Integration tests for SQLite, filesystem, subprocess, Git, CLI, and MCP.
- Security tests for traversal, injection, secrets, environment leakage, and forbidden tools.
- Concurrency tests for cancellation, stale leases, double completion, model drain, and late responses.
- Mutation tests for corrupted packets, manifests, artifacts, database rows, and handoffs.
- Fixture-backed model-runtime tests that never require downloading or invoking a real model in CI.
- Opt-in operator smoke tests for each configured local backend.
- Historical replay evals comparing frontier-only and delegated workflows.

### 13.2 Mandatory release commands

These commands should become stable by Phase 1:

```bash
uv sync --locked --all-extras
uv run pytest
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy src
uv build
uv run agent-substrate doctor
uv run agent-substrate evals run --offline
```

### 13.3 Quality gates

- Zero failing tests, lint, formatting, or type checks.
- Negative fixtures fail for the intended reason.
- Wheel and source distribution install in a clean environment.
- MCP starts and lists the expected public tools only.
- No secret-shaped fixture reaches published artifacts.
- Cancellation and timeout prevent late commits.
- Repeating an idempotent mutation produces no duplicate side effect.
- Every public tool has schema, policy, unit, integration, and failure-path coverage.
- Every documentation claim names its verifying test or command.

## 14. Capability completeness and traceability

The architecture accommodating a capability is not sufficient. Version 0.1.0 must ship a generated, test-backed capability catalog spanning all 15 deterministic-work categories. Every promised capability must be reachable through an application service and, where useful to an external orchestrator, through CLI or MCP.

### 14.1 Fifteen-category v1 coverage matrix

| ID | Category | v1 commitment | Primary modules | Delivery phase | Required evidence |
| --- | --- | --- | --- | --- | --- |
| `CAP-01` | Workflow and state management | Full | `core/`, `application/`, `persistence/` | 1–2 | State/property tests, crash recovery, cancellation, lease and idempotency proofs |
| `CAP-02` | Model selection and lifecycle | Full | `model_runtime/`, `configuration/` | 6 | Fit decision, launch/health/drain/stop evidence, leak and late-completion tests |
| `CAP-03` | Agent permissions and isolation | Full | `policy/`, `workspace/`, `local_agents/` | 4, 7 | Scope-denial tests, path/symlink attacks, command and environment enforcement |
| `CAP-04` | Repository inspection | Full | `workspace/`, `executors/repository.py` | 3 | Golden repository map, Git status/diff, symbol/import/dependency inventory fixtures |
| `CAP-05` | Mechanical source transformations | Full, bounded adapters | `executors/transforms/`, `verification/` | 3A | Format/import/codemod/rename fixtures, dry-run diffs, behavior-preservation gates |
| `CAP-06` | Build, test and validation | Full | `executors/testing.py`, `executors/build.py`, `verification/` | 3 | Command/exit evidence, test selection, timeout, output cap, package install proof |
| `CAP-07` | Data ingestion and context preparation | Full for declared formats | `executors/ingestion/`, `local_agents/context_builder.py` | 3B | Format fixtures, stable chunks/locators, dedupe, redaction, token-budget tests |
| `CAP-08` | Tool execution | Full | `executors/`, `policy/`, `application/` | 3–5 | Schema, allowlist, idempotency, timeout, retry, output and audit tests |
| `CAP-09` | Security and policy enforcement | Full | `policy/`, `hooks/`, `artifacts/` | 4, 8 | Threat-model suite, mutation tests, secret sweeps, fail-closed boundary proofs |
| `CAP-10` | Cost and resource accounting | Full | `core/accounting.py`, `observability/resources.py`, `persistence/` | 4A | Reservation/commit/release, ceiling, token, time, disk and memory ledgers |
| `CAP-11` | Handoff construction | Full | `handoffs/`, `contracts/`, `artifacts/` | 7 | Schema validation, factual metadata provenance, bounded excerpts, escalation tests |
| `CAP-12` | Artifact and delivery management | Full | `artifacts/`, `persistence/` | 2 | Atomic-write, checksum, manifest, integrity, quarantine and retention tests |
| `CAP-13` | Cache and incremental execution | Full | `persistence/cache.py`, `core/invalidation.py` | 2A | Fingerprint, hit equivalence, invalidation, descendant propagation and corruption tests |
| `CAP-14` | Observability and operations | Full | `observability/`, `interfaces/` | Cross-cutting; sealed in 9 | Event/trace completeness, metric definitions, health, retention and stuck-worker tests |
| `CAP-15` | Acceptance and escalation mechanics | Full | `verification/acceptance.py`, `contracts/`, `application/` | 1, 7 | Machine/frontier gate separation, escalation routing, rejection and finalization tests |

“Full” means full coverage of the declared v1 capability manifest, not every operation that could ever exist in that category. Unsupported operations must be visible as `unsupported`, never silently approximated.

### 14.2 Capability manifest

Create `config/capabilities/` containing one versioned TOML document per category or a generated equivalent. Each leaf capability has a stable ID such as:

```text
repo.inventory.files
repo.git.diff_summary
source.transform.format
source.transform.import_sort
verify.tests.run
ingest.pdf.extract_pages
policy.path.authorize
accounting.resource.reserve
cache.entry.invalidate_descendants
handoff.validate
acceptance.evaluate
```

Every capability record declares:

```toml
schema_version = "1.0"
id = "verify.tests.run"
category = "CAP-06"
status = "implemented" # implemented | verified | deferred | unsupported
service = "verification.run_tests"
cli = "agent-substrate verify tests"
mcp_tool = "run_verified_operation"
operation = "tests.run"
side_effect = "process"
idempotency = "read_effect"
default_permission = "verification-only"
evidence_types = ["command", "test-report"]
timeout_required = true
tests = [
  "tests/unit/verification/test_run_tests.py",
  "tests/integration/verification/test_run_tests.py",
]
```

Rules:

- Capability IDs never change meaning after release.
- Renamed capabilities use aliases and deprecation metadata.
- `implemented` without tests cannot be promoted to `verified`.
- Only `verified` capabilities appear in the default MCP-advertised catalog.
- Deferred and unsupported capabilities remain queryable for honest discovery.
- CI validates every path, service symbol, CLI reference, MCP operation, permission profile, evidence type, and test named by the manifest.

### 14.3 Generated capability catalog

Provide:

```bash
agent-substrate capabilities list
agent-substrate capabilities show <capability-id>
agent-substrate capabilities verify
agent-substrate capabilities export --format json
```

Expose a read-only MCP operation through `inspect_workspace` or a dedicated resource:

```text
resource://agent-substrate/capabilities/v1
```

The generated catalog includes:

- Category and capability ID.
- Version and status.
- Description and non-goals.
- Input/output schema references.
- Side-effect classification.
- Required permission profile.
- Idempotency semantics.
- Timeout and resource behavior.
- Evidence emitted.
- CLI/MCP/Python access path.
- Test and documentation references.

### 14.4 Mechanical source transformations (`CAP-05`)

Add `src/agent_substrate/executors/transforms/` with a common protocol:

- `plan()` returns the proposed affected paths and tool invocation without mutation.
- `check()` establishes whether transformation is applicable.
- `apply()` runs only after policy approval.
- `verify()` confirms formatting, syntax, and declared behavior gates.
- `rollback()` removes an uncommitted failed transformation through the isolated workspace, never destructive Git reset.

Required v1 adapters:

- Formatter invocation using project-discovered configuration.
- Import sorter invocation.
- Lint autofix invocation with diff bounds.
- Language-server or tool-backed symbol rename where the project provides a supported command.
- Generic codemod command configured by argv and allowed paths.
- Generated-code refresh command configured by the repository.
- Version/config substitution with exact-match guards.

Do not build a universal AST engine in v1. Dedicated adapters wrap established project tools and prove the resulting diff. Unsupported languages report `unsupported`.

Acceptance:

- Dry run and apply produce the same predicted file set.
- No adapter mutates outside its write grant.
- Generated diffs remain under configured file/line ceilings.
- Syntax/build/test gates run after mutation.
- Failure leaves the isolated workspace inspectable and the source checkout unchanged.

### 14.5 Data ingestion and context preparation (`CAP-07`)

Add explicit format adapters and stable output contracts. Required v1 inputs:

- Plain text and Markdown.
- Source code with file and line locators.
- JSON, JSONL, YAML, TOML, and CSV.
- PDF text by page when a supported parser is installed.
- DOCX paragraphs, headings, tables, and cells.
- XLSX sheets, ranges, formulas, and displayed values.
- PPTX slide, shape, and notes text.
- Safe ZIP/TAR inventory and allowlisted extraction.

Required deterministic operations:

- MIME/type detection.
- Size and archive limits.
- Encoding normalization.
- Stable content hashes.
- Format-aware locators.
- Stable rule-based chunking.
- Exact duplicate removal.
- Rule-based secret classification/redaction.
- Token estimates using the configured tokenizer.
- Explicit context-budget truncation.
- Artifact persistence for extracted content and indexes.

Semantic ranking, OCR interpretation, and entailment are model-assisted and must be labeled as such. Deterministic lexical/BM25 ranking may be added as a verified capability.

Acceptance:

- Repeated extraction produces identical IDs, hashes, chunks, and locators.
- Unsafe archives and oversized inputs fail closed.
- Secrets do not appear in model-ready context artifacts.
- Truncation records exactly what was excluded and why.

### 14.6 Cost and resource accounting (`CAP-10`)

Add distinct ledgers:

- `ResourceLedger`: wall time, CPU time, peak RSS, disk bytes, process count, output bytes, and model-session occupancy.
- `TokenLedger`: prompt, completion, cached, reasoning where supplied, and tokenizer-estimated counts.
- `CostLedger`: optional configurable monetary rates for remote providers; local execution may record zero monetary cost while preserving resource use.

Required semantics:

- Reserve before an operation with a hard ceiling.
- Reject before side effects if the reservation cannot fit.
- Commit actual measured usage after successful completion.
- Release reservation on failure, cancellation, or expired lease.
- Fence late commits.
- Reconcile estimates and actuals with explicit warning thresholds.
- Persist pricing/rate-table version with every calculated cost.
- Never infer a monetary claim when no configured rate exists.

Acceptance:

- Two concurrent reservations cannot jointly exceed the ceiling.
- Retries are accounted as separate attempts.
- Cancellation releases reservations exactly once.
- Local and remote usage remain distinguishable.
- Ledger arithmetic uses decimal-safe representations and property tests.

### 14.7 Cache and incremental execution (`CAP-13`)

Define a versioned cache fingerprint containing:

- Input content hashes.
- Work-packet and acceptance-criteria hashes.
- Effective policy hash.
- Tool and runtime versions.
- Model/profile/quantization/template fingerprint when model-sensitive.
- Dependency output hashes.
- Output schema version.

Required semantics:

- `completed` and `cached` have a shared success predicate where appropriate.
- Cache hit returns equivalent evidence and provenance to fresh execution.
- Changed dependency output invalidates descendants.
- Changed policy invalidates security-sensitive entries.
- Changed tool/model/schema invalidates affected entries.
- Corrupt entries are quarantined, not repaired in place.
- Every reuse and invalidation records a reason.
- Size/age policy supports deterministic LRU eviction.

Acceptance:

- Identical runs produce equivalent accepted outputs.
- Targeted changes reuse unaffected branches only.
- Corruption cannot become a successful hit.
- Cached results cannot bypass current acceptance or policy checks.

### 14.8 Observability and operations (`CAP-14`)

Treat observability as a required cross-cutting feature, not optional logging.

Every operation emits:

- Run, task, attempt, parent, and trace IDs.
- Start/end timestamps and duration.
- Lifecycle transitions.
- Policy decision references.
- Capability and tool IDs.
- Model session/profile where applicable.
- Resource, token, and cost deltas.
- Artifact references.
- Outcome and normalized error class.

Required operational capabilities:

- Structured JSON log output.
- SQLite event query and export.
- Health and readiness checks.
- Queue, active lease, process, memory, and model-session status.
- Stuck worker and orphan process detection.
- Configured log/artifact retention and cleanup.
- Per-run trace export.
- Metric definitions documented with units and calculation inputs.

Acceptance:

- A run can be reconstructed from events without reading narrative logs.
- Missing mandatory events fail trace-completeness validation.
- Secrets are redacted before event persistence.
- Retention never deletes artifacts referenced by an unexpired manifest.
- Stuck-worker detection is tested with a controllable clock.

### 14.9 Acceptance and escalation mechanics (`CAP-15`)

Every `AcceptanceCriterion` declares one of:

- `deterministic`: evaluated entirely by a registered verifier.
- `model_assisted`: model proposes a result, deterministic code validates its structure/evidence.
- `frontier_review_required`: no automatic acceptance is allowed.

Every escalation declares:

- Trigger predicate.
- Severity.
- Owning role: operator, frontier orchestrator, security reviewer, or release reviewer.
- Evidence bundle requirements.
- Whether execution pauses, degrades, or terminates.
- Permitted resume action.

The system must escalate when:

- Requirements or interface meaning are ambiguous.
- A local agent requests broader paths, tools, network, or budget.
- More subsystems are implicated than allowed by the packet.
- Tests contradict acceptance criteria.
- Security or secret findings exceed threshold.
- A configured model repeatedly produces malformed output.
- Verification fails after the permitted repair count.
- An artifact or cache entry is corrupt.
- A critical capability lacks verified evidence.

No local model can mark `frontier_review_required` criteria accepted.

### 14.10 Capability parity requirements

For every externally useful verified capability:

- Python application-service invocation is mandatory.
- CLI JSON input/output is mandatory unless the operation is internal-only.
- MCP exposure is mandatory when an orchestrator benefits from invoking it directly; otherwise the high-level MCP workflow names the internal capability in evidence.
- All interfaces return the same domain result and normalized error classification.
- Parity tests compare serialized results from Python, CLI, and MCP.

### 14.11 Capability release gate

Version 0.1.0 cannot be released until:

```text
all declared v1 capabilities have stable IDs
all stable IDs resolve to real implementation services
all implemented capabilities have permission and side-effect metadata
all verified capabilities have success and failure tests
all mutating capabilities have policy, timeout, and idempotency tests
all externally useful capabilities have interface parity evidence
all capability artifacts and evidence types validate against schemas
all deferred and unsupported capabilities are visible and documented
the generated catalog matches the committed manifest
```

CI command:

```bash
uv run agent-substrate capabilities verify --require-v1-complete
```

The release report publishes coverage by category, capability status, interfaces, and test evidence. The phrase “all 15 categories are on tap” may be used only when this gate passes.

## 15. Delivery phases

Each phase begins with failing tests where behavior is being introduced, ends with a full gate, updates documentation, and lands as one reviewable commit.

### Phase 0 — Repository foundation

Deliver:

- Project metadata, Apache-2.0 license, README, AGENTS.md, contribution and security policy.
- Python package skeleton and import-boundary test.
- Locked development environment.
- CI for Python 3.12, tests, Ruff, mypy, package build, and clean install.
- ADR template and implementation log.

Exit gate:

- Empty package installs from wheel.
- CLI prints version and doctor skeleton.
- CI is green on the initial commit.

### Phase 1 — Contracts and pure lifecycle

Deliver:

- All v1 domain contracts and generated JSON Schemas.
- Run/task state machines, transition guards, cancellation, retry policy, leases, and idempotency semantics.
- Property tests for illegal transitions and duplicate operations.

Exit gate:

- Contracts round-trip without information loss.
- Invalid paths, commands, enum values, and transitions fail closed.
- State core imports no adapter package.

### Phase 2 — Persistence and artifacts

Deliver:

- SQLite migrations and repositories.
- Structured event store.
- Content-addressed artifact store, atomic writes, manifests, and checksums.
- Crash/recovery and corruption/quarantine tests.

Exit gate:

- Interrupted operations resume to a valid state.
- Corrupted artifacts are rejected.
- Replayed idempotency keys return the original result.

### Phase 2A — Cache and incremental execution

Deliver:

- Versioned cache fingerprints covering inputs, contracts, policy, tools, models, dependencies, and output schemas.
- Cache lookup, successful-hit equivalence, corruption quarantine, LRU retention, and explicit reuse/invalidation reasons.
- Dependency-descendant invalidation and unaffected-branch reuse.
- Cache provenance preserved in handoffs, artifacts, and acceptance results.

Exit gate:

- Identical fresh and cached runs are behaviorally equivalent.
- Changed inputs, policies, tools, models, dependencies, and schemas invalidate only affected entries.
- Corrupt entries cannot become successful hits.
- Current policy and acceptance checks still run against cached results.

### Phase 3 — Deterministic executors

Deliver:

- Repository inventory, Git diff/status, filesystem, structured subprocess, test/lint/build, package, security scan, and artifact executors.
- Output caps, timeouts, process-tree cleanup, and structured evidence.
- CLI commands for each executor through application services.

Exit gate:

- No executor requires an LLM.
- Commands use argv arrays by default.
- Forbidden paths, commands, and output overflow are demonstrably contained.

### Phase 3A — Mechanical source transformations

Deliver:

- Transformation protocol with plan, check, apply, verify, and bounded rollback behavior.
- Adapters for repository-configured formatting, import sorting, lint autofix, symbol rename, codemods, generated-code refresh, and exact guarded substitutions.
- Dry-run diff prediction, path/diff ceilings, and post-transformation verification.
- Capability records and honest unsupported-language behavior.

Exit gate:

- Predicted and actual affected paths agree.
- Transformations cannot escape write grants.
- Failed verification leaves the source checkout unchanged and the isolated workspace inspectable.
- Every supported adapter has success, no-op, malformed input, timeout, and out-of-scope tests.

### Phase 3B — Data ingestion and context preparation

Deliver:

- Declared adapters for text, Markdown, source, structured data, PDF, DOCX, XLSX, PPTX, and safe archives.
- Stable hashes, locators, chunk IDs, deterministic chunking, duplicate removal, secret redaction, token estimates, and explicit truncation reports.
- Extracted-content and index artifacts.
- Optional verified lexical/BM25 retrieval capability; semantic operations remain labeled model-assisted.

Exit gate:

- Repeated ingestion yields identical deterministic outputs.
- Unsupported/missing parser dependencies degrade honestly.
- Unsafe archives, traversal, oversize inputs, and secret leakage fail closed.
- Context-budget exclusions are persisted and explainable.

### Phase 4 — Policy and workspace isolation

Deliver:

- Policy compiler and permission profiles.
- Worktree/temporary workspace lifecycle.
- Path, command, environment, network, and resource controls.
- Pre/post execution enforcement and audit records.
- Threat model and adversarial tests.

Exit gate:

- Inspect-only cannot mutate.
- Test-author cannot edit production paths.
- Secret fixtures never enter model context or published artifacts.
- Symlink and traversal attacks fail.

### Phase 4A — Cost and resource accounting

Deliver:

- Resource, token, and optional monetary cost ledgers.
- Thread-safe pre-operation reservations, ceilings, actual commits, releases, reconciliation, and rate-table versioning.
- Per-run, task, attempt, model-session, and capability accounting.
- Late-commit fencing and decimal-safe monetary arithmetic.

Exit gate:

- Concurrent reservations cannot exceed configured ceilings.
- Failures, retries, cancellation, timeout, and late completion account exactly once.
- Unknown rates never produce invented monetary values.
- Every accepted handoff identifies its measured resource and token usage.

### Phase 5 — CLI and MCP surface

Deliver:

- Stable CLI JSON mode.
- MCP stdio server with the ten public tools.
- Artifact-resource reading with bounded excerpts.
- Per-tool approval metadata and timeouts.
- Protocol tests and golden schemas.

Exit gate:

- CLI and MCP produce equivalent domain results.
- MCP never returns unbounded output.
- Public tool inventory matches the documented allowlist exactly.

### Phase 6 — Local model manager

Deliver:

- Model registry, profiles, fit planner, supervisor, backend interfaces, health checks, drain/stop, and resource telemetry.
- Fake backend capable of simulating slow start, malformed output, timeout, crash, and ignored cancellation.
- Operator-only backend smoke commands.

Exit gate:

- Only one large profile is resident under default policy.
- Switching profiles terminates the prior process and records evidence.
- A hung backend cannot keep a valid completion lease.
- CI requires no model download.

### Phase 7 — Local-agent runner and handoffs

Deliver:

- Prompt renderer, bounded context builder, tool grants, execution loop, completion guard, deterministic acceptance gates, handoff builder, and handoff validator.
- Workflows for inspect, regression-first, bounded patch, independent review, docs-only, and verification-only work.
- Fixture agents covering success, escalation, policy violation, malformed tool call, timeout, and late completion.

Exit gate:

- Agents cannot widen scope or alter acceptance criteria.
- Handoffs distinguish completed, accepted, rejected, and escalation states.
- All factual handoff metadata comes from system evidence, not model narration.

### Phase 8 — Codex plugin, skills, and hooks

Deliver:

- Installable plugin manifest and local marketplace development entry.
- MCP server wiring.
- Four concise skills.
- Pre-tool and post-tool hooks.
- Installation, enablement, approval, restart, and troubleshooting documentation.

Exit gate:

- A fresh Codex installation can install the plugin and invoke read-only tools.
- Mutation tools respect approval configuration.
- Hooks block a deliberately out-of-scope packet.
- Generic MCP clients remain fully supported without the plugin.

### Phase 9 — Historical replay and token evaluation

Deliver:

- Curated replay cases from Universal Orchestrator: reconnaissance, tests, provider fixtures, security scans, cost ledger, concurrency harness, docs, and package validation.
- Frontier-only baseline capture.
- Delegated workflow capture.
- Comparison report for final diff quality, defects, frontier tokens, local tokens, latency, retries, and human findings.
- Completed structured observability surface: events, traces, metrics, health/readiness, stuck-worker detection, retention, and run reconstruction.
- Generated 15-category capability catalog and interface-parity report.

Exit gate:

- No accepted delegated result has more severity-weighted defects than baseline.
- Token measurement is reproducible and methodology is documented.
- Any claimed savings are measured, not estimated.
- Every run reconstructs from structured events and passes trace-completeness validation.
- `capabilities verify --require-v1-complete` passes for all declared v1 capabilities.

### Phase 10 — Release hardening

Deliver:

- Version `0.1.0` package and release notes.
- Fresh-machine installation test.
- Backup/restore and migration documentation.
- Operations runbook and incident procedures.
- Complete review disposition ledger.

Exit gate:

- No unresolved P0/P1 finding.
- Clean install, upgrade, run, cancellation, recovery, and uninstall paths pass.
- Repository is clean and all release artifacts are checksummed.

## 16. Commit strategy

Recommended commits:

1. `Initialize agent substrate repository`
2. `Define versioned execution contracts`
3. `Add durable lifecycle and idempotency core`
4. `Add artifact store and SQLite persistence`
5. `Add cache and incremental execution semantics`
6. `Add deterministic repository and process executors`
7. `Add bounded source transformation adapters`
8. `Add deterministic ingestion and context preparation`
9. `Enforce scoped execution policy`
10. `Add cost and resource accounting`
11. `Expose CLI and MCP interfaces`
12. `Add supervised local model lifecycle`
13. `Add bounded local agent execution`
14. `Package Codex plugin and enforcement hooks`
15. `Complete observability and capability catalog`
16. `Add historical replay and token evals`
17. `Harden and release agent substrate 0.1.0`

Do not combine several phases into one giant commit. Schema and migration changes must be independently reviewable.

## 17. Risk register

| Risk | Consequence | Mitigation |
| --- | --- | --- |
| Tool surface becomes too granular | Prompt/schema token growth and selection errors | Keep ten public tools; move primitives behind application services |
| MCP and CLI diverge | Inconsistent behavior and duplicated bugs | Both call identical application services; parity tests |
| Local agent rewrites requirements | Passing but incorrect implementation | Immutable acceptance criteria; scope enforcement; frontier acceptance |
| Model process fails to unload | Memory pressure and subsequent launch failure | Process-level supervision, force kill, release verification, telemetry |
| Raw logs reach frontier context | Token savings disappear | Artifact references, bounded excerpts, explicit on-demand reads |
| Security enforcement exists only in prompts | Easy bypass | Enforce in policy, workspace, executor, and artifact boundaries |
| Tests encode incomplete semantics | False confidence | Frontier-defined invariants, negative/mutation tests, independent review |
| Model profiles age quickly | Stale routing | Versioned external profiles and bake-off evals; no core model names |
| SQLite contention under concurrency | Lost progress or lock failures | WAL, busy timeout, short transactions, concurrency tests |
| Plugin coupling limits other clients | Product lock-in | MCP/CLI/Python are primary; plugin is a thin adapter |

## 18. Definition of done for v1

Version 0.1.0 is done only when:

- A frontier model can submit a versioned work packet through MCP.
- The system validates scope and policy before any side effect.
- Deterministic operations run without a model.
- The correct local model profile can be started, health-checked, used, drained, and unloaded.
- A bounded local agent can inspect or patch an isolated workspace without exceeding grants.
- Tests and acceptance gates run automatically.
- The system returns a compact, schema-valid handoff with verifiable artifact references.
- Cancellation, timeout, crash, client retry, and late completion are safely handled.
- Codex can install the plugin and use configured per-tool approvals.
- A generic MCP client and the CLI achieve equivalent results.
- Historical replay shows measured frontier-token reduction without a material quality regression.
- All documentation claims are backed by tests, commands, or artifacts.
- All 15 deterministic-work categories have declared v1 capability coverage.
- Every declared v1 capability has a stable ID, implementation service, permission/side-effect metadata, evidence contract, and test references.
- Mechanical transformations, ingestion/context preparation, resource/cost accounting, cache/incremental execution, and observability pass their dedicated exit gates.
- The generated capability catalog matches committed manifests and distinguishes `verified`, `deferred`, and `unsupported` honestly.
- `agent-substrate capabilities verify --require-v1-complete` passes through Python, CLI, and MCP parity tests.

## 19. First implementation action

Begin with Phase 0 only. Establish the package, contracts namespace, test/typing/lint/build gates, CI, ADR template, and repository guidance before implementing any executor or model integration. The first behavioral implementation should then be the pure state machine and work-packet validation from Phase 1; everything else depends on those semantics.
