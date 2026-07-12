"""Pure run lifecycle, lease fencing, and idempotency mechanics."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

from agent_substrate.contracts.models import RunStatus

T = TypeVar("T")


class IllegalTransition(ValueError):
    """Raised when a lifecycle transition is not explicitly allowed."""


class IdempotencyConflict(ValueError):
    """Raised when a key is replayed with a different normalized payload."""


_TRANSITIONS: dict[RunStatus, frozenset[RunStatus]] = {
    RunStatus.PENDING: frozenset({RunStatus.RUNNING, RunStatus.CANCELLED}),
    RunStatus.RUNNING: frozenset({RunStatus.CANCELLING, RunStatus.COMPLETED, RunStatus.FAILED}),
    RunStatus.CANCELLING: frozenset({RunStatus.CANCELLED, RunStatus.FAILED}),
    RunStatus.CANCELLED: frozenset(),
    RunStatus.COMPLETED: frozenset(),
    RunStatus.FAILED: frozenset({RunStatus.PENDING}),
}


def transition(current: RunStatus, target: RunStatus) -> RunStatus:
    if target not in _TRANSITIONS[current]:
        raise IllegalTransition(f"cannot transition {current} to {target}")
    return target


def canonical_payload_hash(payload: object) -> str:
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class _IdempotentResult:
    payload_hash: str
    result: object


class IdempotencyRegistry:
    """In-memory pure reference implementation; persistence supplies durability."""

    def __init__(self) -> None:
        self._results: dict[str, _IdempotentResult] = {}

    def execute(self, key: str, payload: object, operation: Callable[[], T]) -> T:
        digest = canonical_payload_hash(payload)
        existing = self._results.get(key)
        if existing is not None:
            if existing.payload_hash != digest:
                raise IdempotencyConflict("idempotency key replayed with a different payload")
            return existing.result  # type: ignore[return-value]
        result = operation()
        self._results[key] = _IdempotentResult(digest, result)
        return result


class LeaseFence:
    """Rejects completion from stale or unknown execution leases."""

    def __init__(self) -> None:
        self._active: set[str] = set()

    def acquire(self, lease_id: str) -> None:
        if lease_id in self._active:
            raise ValueError("lease is already active")
        self._active.add(lease_id)

    def release(self, lease_id: str) -> None:
        self._active.discard(lease_id)

    def require_active(self, lease_id: str) -> None:
        if lease_id not in self._active:
            raise ValueError("stale or missing execution lease")
