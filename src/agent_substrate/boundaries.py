"""Static dependency-boundary checks used by tests and CI."""

from __future__ import annotations

import ast
from pathlib import Path

INNER_PACKAGES = frozenset({"contracts", "core"})
FORBIDDEN_PREFIXES = frozenset(
    {
        "application",
        "artifacts",
        "executors",
        "interfaces",
        "local_agents",
        "model_runtime",
        "persistence",
        "policy",
        "verification",
        "workspace",
    }
)


def find_boundary_violations(source_root: Path) -> list[str]:
    """Return forbidden agent_substrate imports made by pure inner packages."""
    violations: list[str] = []
    for package in INNER_PACKAGES:
        package_root = source_root / package
        if not package_root.exists():
            continue
        for path in package_root.rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                module = _imported_module(node)
                if module is None:
                    continue
                first_part = module.removeprefix("agent_substrate.").split(".", 1)[0]
                if first_part in FORBIDDEN_PREFIXES:
                    violations.append(f"{path}: forbidden import {module}")
    return violations


def _imported_module(node: ast.AST) -> str | None:
    if isinstance(node, ast.Import):
        for alias in node.names:
            if alias.name.startswith("agent_substrate."):
                return alias.name
    if (
        isinstance(node, ast.ImportFrom)
        and node.module
        and node.module.startswith("agent_substrate.")
    ):
        return node.module
    return None
