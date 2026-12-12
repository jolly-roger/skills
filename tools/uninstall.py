#!/usr/bin/env python3
"""Remove shared rules and skills from a workspace."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# Ensure tools directory is in sys.path for direct execution
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from common.agents_file import diff_content
from common.executor import apply_uninstall_plan, validate_uninstall_preconditions
from common.planning import (
    PlannedSkillUninstall,
    UninstallPlan,
    create_uninstall_plan,
    validate_workspace_boundaries,
)
from common.skill_manifest import serialize_manifest

REPOSITORY_ROOT = TOOLS_DIR.parent

__all__ = [
    "PlannedSkillUninstall",
    "UninstallPlan",
    "apply_uninstall_plan",
    "create_uninstall_plan",
    "main",
    "preview_plan",
    "validate_uninstall_preconditions",
    "validate_workspace_boundaries",
]


def preview_plan(plan: UninstallPlan) -> None:
    for warning in plan.warnings:
        print(f"Warning: {warning}")

    if plan.agents_action == "rewrite":
        diff = diff_content(plan.before_content, plan.after_content, plan.agents_path)
        sys.stdout.writelines(diff)
    elif plan.agents_action == "remove":
        print(f"Remove {plan.agents_path} (managed block was only content)")

    for action in plan.skill_actions:
        if action.action == "remove_copy":
            print(f"Remove copied skill: {action.target_path}")
        elif action.action == "remove_legacy_link":
            print(f"Remove legacy skill link: {action.target_path}")
        elif action.action == "clean_stale_manifest":
            print(f"Clean stale manifest entry for missing skill: {action.name}")

    if plan.manifest_path is not None:
        if plan.manifest_action == "remove":
            print(f"Remove manifest: {plan.manifest_path}")
        elif plan.manifest_action == "update" and plan.after_manifest is not None:
            before = plan.before_manifest_raw or ""
            after = serialize_manifest(plan.after_manifest)
            diff = diff_content(before, after, plan.manifest_path)
            sys.stdout.writelines(diff)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workspace", type=Path, help="Workspace root (default: repository parent)"
    )
    parser.add_argument("--yes", action="store_true", help="Apply without prompting")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    args = parser.parse_args()

    workspace_input = args.workspace
    if workspace_input is None and not args.yes and not args.dry_run:
        try:
            answer = input(f"Workspace directory [{REPOSITORY_ROOT.parent}]: ").strip()
        except EOFError:
            answer = ""
        workspace_input = Path(answer) if answer else REPOSITORY_ROOT.parent
    workspace = (workspace_input or REPOSITORY_ROOT.parent).expanduser().resolve()
    if not workspace.is_dir():
        parser.error(f"workspace is not a directory: {workspace}")

    try:
        plan = create_uninstall_plan(REPOSITORY_ROOT, workspace)
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))

    if not plan.has_changes:
        for warning in plan.warnings:
            print(f"Warning: {warning}")
        if plan.warnings or plan.manifest_path is not None:
            print(f"No safely removable artifacts remain in {workspace}")
        else:
            print(f"Already uninstalled: {workspace}")
        return 0

    preview_plan(plan)
    if args.dry_run:
        return 0

    if not args.yes:
        try:
            answer = input("\nApply this change? [y/N] ").strip().lower()
        except EOFError:
            answer = ""
        if answer not in {"y", "yes"}:
            print("No changes made.")
            return 0

    try:
        apply_uninstall_plan(plan, REPOSITORY_ROOT)
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))

    if plan.warnings:
        print(f"Partially uninstalled skills from {workspace} (modified copies preserved)")
    else:
        print(f"Uninstalled skills from {workspace}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
