# Agent Substrate — Master Implementation Plan v2

Status: Proposed (supersedes v1 of 2026-07-12)
Target repository: `/Users/sidhantmishra/Code/tools`
Initial branch: `main`
Prepared: 2026-07-12

## 0. Changes from v1

1. Thirteen sequential phases restructured into **three milestones with an explicit cut line**. Value and hypothesis validation move first; infrastructure earns its place by serving a running workload.
2. **DocForge capability pack added (CAP-16, Section 12)**, absorbing the deterministic document-production toolkit inventoried from the book-production workflow. The substrate gains a capability-pack mechanism (ADR-009); the pack is the M1 tracer-bullet workload.
3. **Kill-criteria spikes added to M1** (S1 token-economics replay, S2 local-model bake-off) so the project can be stopped cheaply if the core hypothesis fails.
4. **Model-host process ownership resolved (ADR-008).** The undefined "daemon" from the v1 dependency diagram is replaced by detached model-host processes coordinated through SQLite; a full daemon is explicitly deferred.
5. **Security posture reframed honestly** into two tiers: v1 policy prevents accidents and honest-agent overreach; adversarial containment (OS sandbox, enforced network denial) is Tier 2 and deferred. The threat model must label every threat accordingly.
6. **Deferred below the cut line:** cache/incremental execution (CAP-13), the generated capability-catalog CI machinery (replaced by a hand-maintained table for v1), transform adapters beyond formatter + import sort, and broad-format ingestion before M3.
7. The Phase-9 statistical defect gate becomes a **published economics report**, not a release blocker.
8. "Mutation tests" renamed **fault-injection/corruption tests** (the v1 usage was not mutation testing in the `mutmut` sense).
9. Model names in profiles marked **illustrative defaults**; profiles are versioned config, never core code.
10. Public tool surface keeps ten tools but adds **per-workflow packet templates, a `packet scaffold` command, and repair-hint validation errors** to mitigate the operation-dispatch and packet-authoring failure modes.

## 1. Executive intent

Build a local-first, model-neutral execution substrate that frontier models and local models invoke through a stable MCP or CLI interface. The substrate performs deterministic control-plane work, runs bounded local-model agents, enforces permissions, persists evidence, and returns compact structured handoffs rather than raw logs.

The system is not another autonomous architect. Sol, Terra, Luna, or another frontier model remains responsible for decomposition, difficult semantic decisions, and final acceptance. This repository makes their decisions cheap and repeatable to execute.

The substrate hosts **domain capability packs**: self-contained toolkits (starting with DocForge for document production) that encode hard-won, previously memory-resident constraints as code the substrate can invoke, verify, and evidence.

The finished product provides four guarantees:

1. **Deterministic mechanics:** state transitions, permissions, process lifecycle, verification, accounting, artifacts, and handoffs are code-governed.
2. **Model neutrality:** local and remote orchestrators integrate through MCP, CLI, or a Python API without provider-specific logic in the core.
3. **Evidence over narration:** every operation produces machine-verifiable evidence with artifact references, hashes, commands, exit codes, and policy decisions.
4. **Bounded delegation:** local agents operate inside explicit read/write/tool/resource limits and escalate ambiguity rather than silently redefining the task.

## 2. Product boundary

### 2.1 In scope for v0.1.0 (M1 + M2 + M3)

- Typed work packets, acceptance criteria, evidence, handoffs, review findings, and run manifests.
- Durable task/run lifecycle with cancellation, retries, leases, idempotency, and recovery.
- Deterministic repository, filesystem, shell, Git, test, lint, build, packaging, security-scan, and artifact operations.
- Policy compilation and enforcement at dispatch, context, tool, filesystem, process, and commit boundaries (Tier 1 semantics — see Section 9).
- Content-addressed artifact storage and SQLite-backed run state.
- Local model registry, memory-fit planning, load/health/drain/unload lifecycle, and backend adapters.
- Bounded local-agent execution against approved work packets.
- Compact handoff generation and validation.
- CLI, Python API, and MCP interfaces over one application-service layer.
- **DocForge capability pack:** dual-target document rendering (PDF via ReportLab, DOCX via docx-js), shared design system, preflight linters, post-build verification, manifest renderer.
- Codex plugin packaging with skills, hooks, and MCP configuration.
- Replay/evaluation harness using representative Universal Orchestrator tasks, plus a published economics report.
- Hand-maintained capability table (`docs/CAPABILITIES.md`) with stable IDs across 16 categories.

### 2.2 Below the cut line (explicitly deferred)

- **Cache and incremental execution (CAP-13) in its entirety.** Fingerprinted dependency-invalidation caching is a build-system-scale project; the v1 workloads (agent runs, test executions) are side-effectful and rarely repeated identically. If revived post-v1, cache applies only to pure derivations (ingestion, inventory, context builds) — never verification runs.
- **Generated capability catalog and manifest-CI machinery.** v1 ships a hand-maintained table with stable IDs; generation, TOML manifests per category, and CI symbol/path validation are post-v1.
- Transform adapters beyond formatter invocation and import sorting (lint autofix, symbol rename, codemods, generated-code refresh, guarded substitutions).
- Ingestion beyond text, Markdown, source code, and JSON/JSONL/YAML/TOML/CSV until M3 (PDF/DOCX/XLSX/PPTX extraction and safe archives land in M3; BM25 retrieval is post-v1).
- A long-running daemon process (ADR-008 chooses detached model hosts + DB coordination for v1).
- Rust isolation helper; HTTP MCP transport; MLX-specific optimizations; macOS `sandbox-exec` / Endpoint Security integration.
- Replacing frontier-model architectural judgment; training/fine-tuning/quantizing models; multi-tenant hosting; distributed scheduling; Kubernetes/Temporal/Redis/brokers; graphical dashboards; automatic Git commit/push/merge/PR by local agents; arbitrary network access from local agents; semantic claims a test suite cannot support.

## 3. Engineering principles

1. **Pure core, impure edges.** Domain contracts and state transitions import no MCP, CLI, shell, model, or persistence implementations.
2. **No project-specific logic in core.** Domain toolkits ship as capability packs. Dependency is one-way: the substrate wraps a pack; a pack never imports the substrate.
3. **Kill criteria before construction.** The economic hypothesis is tested by spike before the investment that depends on it.
4. **One authoritative execution path.** CLI, MCP, tests, and Python callers invoke the same application services.
5. **Fail closed.** Missing policy, malformed packets, unknown tools, stale leases, and absent evidence block mutation or finalization.
6. **Least privilege per packet.** Access is granted by task, path, command, network, duration, and output limit.
7. **Artifacts by reference.** Large outputs are stored once and returned as bounded excerpts plus content-addressed references.
8. **Idempotent mutations.** Every mutating public operation requires a caller-stable idempotency key; replay with a different payload is a conflict error.
9. **Explicit versioning.** Contracts, database schema, artifacts, model profiles, policies, packs, and tool protocols carry versions.
10. **Observable state.** Every transition and side effect emits a structured event.
11. **No hidden model decisions.** Model selection and permissions are explainable from declared roles and profiles.
12. **Tests prove claims.** Every security, lifecycle, cost, or delivery claim receives a failing-first regression or fault-injection test. Claims the tests cannot support are not made.

## 4. Technology decisions

### 4.1 Implementation stack

- Python 3.12; `uv` for environment, locking, running, packaging.
- Pydantic v2 for runtime contracts and JSON Schema generation.
- SQLite in WAL mode for durable state.
- `asyncio` and `asyncio.subprocess` for supervision and cancellation.
- MCP Python SDK for the stdio server; pin after a compatibility spike.
- `pytest`, `pytest-asyncio`, Hypothesis, Ruff, mypy.
- `tomllib` for reading config; TOML writes through a small tested serializer.
- `psutil` only if native inspection proves insufficient in M2.
- **DocForge pack additionally requires:** ReportLab, pdf2image + poppler-utils, fontTools, Node + docx-js, headless LibreOffice. These are pack dependencies declared in `packs/docforge/bootstrap.sh`, never substrate-core dependencies.

### 4.2 Architecture decision records

Approve before dependent milestones:

- ADR-001: domain boundaries and dependency direction.
- ADR-002: SQLite state model and event persistence — **must decide** aiosqlite vs. thread-executor-per-connection, and the cross-process single-writer rule (busy-timeout semantics when CLI and MCP server run concurrently).
- ADR-003: artifact URI and content-addressing scheme.
- ADR-004: command execution and sandbox boundary (records the Tier 1/Tier 2 split from Section 9).
- ADR-005: local model process lifecycle and backend contract.
- ADR-006: MCP tool granularity and large-output policy.
- ADR-007: plugin/hooks enforcement versus core policy enforcement.
- **ADR-008: model-host process ownership.** v1 decision: model server processes run detached (own process group, pidfile, session row + lease in SQLite) so residency survives MCP client-session churn; any authorized client adopts, health-checks, drains, or stops a host via DB coordination. A supervising daemon is the deferred alternative; the ADR states the invariant either design must satisfy: *a model host is never orphaned and never outlives its lease unfenced.*
- **ADR-009: capability-pack contract.** What a pack provides (CLI entrypoints, capability records, verifier registrations, bootstrap, tests), what it may depend on (nothing in the substrate), and how the substrate discovers and wraps it.

## 5. Repository layout

```text
tools/
├── README.md
├── AGENTS.md
├── LICENSE                      # Apache-2.0
├── SECURITY.md
├── CONTRIBUTING.md
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .codex-plugin/plugin.json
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
├── packs/
│   └── docforge/                # Section 12; standalone, substrate-free
│       ├── bootstrap.sh
│       ├── identity.json
│       ├── pipeline/pdf/
│       ├── pipeline/docx/
│       ├── lint/
│       ├── verify/
│       ├── transforms/
│       ├── templates/
│       └── tests/
├── config/
│   ├── model-profiles/
│   ├── permission-profiles/
│   ├── workflows/
│   └── policies/
├── schemas/
├── migrations/
├── tests/
│   ├── unit/  integration/  security/  concurrency/
│   ├── fault_injection/  mcp/  fixtures/
├── evals/
│   ├── deterministic-tools/  handoff-quality/  model-routing/
│   ├── patch-discipline/  historical-replay/
├── examples/
│   ├── python-project/  typescript-project/  universal-orchestrator/
└── docs/
    ├── architecture.md
    ├── implementation-plan.md   # this file
    ├── CAPABILITIES.md          # hand-maintained v1 capability table
    ├── threat-model.md
    ├── contracts.md
    ├── tool-catalog.md
    ├── model-routing.md
    ├── operations.md
    └── integrations/
```

Dependency direction is mandatory and CI-enforced by an import-boundary test:

```text
contracts → core → application
                     ↓
  policy / workspace / executors / persistence / artifacts
                     ↓
        model_runtime / local_agents / verification
                     ↓
              CLI / MCP / plugin

packs/*  ← invoked by executors as external CLIs; import nothing from src/
```

## 6. Domain contracts

### 6.1 Required v1 types

`WorkPacket`, `TaskScope`, `AcceptanceCriterion`, `EscalationRule`, `ExecutionPolicy`, `PermissionGrant`, `ResourceBudget`, `ModelRole`, `ModelProfile`, `ToolDescriptor`, `ToolInvocation`, `CommandEvidence`, `FileEvidence`, `PatchEvidence`, `AcceptanceResult`, `Handoff`, `ReviewFinding`, `RunRecord`, `TaskRecord`, `LeaseRecord`, `StructuredEvent`, `ArtifactDescriptor`, `RunManifest`.

### 6.2 Contract invariants

- IDs are opaque, stable strings generated once. Timestamps are UTC RFC 3339.
- Paths are repository-relative after canonicalization; public contracts never accept unresolved `..` traversal.
- Commands are structured argv arrays, never shell strings, unless a policy explicitly authorizes a shell.
- Every acceptance criterion declares a machine-checkable evaluator or `frontier_review_required`.
- Every write grant is narrower than or equal to the read grant.
- `completed` does not mean `accepted`; acceptance is a separate frontier or deterministic gate.
- Handoffs contain artifact references and bounded excerpts, not unbounded stdout.
- Unknown enum values fail validation until a schema migration explicitly accepts them.

### 6.3 Versioning

- All public contracts begin at `schema_version = "1.0"`.
- JSON Schemas are generated from runtime models and committed to `schemas/`; CI fails on drift.
- Migrations are append-only and independently tested.

### 6.4 Packet authoring ergonomics

Twenty-two composable types are too heavy a surface for reliable free-form authoring by an orchestrating model. Therefore:

- Each of the six workflows (Section 11) ships a **packet template** the frontier model fills by slot rather than composes.
- `agent-substrate packet scaffold <workflow>` emits a valid skeleton.
- `validate_work_packet` returns machine-readable **repair hints** (field path, violated constraint, suggested fix), not bare rejections.

## 7. Public tool surface

Ten public MCP tools; internal primitives stay behind application services:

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

**Dispatch-risk mitigation:** `run_verified_operation` multiplexes many operations behind one `operation` field, which relocates tool-selection errors into a nested enum. Mitigation: operations are grouped per workflow template, each template documents its legal operations inline, and eval `deterministic-tools/` measures dispatch accuracy per frontier client. If measured dispatch error exceeds threshold, split into workflow-shaped tools within the same ten-tool budget.

Administrative model lifecycle stays in the CLI:

```text
agent-substrate models list|status|verify <profile>|load <profile>|unload
agent-substrate runs inspect <run-id>
agent-substrate artifacts verify <run-id>
agent-substrate packet scaffold <workflow>
agent-substrate capabilities list|show <id>
```

### 7.1 MCP result rules

Every MCP result returns `schema_version`, operation/run/task ID, status, a summary under a strict character ceiling, policy decision, acceptance summary, artifact references, and escalation flags. Full logs, diffs, repository maps, test reports, rendered documents, and manifests are MCP resources or content-addressed artifacts read only on demand. MCP never returns unbounded output.

## 8. Persistence and artifact design

### 8.1 Runtime home

```text
<workspace>/.agent-substrate/
├── state.sqlite3
├── runs/<run-id>/
├── artifacts/sha256/<prefix>/<digest>
├── workspaces/<task-id>/
├── logs/
└── quarantine/
```

`AGENT_SUBSTRATE_HOME` selects an alternate location.

### 8.2 SQLite requirements

- WAL mode, configured busy timeout, foreign keys on, explicit transactions for state transitions and idempotency records.
- Tables: runs, tasks, attempts, leases, events, artifacts, idempotency keys, model sessions, policy decisions, handoffs.
- No large stdout or binary content in SQLite; artifact metadata and digests only.
- **Multi-process rule (per ADR-002/008):** concurrent CLI and MCP processes are supported writers; all mutations go through short transactions with lease fencing; crash-recovery tests cover every transaction boundary used in execution, including a writer killed mid-transaction while a second process holds an active lease.

### 8.3 Artifact protocol

- URI form `artifact://sha256/<digest>`; atomic write to temp path, fsync where material, hash, rename.
- Metadata: media type, size, producer, run/task, created time, sensitivity, schema version.
- Secret scanner runs before artifacts become model-readable.
- Run finalization writes a manifest and checksum ledger covering every retained artifact; retention never deletes artifacts referenced by an unexpired manifest.

## 9. Policy and security model

### 9.1 Two-tier honesty

**Tier 1 (v0.1.0):** prevention of accidents and honest-agent overreach. Path canonicalization and grant checks, argv-only execution, environment stripping, command and tool allowlists, output caps, timeouts, process-tree cleanup, lease fencing, secret scanning.

**Tier 2 (deferred):** adversarial containment. OS-level sandboxing (`sandbox-exec`/Endpoint Security or a Rust helper) and enforced network denial for spawned processes.

The distinction matters because Tier 1 checks live in Python and **cannot contain a child process**. A project command (`pytest`, a build tool) runs with full user privileges; a poisoned repository — prompt injection in source or test output is on the threat list — can act during a "verification-only" run regardless of path policy. Until Tier 2 lands, the threat model classifies each threat as **prevented / detected / deferred-with-residual-risk**, and prompt-injection-driven exfiltration by executed project code is *detected at best, not prevented*. Documentation must never imply otherwise. Network denial in v1 is best-effort (stripped proxy env, documented residual risk), not enforcement.

### 9.2 Enforcement boundaries

Policy is checked independently at: packet validation; workspace/context preparation; model selection and launch; tool invocation; filesystem mutation; process execution; artifact publication; handoff acceptance.

### 9.3 Permission profiles

`inspect-only`, `test-author`, `patch-bounded`, `reviewer`, `verification-only`, `docs-only` — semantics as in v1. DocForge adds `render-only`: read manuscript sources and pack config, write only to the designated output directory, run only pack-allowlisted commands.

### 9.4 Threats to address before v1

Prompt injection in repository files and test output; secret leakage into prompts/logs/artifacts/handoffs; path traversal and symlink escape; command injection through shell strings; archive traversal and decompression bombs; stale or forged work packets; local models issuing tool calls outside grant; late completion after timeout/cancellation; artifact reference substitution; duplicate mutation after client retry; process leaks after model switching; unbounded output exhausting memory or context. Each carries a Tier classification in `threat-model.md`.

## 10. Local model runtime

### 10.1 Backend contract

Each backend implements `verify_installation()`, `inspect_model(profile)`, `estimate_memory(profile, context)`, `start(profile, resource_budget)`, `health(session)`, `invoke(session, request)`, `drain(session, deadline)`, `stop(session, force_after)`, `verify_released(session)`. Configurable command adapters for llama.cpp, MLX, Ollama, and generic OpenAI-compatible endpoints; no backend inference libraries in core.

### 10.2 Model profiles (illustrative defaults — versioned config, never core code)

- `quality-worker`: e.g. Qwen3.6-27B Q5_K_M.
- `throughput-worker`: e.g. Qwen3.6-35B-A3B Q4/Q5_K_M.
- `patch-specialist`: e.g. Devstral Small 2 24B Q6_K.
- `independent-reviewer`: e.g. GLM-4.7-Flash Q5_K_M.
- `structured-worker`: e.g. gpt-oss-20b MXFP4.
- `tiny-tool-router`: optional 1–2B tool profile.

No model files are committed; profiles reference operator-managed paths or backend identifiers. Spike S2 (Section 15) validates the roster before M2 investment; the bake-off eval re-validates on profile change.

### 10.3 Lifecycle rules

One large model resident by default; batch tasks by role to minimize churn; terminate the server process to guarantee unload; health check after start and before assignment; drain before normal stop; force kill after bounded grace; confirm process exit and memory recovery; fence all completion commits with an active lease; record load time, warm-up, peak memory, tokens/second, stop outcome. Model hosts run detached per ADR-008 and survive MCP client-session end; a hung host cannot keep a valid completion lease.

## 11. Local-agent execution

### 11.1 Sequence

validate packet → compile policy → create isolated workspace → build bounded context → select model profile → start/reuse healthy model session → launch agent with tool grants → execute until completion/escalation/timeout → run deterministic acceptance gates → build and validate handoff → persist evidence → clean or retain workspace by policy.

### 11.2 Constraints

The system prompt includes objective, scope, invariants, forbidden actions, required return schema, and escalation conditions. The agent never receives secrets by default; cannot change acceptance criteria; cannot widen path or tool grants; cannot commit or merge; stops when ambiguity matches an escalation rule. Its narrative is non-authoritative; filesystem and command evidence are authoritative.

### 11.3 Workflows

Six shipped workflows, each with a packet template: inspect, regression-first, bounded patch, independent review, docs-only, verification-only.

## 12. DocForge capability pack (CAP-16: Document production)

### 12.1 Origin and purpose

Distilled from the book-production pipeline, where the same toolchain was rebuilt every container session and its hardest-won constraints lived only in model memory. DocForge moves those constraints into code that cannot be forgotten or misapplied, and gives the substrate its first real, fully deterministic workload.

### 12.2 Two consumers, one hard rule

1. **Claude.ai container sessions:** `git clone` + `bootstrap.sh`, then invoke pack CLIs directly. The pack must be fully operational with zero substrate code present.
2. **The substrate:** wraps each pack CLI as a verified operation with policy, evidence, and artifact capture, under the `render-only` profile.

Hard rule (ADR-009): **the pack never imports the substrate.** Dependency is strictly one-way.

### 12.3 Pack layout

```text
packs/docforge/
├── bootstrap.sh          # reportlab, pdf2image, poppler, fontTools, npm docx,
│                         # font checks — one shot, idempotent
├── identity.json         # single design-system source of truth
├── pipeline/pdf/         # ReportLab framework
│   ├── framework.py      # ReportDocTemplate, geometry, header/footer, sections
│   ├── styles.py         # h1–h4/body/caption hierarchy (terracotta/slate/serif)
│   ├── flowables.py      # PullQuote, InscriptionBox, SectionDivider
│   ├── fonts.py          # registration + environment-aware substitution
│   ├── cover.py          # parameterized cover (series, title, subtitle, epigraph)
│   ├── toc.py            # notify-hook TOC wiring
│   ├── tables.py         # house-style table factory
│   └── timeline.py       # parameterized date-span figure renderer
├── pipeline/docx/
│   ├── build.js          # orchestrator: content modules → Document → .docx
│   ├── housestyle.js     # HeadingLevel-based styles, fonts, colors, spacing
│   ├── tables.js         # table factory (see encoded invariants)
│   ├── numbering.js      # LevelFormat.BULLET numbering reference
│   ├── pullquote.js      # left-bordered quote paragraphs matching PDF pipeline
│   ├── sections.js       # cover, TableOfContents, header/footer, page breaks
│   └── sanitize.js       # mandatory text pass-through (see encoded invariants)
├── lint/                 # preflight — run on source before any build
│   ├── tail_lint.py      # closing `];` + module.exports present in every module
│   ├── glyph_check.py    # fontTools cmap coverage for every manuscript codepoint
│   ├── palette_audit.py  # hex values outside identity.json are flagged
│   ├── anachronism.py    # blacklist scan with suggested period alternatives
│   ├── register_tags.py  # [ATTESTED]/[RECONSTRUCTED]/[NOVELISTIC] presence
│   ├── length_estimate.py# word count → projected pages per section
│   └── config/           # anachronisms.toml, tag rules — project-editable data
├── verify/               # post-build — run on the artifact
│   ├── build_runner.py   # executes builds, parses errors → pass/fail + line
│   ├── soffice_convert.py# headless LibreOffice docx→PDF wrapper (sandbox-safe
│   │                     #   invocation; AF_UNIX/seccomp gotcha encoded)
│   ├── rasterize.py      # pdf2image page-image loop
│   ├── page_anomaly.py   # blank/near-empty pages, margin collisions (pixel heuristics)
│   ├── page_report.py    # expected vs actual pages; TOC numbers vs real headings
│   └── normalize_hash.py # strip zip/PDF timestamps → stable content hash
├── transforms/
│   ├── manifest_render.py# KEYSTONE: typed blocks → either pipeline (see 12.5)
│   ├── md_tables.py      # markdown tables → table-factory input structure
│   └── extractors.py     # timelines/tables/heading trees from finished dossiers
├── templates/            # content-module schema + example modules
├── environment.py        # verifier: fonts registered, poppler present,
│                         # node/docx versions, output dirs writable
└── tests/                # incl. the two-page dummy-dossier smoke fixture
```

### 12.4 Encoded invariants

These rules previously survived only as model discipline. Each becomes a code path with a test that fails when the rule is bypassed:

1. **DXA width rule (docx):** tables require explicit `columnWidths` **plus** per-cell DXA widths; the table factory is the only construction path and applies both unconditionally.
2. **Shading rule (docx):** cell shading uses `ShadingType.CLEAR` with `fill`; the factory forbids other shading types.
3. **TOC rule (docx):** heading styles are created via the `HeadingLevel` enum, or `TableOfContents` silently breaks; `housestyle.js` is the only style source.
4. **Bullet rule (docx):** bullets render only through the `numbering` reference with `LevelFormat.BULLET`; `numbering.js` owns it.
5. **Run-content rule (docx):** no `\n` inside a `TextRun`; `sanitize.js` splits on newlines and strips blacklisted characters, and every text path flows through it — the rule is structurally unbypassable.
6. **Glyph rule (both):** the ▶/□ blacklist generalizes to a fontTools cmap check of every manuscript codepoint against the embedded fonts; unrenderable glyphs fail lint, never appear as boxes in render.
7. **Font substitution rule:** `identity.json` declares font *intents*; `fonts.py` resolves per environment (Liberation as the container's Georgia substitute; native fonts on macOS).
8. **Tail rule:** every content module ends with its closing `];` and exports; tail-lint kills the recurrent str_replace-dropped-tail failure mode (~15 lines of code).
9. **Reproducibility rule:** PDF builds set ReportLab invariant mode; DOCX hashes are computed post-normalization (zip timestamps stripped) so repeated builds from identical input are hash-stable.

### 12.5 Manifest renderer (keystone)

A typed content-block format — heading, body, pullquote, table, figure, timeline — rendered to house-style output by **both** pipelines. Once it exists, the PDF and DOCX frameworks collapse behind one data format: content modules become generatable and validatable data rather than hand-written JS/Python, and the file-truncation class of failures disappears. The markdown-table normalizer feeds drafted tables into the same structure. Delivered in M2; the M1 port runs the pipelines in their current module-based form first.

### 12.6 Substrate integration

- Each pack operation is a capability record under CAP-16 (`docforge.lint.all`, `docforge.build.pdf`, `docforge.build.docx`, `docforge.convert.pdf`, `docforge.verify.render`, `docforge.render.manifest`, …) in `docs/CAPABILITIES.md`.
- Preflight linters and post-build verifiers register as **deterministic acceptance evaluators** (CAP-15): a dossier packet's acceptance criteria are literally `docforge.lint.* pass` + `docforge.verify.* pass`.
- Rendered documents, rasterized pages, and lint reports persist as content-addressed artifacts; handoffs reference them.
- Under the substrate, the standalone delivery step is superseded by the artifact store; the pack keeps a minimal `deliver` command for container use only.

### 12.7 Pack exit gates

- `bootstrap.sh` from a clean environment to green `environment.py` verification in one invocation.
- The two-page dummy dossier passes lint → build (PDF + DOCX) → convert → rasterize → verify end to end with **zero model involvement**.
- Every encoded invariant (12.4) has a test that fails when the invariant is violated.
- Repeated builds from identical input produce identical normalized hashes.
- The pack runs standalone with no substrate import (CI-enforced).

## 13. Codex and generic integrations

- **Codex plugin:** `.codex-plugin/plugin.json`, `.mcp.json` to the local stdio server, four concise skills, pre-tool policy and post-tool audit hooks. Mutation tools default to approval; read/status tools auto-allowed; explicit allowlist. Reference docs as in v1 (developers.openai.com codex customization/plugins/hooks/config).
- **Other clients:** any MCP-capable frontier client uses the same server; non-MCP clients use CLI JSON mode; Python applications import the application services. Provider-specific formatting lives in client adapters, never in contracts.

## 14. Verification strategy

### 14.1 Test pyramid

Pure unit tests (contracts, transitions, policy, routing, accounting); property tests (path canonicalization, idempotency, state machines, serialization); integration tests (SQLite, filesystem, subprocess, Git, CLI, MCP, DocForge builds); security tests (traversal, injection, secrets, environment leakage, forbidden tools); concurrency tests (cancellation, stale leases, double completion, drain, late responses, cross-process writers); **fault-injection tests** (corrupted packets, manifests, artifacts, database rows, handoffs); fixture-backed model-runtime tests that never download or invoke a real model in CI; opt-in operator smoke tests per configured backend; historical replay evals.

### 14.2 Mandatory release commands (stable by end of M1)

```bash
uv sync --locked --all-extras
uv run pytest
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy src
uv build
uv run agent-substrate doctor
uv run agent-substrate evals run --offline
packs/docforge/bootstrap.sh --verify-only
```

### 14.3 Quality gates

Zero failing tests/lint/format/type checks; negative fixtures fail for the intended reason; wheel and sdist install clean; MCP lists exactly the ten public tools; no secret-shaped fixture reaches published artifacts; cancellation and timeout prevent late commits; idempotent replay produces no duplicate side effect; every public tool has schema, policy, unit, integration, and failure-path coverage; every documentation claim names its verifying test or command.

## 15. Capability model and milestones

### 15.1 Sixteen categories

The fifteen v1 categories (workflow/state, model lifecycle, permissions/isolation, repository inspection, mechanical transforms, build/test/validation, ingestion/context, tool execution, security/policy, accounting, handoffs, artifacts, cache *(deferred)*, observability, acceptance/escalation) plus **CAP-16: Document production**, delivered by DocForge.

For v0.1.0, coverage is recorded in a hand-maintained `docs/CAPABILITIES.md`: stable ID, category, status (`implemented | verified | deferred | unsupported`), service, CLI/MCP path, permission profile, side-effect class, and test references per capability. IDs never change meaning after release; renames use aliases. `implemented` without tests cannot be promoted to `verified`; only `verified` capabilities are advertised by default; deferred/unsupported remain queryable for honest discovery. The generated catalog, per-category TOML manifests, and CI symbol validation are deferred post-v1 — the table's honesty is enforced by review, its cheapness by being one file.

Interface parity applies to externally useful verified capabilities: Python service invocation mandatory; CLI JSON mandatory unless internal-only; MCP exposure where an orchestrator benefits; identical domain results and normalized errors across interfaces, proven by parity tests.

### 15.2 Milestone 1 — Walking skeleton and kill criteria

**Goal:** one real workload end to end, and the hypothesis tested, before heavy investment.

**Phase 0 — Foundation.** Project metadata, Apache-2.0, README, AGENTS.md, SECURITY/CONTRIBUTING, package skeleton, import-boundary test, locked env, CI (tests, Ruff, mypy, build, clean install), ADR template, implementation log. *Exit:* empty package installs from wheel; CLI prints version and doctor skeleton; CI green on first commit.

**Phase 1 — Contracts and pure lifecycle.** All v1 contracts + generated JSON Schemas; run/task state machines, transition guards, cancellation, retry policy, leases, idempotency; property tests for illegal transitions and duplicate operations; packet templates and `packet scaffold`. *Exit:* contracts round-trip losslessly; invalid paths/commands/enums/transitions fail closed; state core imports no adapter package; scaffolded packets validate.

**Phase 2 — Minimal persistence and artifacts.** SQLite migrations and repositories; structured event store; content-addressed artifact store with atomic writes, manifests, checksums; crash/recovery and corruption/quarantine tests; cross-process writer test. *Exit:* interrupted operations resume to a valid state; corrupted artifacts rejected; replayed idempotency keys return the original result.

**Phase 3 — Generic executors + DocForge v0.** Repository inventory, Git diff/status, filesystem, structured subprocess, test/lint/build executors with output caps, timeouts, process-tree cleanup, structured evidence; CLI per executor. DocForge port: bootstrap, `identity.json`, both pipelines in current module form, `environment.py`, tail-lint, build runner, soffice wrapper, rasterizer; pack wrapped as verified operations under `render-only`. *Exit:* no executor requires an LLM; argv-only by default; forbidden paths/commands and output overflow demonstrably contained; **the dummy dossier runs packet → lint → build → convert → rasterize → verify → handoff end to end through the CLI.**

**Spike S1 — Economics replay (manual, week 1–2, parallel).** Replay 3–5 representative Universal Orchestrator tasks by hand: frontier-only vs. sketched-delegation token counts. Crude is fine; the output is a number and a memo.

**Spike S2 — Local-model bake-off.** Run the candidate roster (10.2) against fixture tasks for bounded-patch discipline and structured-output compliance under the escalation protocol.

**Kill criteria (assessed at M1 exit, thresholds set in the S1 memo):** if S1 shows projected frontier-token savings below threshold, or S2 shows no candidate model reaches usable structured-output compliance, **stop before M2's model-runtime investment** — the substrate + DocForge remains independently valuable and the project re-scopes to deterministic-only.

### 15.3 Milestone 2 — Delegation hardening

**Phase 4 — Policy and workspace isolation.** Policy compiler, permission profiles, worktree/temp workspace lifecycle, path/command/environment/resource controls, pre/post enforcement, audit records, threat model with Tier classification, adversarial tests. *Exit:* inspect-only cannot mutate; test-author cannot edit production paths; secret fixtures never enter model context or published artifacts; symlink/traversal attacks fail; threat-model claims match Tier reality.

**Phase 5 — Accounting.** `ResourceLedger` (wall/CPU time, peak RSS, disk, process count, output bytes, session occupancy), `TokenLedger` (prompt/completion/cached/reasoning/estimated), optional `CostLedger` with versioned rate tables. Reserve-with-ceiling before operation; reject before side effects if reservation cannot fit; commit measured actuals; release on failure/cancel/expiry; fence late commits; decimal-safe arithmetic; never invent monetary values without a configured rate. *Exit:* concurrent reservations cannot exceed ceilings; failures/retries/cancellation/timeouts/late completion account exactly once; local vs. remote usage distinguishable.

**Phase 6 — Local model runtime.** Registry, profiles, fit planner, detached host supervision per ADR-008, backend adapters, health/drain/stop, resource telemetry; fake backend simulating slow start, malformed output, timeout, crash, ignored cancellation; operator-only smoke commands. *Exit:* one large profile resident under default policy; switching profiles terminates the prior process with evidence; a hung backend cannot keep a valid completion lease; a model host survives MCP client-session end and is adoptable; CI requires no model download.

**Phase 7 — Agent runner and handoffs.** Prompt renderer, bounded context builder, tool grants, execution loop, completion guard, deterministic acceptance gates, handoff builder/validator; the six workflows; fixture agents for success, escalation, policy violation, malformed tool call, timeout, late completion. *Exit:* agents cannot widen scope or alter acceptance criteria; handoffs distinguish completed/accepted/rejected/escalation; all factual handoff metadata comes from system evidence, not narration.

**Phase 8 — MCP surface and parity.** Stable CLI JSON mode; MCP stdio server with the ten tools; artifact-resource reads with bounded excerpts; per-tool approval metadata and timeouts; protocol tests and golden schemas. *Exit:* CLI and MCP produce equivalent domain results; MCP never returns unbounded output; public inventory matches the documented allowlist exactly.

**Phase 9 — DocForge completion.** Remaining linters (glyph coverage, palette audit, anachronism, register tags, length estimator), post-build verification (page anomaly, page report, normalized hashing), the manifest renderer and markdown-table normalizer, linters registered as deterministic acceptance evaluators. *Exit:* all pack exit gates (12.7) pass; a full dossier build is accepted purely by deterministic gates.

### 15.4 Milestone 3 — Ecosystem and economics

**Phase 10 — Codex plugin.** Installable manifest, local marketplace dev entry, MCP wiring, four skills, both hooks, install/enable/approve/restart/troubleshoot docs. *Exit:* fresh Codex install can add the plugin and invoke read-only tools; mutation tools respect approvals; hooks block a deliberately out-of-scope packet; generic MCP clients fully supported without the plugin.

**Phase 11 — Ingestion breadth and minimal transforms.** Adapters for PDF (text by page), DOCX (paragraphs/headings/tables/cells), XLSX (sheets/ranges/formulas/values), PPTX (slide/shape/notes), safe ZIP/TAR inventory with allowlisted extraction; stable hashes, locators, deterministic chunking, dedupe, rule-based redaction, token estimates, explicit truncation reports; DocForge extractors (`transforms/extractors.py`) ride on these adapters. Transforms: formatter invocation and import sorting only, with plan/check/apply/verify/rollback protocol, dry-run diff prediction, and ceilings; remaining adapters stay deferred and report `unsupported`. *Exit:* repeated ingestion yields identical deterministic outputs; unsafe archives/oversize inputs/secret leakage fail closed; missing parser dependencies degrade honestly; predicted and actual transform paths agree; failed verification leaves the checkout unchanged.

**Phase 12 — Observability sealing and replay evals.** Complete event/trace surface (IDs, transitions, policy references, capability/tool IDs, sessions, resource/token/cost deltas, artifact refs, normalized error classes); structured JSON logs; SQLite event query/export; health/readiness; stuck-worker and orphan detection with a controllable clock; retention rules; per-run trace export; documented metric definitions. Formal replay: curated UO cases, frontier-only baseline capture, delegated capture, and a **published economics report** — final diff quality, severity-weighted defects, frontier/local tokens, latency, retries, human findings, reproducible methodology. The report is a release artifact, not a statistical gate. *Exit:* every run reconstructs from structured events and passes trace-completeness validation; token measurement is reproducible; claimed savings are measured, never estimated.

**Phase 13 — Release hardening.** `0.1.0` package and notes; fresh-machine install test; backup/restore and migration docs; operations runbook and incident procedures; review disposition ledger; `docs/CAPABILITIES.md` finalized. *Exit:* no unresolved P0/P1; clean install/upgrade/run/cancel/recover/uninstall paths pass; repository clean; release artifacts checksummed.

## 16. Commit strategy

One reviewable commit per phase (schema and migration changes independently reviewable, never folded into feature commits):

1. `Initialize agent substrate repository`
2. `Define versioned execution contracts and packet templates`
3. `Add durable lifecycle, leases, and idempotency core`
4. `Add artifact store and SQLite persistence`
5. `Add deterministic executors`
6. `Port DocForge pack and wire verified operations`
7. `Enforce scoped execution policy`
8. `Add resource, token, and cost accounting`
9. `Add supervised local model lifecycle`
10. `Add bounded local agent execution and handoffs`
11. `Expose CLI and MCP interfaces with parity tests`
12. `Complete DocForge lint, verify, and manifest renderer`
13. `Package Codex plugin and enforcement hooks`
14. `Add ingestion adapters and bounded transforms`
15. `Complete observability and replay evals`
16. `Harden and release agent substrate 0.1.0`

## 17. Risk register

| Risk | Consequence | Mitigation |
| --- | --- | --- |
| Core hypothesis fails late | Months of sunk infrastructure | Spikes S1/S2 with kill criteria at M1 exit |
| Frontier model cannot author valid packets | Substrate unusable in practice | Per-workflow templates, `packet scaffold`, repair-hint validation, dispatch-accuracy eval |
| `run_verified_operation` dispatch errors | Wrong operations invoked | Workflow-grouped operations; measured accuracy; split into workflow tools if threshold exceeded |
| Tier 1 policy mistaken for containment | False security claims | Two-tier framing in ADR-004 and threat model; per-threat classification |
| Model host lifetime coupled to MCP session | Residency lost, orphaned processes | ADR-008 detached hosts, pidfile + DB lease, adoption tests |
| MCP and CLI diverge | Inconsistent behavior, duplicated bugs | Identical application services; parity tests |
| Local agent rewrites requirements | Passing but incorrect implementation | Immutable acceptance criteria; scope enforcement; frontier acceptance |
| Raw logs reach frontier context | Token savings disappear | Artifact references, bounded excerpts, on-demand reads |
| Tests encode incomplete semantics | False confidence | Frontier-defined invariants; negative and fault-injection tests; independent review |
| Model profiles age quickly | Stale routing | Versioned external profiles; bake-off evals; no core model names |
| SQLite contention across processes | Lost progress, lock failures | WAL, busy timeout, short transactions, lease fencing, cross-process tests |
| Pack couples to substrate | Container consumer breaks | One-way dependency rule, CI-enforced standalone check |
| Non-reproducible document builds | Verification gates flap | ReportLab invariant mode; normalized hashing; reproducibility tests |
| Plugin coupling limits other clients | Lock-in | MCP/CLI/Python primary; plugin is a thin adapter |
| Scope re-accretes above the cut line | v1 never ships | Section 2.2 changes require an ADR and a matching deferral |

## 18. Definition of done for v0.1.0

- A frontier model submits a versioned work packet through MCP, scaffolded from a workflow template.
- Scope and policy are validated before any side effect; deterministic operations run without a model.
- The correct local model profile can be started, health-checked, used, drained, and unloaded, and its host survives client-session churn.
- A bounded local agent inspects or patches an isolated workspace without exceeding grants; tests and acceptance gates run automatically.
- The system returns compact, schema-valid handoffs with verifiable artifact references; cancellation, timeout, crash, client retry, and late completion are safely handled.
- **DocForge:** the dummy-dossier smoke and a full dossier build pass every pack exit gate; every encoded invariant has a violation-detecting test; the pack runs standalone in a Claude container and wrapped under the substrate.
- Codex installs the plugin and respects per-tool approvals; a generic MCP client and the CLI achieve equivalent results.
- The economics report is published with reproducible methodology; all claimed savings are measured.
- `docs/CAPABILITIES.md` covers all 16 categories with stable IDs, honest statuses, and named tests; every documentation claim names its verifying test or command.
- The threat model's prevented/detected/deferred classifications match implemented reality.

## 19. First actions

Week 1: Phase 0, plus Spike S1 run by hand in parallel — the S1 memo sets the kill thresholds before any code depends on them. First behavioral implementation: the pure state machine and work-packet validation from Phase 1. First pack work: port `framework.py` and `build.js` verbatim into `packs/docforge/` before improving anything — working code first, refactors second.