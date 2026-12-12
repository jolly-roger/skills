"""Safe uninstall command handler for v2, v1, and legacy installations."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from common.executor import apply_uninstall_plan
from common.planning import create_uninstall_plan
from tui.preview import build_uninstall_diff_lines, render_uninstall_summary
from tui.prompts import prompt_review_action, prompt_text
from tui.terminal import supports_color


def run_interactive_uninstall(repository_root: Path, workspace: Path) -> int:
    """Review and apply safe uninstall."""
    try:
        plan = create_uninstall_plan(repository_root, workspace)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not plan.has_changes:
        for warning in plan.warnings:
            print(f"Warning: {warning}")
        if plan.warnings or plan.manifest_path is not None:
            print(f"No safely removable artifacts remain in {workspace}")
        else:
            print(f"Already uninstalled: {workspace}")
        return 0

    use_color = supports_color()
    summary = render_uninstall_summary(plan, use_color=use_color)
    diff_lines = build_uninstall_diff_lines(plan, use_color=use_color)
    choice = prompt_review_action(summary, diff_lines)
    if choice != "apply":
        print("No changes made.")
        return 0

    try:
        apply_uninstall_plan(plan, repository_root)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if plan.warnings:
        print(f"Partially uninstalled skills from {workspace} (modified copies preserved)")
    else:
        print(f"Uninstalled skills from {workspace}")
    return 0


def run_uninstall_command(args: argparse.Namespace, repository_root: Path) -> int:
    """Execute the `uninstall` subcommand."""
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
        return run_interactive_uninstall(repository_root, workspace)

    try:
        plan = create_uninstall_plan(repository_root, workspace)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not plan.has_changes:
        for warning in plan.warnings:
            print(f"Warning: {warning}")
        if plan.warnings or plan.manifest_path is not None:
            print(f"No safely removable artifacts remain in {workspace}")
        else:
            print(f"Already uninstalled: {workspace}")
        return 0

    use_color = supports_color()
    for line in render_uninstall_summary(plan, use_color=use_color):
        print(line)
    diff_lines = build_uninstall_diff_lines(plan, use_color=use_color)
    if diff_lines:
        sys.stdout.writelines(diff_lines)

    if args.dry_run:
        return 0

    try:
        apply_uninstall_plan(plan, repository_root)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if plan.warnings:
        print(f"Partially uninstalled skills from {workspace} (modified copies preserved)")
    else:
        print(f"Uninstalled skills from {workspace}")
    return 0


def register_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "uninstall",
        help="Safely remove managed skills, AGENTS.md rules, and manifest",
    )
    parser.add_argument("--workspace", type=Path, help="Workspace root (default: repository parent)")
    parser.add_argument("--yes", action="store_true", help="Apply without prompting")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    parser.set_defaults(handler=run_uninstall_command)
