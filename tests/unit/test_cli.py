from __future__ import annotations

import json
from pathlib import Path

from pytest import CaptureFixture

from agent_substrate.cli import main


def test_doctor_is_a_machine_readable_foundation_check(capsys: CaptureFixture[str]) -> None:
    assert main(["doctor"]) == 0
    output = capsys.readouterr().out
    assert json.loads(output) == {"stage": "foundation", "status": "ok", "version": "0.0.0"}


def test_inventory_cli_routes_to_the_shared_executor(
    tmp_path: Path, capsys: CaptureFixture[str]
) -> None:
    (tmp_path / "file.txt").write_text("x", encoding="utf-8")
    assert main(["executor", "inventory", str(tmp_path)]) == 0
    assert json.loads(capsys.readouterr().out)["files"] == ["file.txt"]


def test_offline_evals_cli_runs_the_fake_backend(capsys: CaptureFixture[str]) -> None:
    assert main(["evals", "run", "--offline"]) == 0
    assert json.loads(capsys.readouterr().out)["score"] == 3
