# Agent Substrate

Agent Substrate is a local-first, model-neutral execution substrate for
bounded, deterministic operations. Its M1 walking skeleton is intentionally
small: contracts and lifecycle logic remain pure, while process execution,
storage, and capability packs are isolated at the edge.

## Development

```bash
uv sync --locked --all-extras
uv run pytest
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy src
uv build
uv run agent-substrate --version
uv run agent-substrate doctor
```

The supported runtime is Python 3.12. See `docs/implementation-plan.md` for
the binding delivery plan and `AGENTS.md` for repository rules.
