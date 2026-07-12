from __future__ import annotations

import json
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from agent_substrate.contracts.models import (
    CONTRACT_TYPES,
    RunStatus,
    TaskScope,
    ToolInvocation,
    WorkPacket,
)
from agent_substrate.core.lifecycle import (
    IdempotencyConflict,
    IdempotencyRegistry,
    IllegalTransition,
    transition,
)
from agent_substrate.packets import WORKFLOWS, scaffold, validate_work_packet


def test_all_contract_schemas_round_trip_the_six_packet_templates() -> None:
    assert len(CONTRACT_TYPES) == 22
    for workflow in WORKFLOWS:
        packet = WorkPacket.model_validate(scaffold(workflow))
        assert WorkPacket.model_validate_json(packet.model_dump_json()) == packet


def test_paths_shell_commands_and_unknown_enums_fail_closed() -> None:
    with pytest.raises(ValidationError, match="repository-relative"):
        TaskScope(read_paths=("../secrets",))
    with pytest.raises(ValidationError, match="never shell strings"):
        ToolInvocation(id="invocation", tool_id="tool", argv=("pytest; rm -rf /",))
    payload = scaffold("inspect")
    payload["workflow"] = "unknown"
    assert validate_work_packet(payload)["valid"] is False


@given(st.sampled_from(list(RunStatus)), st.sampled_from(list(RunStatus)))
def test_illegal_transitions_are_rejected(current: RunStatus, target: RunStatus) -> None:
    allowed = {
        (RunStatus.PENDING, RunStatus.RUNNING),
        (RunStatus.PENDING, RunStatus.CANCELLED),
        (RunStatus.RUNNING, RunStatus.CANCELLING),
        (RunStatus.RUNNING, RunStatus.COMPLETED),
        (RunStatus.RUNNING, RunStatus.FAILED),
        (RunStatus.CANCELLING, RunStatus.CANCELLED),
        (RunStatus.CANCELLING, RunStatus.FAILED),
        (RunStatus.FAILED, RunStatus.PENDING),
    }
    if (current, target) in allowed:
        assert transition(current, target) == target
    else:
        with pytest.raises(IllegalTransition):
            transition(current, target)


def test_duplicate_idempotency_replays_original_and_rejects_changed_payload() -> None:
    registry = IdempotencyRegistry()
    assert registry.execute("key", {"operation": "run"}, lambda: {"result": 1}) == {"result": 1}
    assert registry.execute("key", {"operation": "run"}, lambda: {"result": 2}) == {"result": 1}
    with pytest.raises(IdempotencyConflict, match="different payload"):
        registry.execute("key", {"operation": "other"}, lambda: {"result": 3})


def test_every_scaffold_validates_and_malformed_packets_have_repair_hints() -> None:
    for workflow in WORKFLOWS:
        assert validate_work_packet(scaffold(workflow))["valid"] is True
    malformed = [
        {"id": "x"},
        {**scaffold("inspect"), "scope": {"read_paths": ["../bad"], "write_paths": []}},
        {**scaffold("inspect"), "workflow": "not-a-workflow"},
        {**scaffold("inspect"), "policy": {"id": "p"}},
        {**scaffold("inspect"), "acceptance_criteria": []},
    ]
    reports = [validate_work_packet(value) for value in malformed]
    assert all(not report["valid"] and report["repair_hints"] for report in reports)
    assert len({report["repair_hints"][0]["field_path"] for report in reports}) >= 3


def test_generated_schemas_are_current() -> None:
    schema_dir = Path(__file__).parents[2] / "schemas"
    expected = sorted(contract.__name__ for contract in CONTRACT_TYPES)
    assert sorted(path.stem for path in schema_dir.glob("*.json")) == expected
    work_packet_schema = json.loads((schema_dir / "WorkPacket.json").read_text(encoding="utf-8"))
    assert work_packet_schema["title"] == "WorkPacket"
