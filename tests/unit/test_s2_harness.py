from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def test_fake_backend_scores_every_required_behavior() -> None:
    path = Path(__file__).parents[2] / "evals" / "model-routing" / "run.py"
    spec = spec_from_file_location("s2_harness", path)
    assert spec and spec.loader
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.score(module.FakeBackend()) == {
        "fixtures": {"bounded-patch": True, "structured-output": True, "escalation": True},
        "score": 3,
        "total": 3,
    }
