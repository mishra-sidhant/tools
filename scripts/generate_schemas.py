"""Generate committed JSON Schemas from runtime contracts."""

from __future__ import annotations

import json
from pathlib import Path

from agent_substrate.contracts.models import CONTRACT_TYPES


def main() -> None:
    destination = Path("schemas")
    destination.mkdir(exist_ok=True)
    for contract in CONTRACT_TYPES:
        output = destination / f"{contract.__name__}.json"
        contents = json.dumps(contract.model_json_schema(), indent=2, sort_keys=True) + "\n"
        output.write_text(contents, encoding="utf-8")


if __name__ == "__main__":
    main()
