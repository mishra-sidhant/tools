from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from agent_substrate.artifacts.store import ArtifactIntegrityError, ArtifactStore
from agent_substrate.core.lifecycle import IdempotencyConflict
from agent_substrate.persistence.sqlite import SQLiteState


def test_sqlite_wal_and_durable_idempotency(tmp_path: Path) -> None:
    state = SQLiteState(tmp_path)
    state.record_run("run-1", "pending", {"test": True})
    assert state.execute_idempotent("key", {"x": 1}, lambda: {"value": 1}) == {"value": 1}
    assert state.execute_idempotent("key", {"x": 1}, lambda: {"value": 2}) == {"value": 1}
    with pytest.raises(IdempotencyConflict):
        state.execute_idempotent("key", {"x": 2}, lambda: {"value": 3})
    with sqlite3.connect(state.path) as connection:
        assert connection.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"


def test_artifact_is_atomic_verified_quarantined_and_manifested(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    artifact = store.put(b"evidence", media_type="text/plain", producer="test", run_id="run-1")
    assert store.read(artifact) == b"evidence"
    path = store.root / artifact.sha256[:2] / artifact.sha256
    path.write_bytes(b"corrupt")
    with pytest.raises(ArtifactIntegrityError, match="quarantined"):
        store.read(artifact)
    assert (store.quarantine / f"{artifact.sha256}.corrupt").exists()
    clean = store.put(b"manifest", media_type="text/plain", producer="test", run_id="run-1")
    manifest = store.finalize("run-1", (clean,))
    assert manifest.checksum_ledger[clean.uri] == clean.sha256
    assert (tmp_path / "runs" / "run-1" / "manifest.json").exists()
