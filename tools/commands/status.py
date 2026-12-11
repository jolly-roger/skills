"""Read-only workspace status inspection command handler."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from common.planning import inspect_workspace_status
from tui.preview import render_status
from tui.prompts import prompt_text
from tui.terminal import supports_color


def run_interactive_status(repository_root: Path, workspace: Path) -> int:
    """Display read-only workspace status."""
    try:
        status = inspect_workspace_status(repository_root, workspace)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    use_color = supports_color()
    for line in render_status(status, use_color=use_color):
        print(line)
    return 0


def run_status_command(args: argparse.Namespace, repository_root: Path) -> int:
    """Execute the `status` subcommand."""
    workspace_input = args.workspace
    if workspace_input is None:
        workspace_input = repository_root.parent

    workspace = workspace_input.expanduser().resolve()
    if not workspace.is_dir():
        print(f"Error: workspace is not a directory: {workspace}", file=sys.stderr)
        return 1

    return run_interactive_status(repository_root, workspace)


def register_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "status",
        help="Inspect workspace installation status without modifying files",
    )
    parser.add_argument("--workspace", type=Path, help="Workspace root (default: repository parent)")
    parser.set_defaults(handler=run_status_command)
