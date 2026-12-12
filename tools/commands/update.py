"""Update command handler for compatible version 2 workspaces."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from common.executor import apply_install_plan
from common.planning import create_update_plan
from tui.preview import build_install_diff_lines, render_install_summary
from tui.prompts import prompt_review_action, prompt_text
from tui.terminal import supports_color


def run_interactive_update(repository_root: Path, workspace: Path) -> int:
    """Review and apply updates for an existing v2 workspace."""
    try:
        plan = create_update_plan(repository_root, workspace)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not plan.has_changes:
        print(f"Already up to date: {workspace}")
        return 0

    use_color = supports_color()
    summary = render_install_summary(plan, use_color=use_color)
    diff_lines = build_install_diff_lines(plan, use_color=use_color)
    choice = prompt_review_action(summary, diff_lines)
    if choice != "apply":
        print("No changes made.")
        return 0

    try:
        apply_install_plan(plan, repository_root)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Updated skills in {workspace}")
    return 0


def run_update_command(args: argparse.Namespace, repository_root: Path) -> int:
    """Execute the `update` subcommand."""
    workspace_input = args.workspace
    if workspace_input is None and not args.yes and not args.dry_run:
        raw_ws = prompt_text("Workspace directory", default=str(repository_root.parent))
        if raw_ws is None:
            print("No changes made.")
            return 0
        workspace_input = Path(raw_ws)

    workspace = (workspace_input or repository_root.parent).expanduser().resolve()
    if not workspace.is_dir():
        print(f"Error: workspace is not a directory: {workspace}", file=sys.stderr)
        return 1

    if not args.yes and not args.dry_run:
        return run_interactive_update(repository_root, workspace)

    try:
        plan = create_update_plan(repository_root, workspace)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not plan.has_changes:
        print(f"Already up to date: {workspace}")
        return 0

    use_color = supports_color()
    for line in render_install_summary(plan, use_color=use_color):
        print(line)
    diff_lines = build_install_diff_lines(plan, use_color=use_color)
    if diff_lines:
        sys.stdout.writelines(diff_lines)

    if args.dry_run:
        return 0

    try:
        apply_install_plan(plan, repository_root)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Updated skills in {workspace}")
    return 0


def register_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "update",
        help="Re-apply recorded selection against latest repository skills and rules",
    )
    parser.add_argument("--workspace", type=Path, help="Workspace root (default: repository parent)")
    parser.add_argument("--yes", action="store_true", help="Apply without prompting")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    parser.set_defaults(handler=run_update_command)
