#!/usr/bin/env python3
"""Unified CLI for installing, updating, inspecting, and uninstalling agent-toolkit skills and rules."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from commands import run_interactive_hub
from commands.install import register_parser as register_install, run_interactive_install
from commands.status import register_parser as register_status, run_interactive_status
from commands.uninstall import register_parser as register_uninstall, run_interactive_uninstall
from commands.update import register_parser as register_update, run_interactive_update

REPOSITORY_ROOT = TOOLS_DIR.parent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description=__doc__,
    )
    subparsers = parser.add_subparsers(dest="command")
    register_install(subparsers)
    register_update(subparsers)
    register_status(subparsers)
    register_uninstall(subparsers)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        return run_interactive_hub(
            REPOSITORY_ROOT,
            {
                "install": run_interactive_install,
                "update": run_interactive_update,
                "status": run_interactive_status,
                "uninstall": run_interactive_uninstall,
            },
        )

    handler = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return 1
    return handler(args, REPOSITORY_ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
