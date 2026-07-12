"""Atomic content-addressed artifacts with quarantine and run manifests."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

from agent_substrate.contracts.models import ArtifactDescriptor, RunManifest


class ArtifactIntegrityError(ValueError):
    """Raised after a corrupt artifact is quarantined."""


class ArtifactStore:
    def __init__(self, home: Path) -> None:
        self.home = home
        self.root = home / "artifacts" / "sha256"
        self.quarantine = home / "quarantine"
        self.root.mkdir(parents=True, exist_ok=True)
        self.quarantine.mkdir(parents=True, exist_ok=True)

    def put(
        self, data: bytes, *, media_type: str, producer: str, run_id: str
    ) -> ArtifactDescriptor:
        digest = hashlib.sha256(data).hexdigest()
        destination = self.root / digest[:2] / digest
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            temporary = destination.with_name(f".{digest}.tmp")
            with temporary.open("wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            if hashlib.sha256(temporary.read_bytes()).hexdigest() != digest:
                temporary.unlink(missing_ok=True)
                raise ArtifactIntegrityError("temporary artifact hash mismatch")
            os.replace(temporary, destination)
        return ArtifactDescriptor(
            uri=f"artifact://sha256/{digest}",
            sha256=digest,
            media_type=media_type,
            size=len(data),
            producer=producer,
            created_at=datetime.now(UTC),
        )

    def read(self, descriptor: ArtifactDescriptor) -> bytes:
        source = self.root / descriptor.sha256[:2] / descriptor.sha256
        if (
            not source.exists()
            or hashlib.sha256(source.read_bytes()).hexdigest() != descriptor.sha256
        ):
            if source.exists():
                os.replace(source, self.quarantine / f"{descriptor.sha256}.corrupt")
            raise ArtifactIntegrityError("artifact is missing or corrupt and has been quarantined")
        return source.read_bytes()

    def finalize(self, run_id: str, artifacts: tuple[ArtifactDescriptor, ...]) -> RunManifest:
        ledger = {descriptor.uri: descriptor.sha256 for descriptor in artifacts}
        manifest = RunManifest(run_id=run_id, artifacts=artifacts, checksum_ledger=ledger)
        run_dir = self.home / "runs" / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        temporary = run_dir / ".manifest.tmp"
        final = run_dir / "manifest.json"
        temporary.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
        os.replace(temporary, final)
        (run_dir / "checksums.json").write_text(
            json.dumps(ledger, indent=2, sort_keys=True), encoding="utf-8"
        )
        return manifest
