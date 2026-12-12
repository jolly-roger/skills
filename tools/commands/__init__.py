"""CLI subcommand handlers and interactive hub."""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Callable

from common.planning import format_old_version_message, inspect_workspace_status
from tui.prompts import MenuOption, prompt_menu, prompt_text


def run_interactive_hub(
    repository_root: Path,
    handlers: dict[str, Callable[[Path, Path], int]],
) -> int:
    """Run Step 1 (Action & Workspace) and dispatch to the chosen command handler."""
    options = [
        MenuOption(
            id="install",
            label="Install / Configure",
            description="Select skills and standalone rules for a workspace",
        ),
        MenuOption(
            id="update",
            label="Update Installed",
            description="Re-apply recorded v2 selection against latest repository",
        ),
        MenuOption(
            id="status",
            label="Inspect Status",
            description="View read-only installation status for a workspace",
        ),
        MenuOption(
            id="uninstall",
            label="Uninstall",
            description="Safely remove managed skills, AGENTS.md block, and manifest",
        ),
    ]

    action = prompt_menu("Agent Toolkit — Select Action", options)
    if action is None:
        print("No changes made.")
        return 0

    default_ws = str(Path.cwd() if Path.cwd() != repository_root else repository_root.parent)
    raw_ws = prompt_text("Workspace directory", default=default_ws)
    if raw_ws is None:
        print("No changes made.")
        return 0

    workspace = Path(raw_ws).expanduser().resolve()
    if not workspace.is_dir():
        print(f"Error: workspace is not a directory: {workspace}", file=sys.stderr)
        return 1

    try:
        status = inspect_workspace_status(repository_root, workspace)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Workspace status: {status.summary}")

    if status.state == "old_version" and action in ("install", "update"):
        print(
            format_old_version_message(workspace, status.old_version_reasons),
            file=sys.stderr,
        )
        return 1

    handler = handlers[action]
    return handler(repository_root, workspace)
