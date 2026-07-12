"""Argv-only subprocess runner with containment-oriented Tier 1 controls."""

from __future__ import annotations

import os
import signal
import subprocess
from dataclasses import dataclass
from pathlib import Path


class ExecutorDenied(PermissionError):
    """An invocation exceeded its declared command or working-directory grant."""


class OutputLimitExceeded(RuntimeError):
    """A process produced more output than its declared resource budget."""


@dataclass(frozen=True)
class ExecutionEvidence:
    argv: tuple[str, ...]
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool = False
    output_truncated: bool = False


def run_argv(
    argv: tuple[str, ...],
    *,
    workspace: Path,
    allowed_commands: frozenset[str],
    timeout_seconds: float,
    output_limit: int,
) -> ExecutionEvidence:
    if not argv or argv[0] not in allowed_commands:
        raise ExecutorDenied("command is not allowlisted")
    resolved_workspace = workspace.resolve()
    if not resolved_workspace.is_dir():
        raise ExecutorDenied("workspace must be an existing directory")
    environment = {"PATH": os.environ.get("PATH", ""), "LANG": "C", "LC_ALL": "C"}
    process = subprocess.Popen(
        argv,
        cwd=resolved_workspace,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=False,
        start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout_seconds)
    except subprocess.TimeoutExpired:
        _terminate_process_group(process)
        stdout, stderr = process.communicate()
        return ExecutionEvidence(
            argv, process.returncode or -signal.SIGTERM, _decode(stdout), _decode(stderr), True
        )
    total = len(stdout) + len(stderr)
    if total > output_limit:
        _terminate_process_group(process)
        raise OutputLimitExceeded(f"process output exceeded {output_limit} bytes")
    return ExecutionEvidence(argv, process.returncode, _decode(stdout), _decode(stderr))


def repository_inventory(workspace: Path) -> dict[str, object]:
    root = workspace.resolve()
    files = sorted(
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and ".git" not in path.parts
    )
    return {"root": str(root), "files": files, "count": len(files)}


def _terminate_process_group(process: subprocess.Popen[bytes]) -> None:
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return


def _decode(value: bytes) -> str:
    return value.decode("utf-8", errors="replace")
