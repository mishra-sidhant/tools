"""Workflow packet templates, scaffolding, and repair-hint validation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from pydantic import ValidationError

from agent_substrate.contracts.models import WorkPacket

WORKFLOWS = (
    "inspect",
    "regression-first",
    "bounded-patch",
    "independent-review",
    "docs-only",
    "verification-only",
)


def scaffold(workflow: str) -> dict[str, Any]:
    if workflow not in WORKFLOWS:
        raise ValueError(f"unknown workflow: {workflow}")
    template = Path(__file__).parents[2] / "config" / "workflows" / f"{workflow}.json"
    return cast(dict[str, Any], json.loads(template.read_text(encoding="utf-8")))


def validate_work_packet(payload: dict[str, Any]) -> dict[str, Any]:
    try:
        packet = WorkPacket.model_validate(payload)
    except ValidationError as error:
        hints = []
        for item in error.errors(include_url=False):
            path = ".".join(str(part) for part in item["loc"])
            hints.append(
                {
                    "field_path": path or "packet",
                    "constraint": item["msg"],
                    "suggested_fix": _suggestion(path, item["type"]),
                }
            )
        return {"valid": False, "repair_hints": hints}
    return {"valid": True, "packet": packet.model_dump(mode="json"), "repair_hints": []}


def _suggestion(path: str, error_type: str) -> str:
    if "path" in path:
        return "Use a canonical repository-relative path with no '..' segments."
    if "argv" in path or "command" in path:
        return "Use a non-empty argv array, not a shell command string."
    if error_type == "missing":
        return "Supply this required field using the workflow scaffold as a guide."
    if "enum" in error_type or "literal" in error_type:
        return "Use one of the schema's declared enum values."
    return "Correct the value so it satisfies the declared schema constraint."
