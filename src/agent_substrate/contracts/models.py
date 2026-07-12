"""Versioned public domain contracts and their fail-closed validation rules."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import PurePosixPath
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SCHEMA_VERSION = "1.0"


class Contract(BaseModel):
    """Base for every serialized public contract."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    schema_version: Literal["1.0"] = "1.0"


def _opaque_id(value: str) -> str:
    if not value or not value.strip():
        raise ValueError("must be a non-empty opaque identifier")
    return value


def _repository_path(value: str) -> str:
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or "." in path.parts:
        raise ValueError("must be a canonical repository-relative path without traversal")
    return path.as_posix()


def _utc_timestamp(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("must be a timezone-aware UTC timestamp")
    return value.astimezone(UTC)


class AcceptanceKind(StrEnum):
    DETERMINISTIC = "deterministic"
    MODEL_ASSISTED = "model_assisted"
    FRONTIER_REVIEW_REQUIRED = "frontier_review_required"


class RunStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    CANCELLING = "cancelling"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    FAILED = "failed"


class AcceptanceStatus(StrEnum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    ESCALATED = "escalated"


class TaskScope(Contract):
    read_paths: tuple[str, ...] = ()
    write_paths: tuple[str, ...] = ()

    _canonical_read = field_validator("read_paths")(
        lambda value: tuple(_repository_path(p) for p in value)
    )
    _canonical_write = field_validator("write_paths")(
        lambda value: tuple(_repository_path(p) for p in value)
    )

    @model_validator(mode="after")
    def writes_are_within_reads(self) -> TaskScope:
        for write_path in self.write_paths:
            if not any(
                write_path == read or write_path.startswith(f"{read}/") for read in self.read_paths
            ):
                raise ValueError("every write path must be covered by a read path")
        return self


class AcceptanceCriterion(Contract):
    id: str
    kind: AcceptanceKind
    evaluator: str | None = None

    _valid_id = field_validator("id")(_opaque_id)

    @model_validator(mode="after")
    def declares_evaluator_when_required(self) -> AcceptanceCriterion:
        if self.kind is not AcceptanceKind.FRONTIER_REVIEW_REQUIRED and not self.evaluator:
            raise ValueError("deterministic and model-assisted criteria require an evaluator")
        return self


class EscalationRule(Contract):
    trigger: str
    severity: Literal["low", "medium", "high", "critical"]
    owner: Literal["operator", "frontier_orchestrator", "security_reviewer", "release_reviewer"]
    action: Literal["pause", "degrade", "terminate"]


class PermissionGrant(Contract):
    scope: TaskScope
    allowed_commands: tuple[tuple[str, ...], ...] = ()
    allow_shell: bool = False

    @field_validator("allowed_commands")
    @classmethod
    def commands_are_nonempty_argv(
        cls, commands: tuple[tuple[str, ...], ...]
    ) -> tuple[tuple[str, ...], ...]:
        for command in commands:
            if not command or any(not part for part in command):
                raise ValueError("commands must be non-empty argv arrays")
        return commands

    @model_validator(mode="after")
    def shell_commands_require_explicit_policy(self) -> PermissionGrant:
        if not self.allow_shell:
            for command in self.allowed_commands:
                is_shell_string = len(command) == 1 and any(
                    token in command[0] for token in (";", "&&", "|", "$(")
                )
                if is_shell_string:
                    raise ValueError("shell-string commands are forbidden")
        return self


class ResourceBudget(Contract):
    wall_seconds: int = Field(gt=0)
    output_bytes: int = Field(gt=0)
    max_processes: int = Field(default=1, gt=0)


class ExecutionPolicy(Contract):
    id: str
    permission_grant: PermissionGrant
    budget: ResourceBudget
    network: Literal["deny", "best_effort_deny"] = "best_effort_deny"

    _valid_id = field_validator("id")(_opaque_id)


class ModelRole(StrEnum):
    QUALITY_WORKER = "quality-worker"
    THROUGHPUT_WORKER = "throughput-worker"
    PATCH_SPECIALIST = "patch-specialist"
    INDEPENDENT_REVIEWER = "independent-reviewer"
    STRUCTURED_WORKER = "structured-worker"
    TINY_TOOL_ROUTER = "tiny-tool-router"


class ModelProfile(Contract):
    id: str
    role: ModelRole
    backend: str
    model_reference: str

    _valid_id = field_validator("id")(_opaque_id)


class ToolDescriptor(Contract):
    id: str
    operation: str
    side_effect: Literal["read", "process", "write"]
    permission_profile: str

    _valid_id = field_validator("id")(_opaque_id)


class ToolInvocation(Contract):
    id: str
    tool_id: str
    argv: tuple[str, ...]
    idempotency_key: str | None = None

    _valid_id = field_validator("id", "tool_id")(_opaque_id)

    @field_validator("argv")
    @classmethod
    def argv_is_not_shell_string(cls, argv: tuple[str, ...]) -> tuple[str, ...]:
        if not argv or any(not argument for argument in argv):
            raise ValueError("argv must contain one or more non-empty values")
        if len(argv) == 1 and any(token in argv[0] for token in (";", "&&", "|", "$(", "`")):
            raise ValueError("commands are argv arrays, never shell strings")
        return argv


class CommandEvidence(Contract):
    argv: tuple[str, ...]
    exit_code: int
    stdout_excerpt: str = Field(max_length=4096)
    stderr_excerpt: str = Field(max_length=4096)


class FileEvidence(Contract):
    path: str
    sha256: str

    _valid_path = field_validator("path")(_repository_path)


class PatchEvidence(Contract):
    paths: tuple[str, ...]
    diff_artifact: str

    _valid_paths = field_validator("paths")(lambda value: tuple(_repository_path(p) for p in value))


class AcceptanceResult(Contract):
    criterion_id: str
    status: AcceptanceStatus
    evidence: tuple[str, ...] = ()


class ArtifactDescriptor(Contract):
    uri: str
    sha256: str
    media_type: str
    size: int = Field(ge=0)
    producer: str
    created_at: datetime

    _created_at_utc = field_validator("created_at")(_utc_timestamp)

    @field_validator("uri")
    @classmethod
    def artifact_uri_matches_digest(cls, uri: str) -> str:
        if not uri.startswith("artifact://sha256/"):
            raise ValueError("must use artifact://sha256/<digest>")
        return uri


class Handoff(Contract):
    id: str
    run_id: str
    status: AcceptanceStatus
    summary: str = Field(max_length=4096)
    artifact_uris: tuple[str, ...] = ()

    _valid_ids = field_validator("id", "run_id")(_opaque_id)


class ReviewFinding(Contract):
    id: str
    severity: Literal["low", "medium", "high", "critical"]
    summary: str
    path: str | None = None

    _valid_id = field_validator("id")(_opaque_id)

    @field_validator("path")
    @classmethod
    def optional_path_is_canonical(cls, value: str | None) -> str | None:
        return None if value is None else _repository_path(value)


class RunRecord(Contract):
    id: str
    status: RunStatus
    acceptance_status: AcceptanceStatus = AcceptanceStatus.PENDING
    created_at: datetime
    updated_at: datetime

    _valid_id = field_validator("id")(_opaque_id)
    _timestamps_utc = field_validator("created_at", "updated_at")(_utc_timestamp)


class TaskRecord(Contract):
    id: str
    run_id: str
    status: RunStatus

    _valid_ids = field_validator("id", "run_id")(_opaque_id)


class LeaseRecord(Contract):
    id: str
    run_id: str
    holder: str
    expires_at: datetime

    _valid_ids = field_validator("id", "run_id", "holder")(_opaque_id)
    _expires_at_utc = field_validator("expires_at")(_utc_timestamp)


class StructuredEvent(Contract):
    id: str
    run_id: str
    event_type: str
    occurred_at: datetime
    payload: dict[str, Any] = Field(default_factory=dict)

    _valid_ids = field_validator("id", "run_id")(_opaque_id)
    _occurred_at_utc = field_validator("occurred_at")(_utc_timestamp)


class RunManifest(Contract):
    run_id: str
    artifacts: tuple[ArtifactDescriptor, ...]
    checksum_ledger: dict[str, str]

    _valid_id = field_validator("run_id")(_opaque_id)


class WorkPacket(Contract):
    id: str
    workflow: Literal[
        "inspect",
        "regression-first",
        "bounded-patch",
        "independent-review",
        "docs-only",
        "verification-only",
    ]
    objective: str = Field(min_length=1, max_length=4096)
    scope: TaskScope
    policy: ExecutionPolicy
    acceptance_criteria: tuple[AcceptanceCriterion, ...] = Field(min_length=1)
    escalation_rules: tuple[EscalationRule, ...] = Field(min_length=1)
    idempotency_key: str

    _valid_ids = field_validator("id", "idempotency_key")(_opaque_id)


CONTRACT_TYPES: tuple[type[Contract], ...] = (
    WorkPacket,
    TaskScope,
    AcceptanceCriterion,
    EscalationRule,
    ExecutionPolicy,
    PermissionGrant,
    ResourceBudget,
    ModelProfile,
    ToolDescriptor,
    ToolInvocation,
    CommandEvidence,
    FileEvidence,
    PatchEvidence,
    AcceptanceResult,
    Handoff,
    ReviewFinding,
    RunRecord,
    TaskRecord,
    LeaseRecord,
    StructuredEvent,
    ArtifactDescriptor,
    RunManifest,
)
