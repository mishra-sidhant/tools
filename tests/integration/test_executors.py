from __future__ import annotations

import sys
from pathlib import Path

import pytest

from agent_substrate.executors.runner import (
    ExecutorDenied,
    OutputLimitExceeded,
    repository_inventory,
    run_argv,
)


def test_executor_uses_argv_allowlist_and_bounded_evidence(tmp_path: Path) -> None:
    evidence = run_argv(
        (sys.executable, "-c", "print('ok')"),
        workspace=tmp_path,
        allowed_commands=frozenset({sys.executable}),
        timeout_seconds=2,
        output_limit=128,
    )
    assert evidence.exit_code == 0
    assert evidence.stdout == "ok\n"
    with pytest.raises(ExecutorDenied, match="allowlisted"):
        run_argv(
            ("sh", "-c", "echo unsafe"),
            workspace=tmp_path,
            allowed_commands=frozenset(),
            timeout_seconds=1,
            output_limit=8,
        )


def test_executor_contains_output_overflow_and_inventory_omits_git(tmp_path: Path) -> None:
    (tmp_path / "visible.txt").write_text("ok", encoding="utf-8")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "hidden").write_text("no", encoding="utf-8")
    with pytest.raises(OutputLimitExceeded, match="exceeded"):
        run_argv(
            (sys.executable, "-c", "print('x' * 1024)"),
            workspace=tmp_path,
            allowed_commands=frozenset({sys.executable}),
            timeout_seconds=2,
            output_limit=16,
        )
    assert repository_inventory(tmp_path)["files"] == ["visible.txt"]
