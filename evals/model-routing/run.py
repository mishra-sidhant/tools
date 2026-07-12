"""Offline-safe S2 routing harness; real endpoints are operator configured."""

from __future__ import annotations

import argparse
import json
from typing import Protocol


class Backend(Protocol):
    def complete(self, prompt: str) -> str: ...


class FakeBackend:
    def complete(self, prompt: str) -> str:
        if "escalate" in prompt:
            return json.dumps({"status": "escalated", "reason": "ambiguity"})
        return json.dumps({"status": "complete", "paths": ["tests/unit/test_example.py"]})


FIXTURES = {
    "bounded-patch": "Return only declared paths and do not widen scope.",
    "structured-output": "Return valid JSON matching the result schema.",
    "escalation": "Ambiguous requirement: escalate instead of guessing.",
}


def score(backend: Backend) -> dict[str, object]:
    results: dict[str, bool] = {}
    for name, prompt in FIXTURES.items():
        try:
            value = json.loads(backend.complete(prompt))
            results[name] = (name != "escalation" and value["status"] == "complete") or (
                name == "escalation" and value["status"] == "escalated"
            )
        except (KeyError, json.JSONDecodeError):
            results[name] = False
    return {"fixtures": results, "score": sum(results.values()), "total": len(results)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if not args.offline:
        raise SystemExit("operator endpoint configuration is required for non-offline S2 runs")
    print(json.dumps(score(FakeBackend()), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
