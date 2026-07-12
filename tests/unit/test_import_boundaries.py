from __future__ import annotations

from pathlib import Path

from agent_substrate.boundaries import find_boundary_violations


def test_current_inner_layers_respect_import_boundary() -> None:
    source_root = Path(__file__).parents[2] / "src" / "agent_substrate"
    assert find_boundary_violations(source_root) == []


def test_boundary_checker_detects_a_temporary_deliberate_violation(tmp_path: Path) -> None:
    source_root = tmp_path / "agent_substrate"
    core = source_root / "core"
    core.mkdir(parents=True)
    illegal_import = "import agent_substrate.executors.subprocess\n"
    (core / "illegal.py").write_text(illegal_import, encoding="utf-8")

    violations = find_boundary_violations(source_root)

    expected = f"{core / 'illegal.py'}: forbidden import agent_substrate.executors.subprocess"
    assert violations == [expected]
