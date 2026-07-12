"""Minimal CLI entrypoint; application commands land in later phases."""

from __future__ import annotations

import argparse
import json
import runpy
import sys
from pathlib import Path

from agent_substrate import __version__
from agent_substrate.executors.runner import repository_inventory
from agent_substrate.packets import WORKFLOWS, scaffold


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agent-substrate")
    parser.add_argument("--version", action="version", version=__version__)
    subcommands = parser.add_subparsers(dest="command")
    subcommands.add_parser("doctor", help="report foundation runtime status")
    packet = subcommands.add_parser("packet", help="work-packet helpers")
    packet_commands = packet.add_subparsers(dest="packet_command", required=True)
    scaffold_command = packet_commands.add_parser(
        "scaffold", help="emit a workflow packet skeleton"
    )
    scaffold_command.add_argument("workflow", choices=WORKFLOWS)
    executor = subcommands.add_parser("executor", help="deterministic executor commands")
    executor_commands = executor.add_subparsers(dest="executor_command", required=True)
    inventory_command = executor_commands.add_parser("inventory", help="inventory repository files")
    inventory_command.add_argument("workspace", type=Path)
    evals = subcommands.add_parser("evals", help="evaluation harnesses")
    eval_commands = evals.add_subparsers(dest="eval_command", required=True)
    eval_run = eval_commands.add_parser("run", help="run configured evaluations")
    eval_run.add_argument("--offline", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "doctor":
        print(json.dumps({"status": "ok", "version": __version__, "stage": "foundation"}))
        return 0
    if args.command == "packet" and args.packet_command == "scaffold":
        print(json.dumps(scaffold(args.workflow), indent=2, sort_keys=True))
        return 0
    if args.command == "executor" and args.executor_command == "inventory":
        print(json.dumps(repository_inventory(args.workspace), sort_keys=True))
        return 0
    if args.command == "evals" and args.eval_command == "run":
        if not args.offline:
            raise ValueError("operator endpoint configuration is required for online evaluation")
        path = Path(__file__).parents[2] / "evals" / "model-routing" / "run.py"
        namespace = runpy.run_path(str(path))
        print(json.dumps(namespace["score"](namespace["FakeBackend"]()), sort_keys=True))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
