#!/usr/bin/env python3
"""Install shared rules and skills into a workspace."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# Ensure tools directory is in sys.path for direct execution
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from commands.install import resolve_flag_selection
from common.agents_file import diff_content
from common.executor import apply_install_plan, validate_install_preconditions
from common.planning import (
    InstallPlan,
    PlannedSkillInstall,
    Selection,
    create_install_plan,
    validate_workspace_boundaries,
)
from common.skill_manifest import serialize_manifest

REPOSITORY_ROOT = TOOLS_DIR.parent

__all__ = [
    "InstallPlan",
    "PlannedSkillInstall",
    "Selection",
    "apply_install_plan",
    "create_install_plan",
    "main",
    "preview_install_plan",
    "validate_install_preconditions",
    "validate_workspace_boundaries",
]


def preview_install_plan(plan: InstallPlan) -> None:
    if plan.self_install_rules_ignored:
        print(
            "Self-installation detected: root AGENTS.md is authoritative and will not be modified"
        )

    if plan.before_agents != plan.after_agents:
        diff = diff_content(plan.before_agents, plan.after_agents, plan.agents_path)
        sys.stdout.writelines(diff)

    for action in plan.skill_actions:
        if action.action == "create":
            print(f"Install copied skill: {action.target_dir}")
        elif action.action == "update":
            print(f"Update copied skill: {action.target_dir}")
        elif action.action in ("retire", "remove_deselected"):
            print(f"Remove skill copy: {action.target_dir}")

    if plan.manifest_action == "remove" and plan.before_manifest_raw is not None:
        print(f"Remove manifest: {plan.canonical_manifest_path}")
    elif plan.manifest_action in ("create", "update") and plan.after_manifest is not None:
        before = plan.before_manifest_raw or ""
        after = serialize_manifest(plan.after_manifest)
        if before != after:
            diff = diff_content(before, after, plan.canonical_manifest_path)
            sys.stdout.writelines(diff)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workspace", type=Path, help="Workspace root (default: repository parent)"
    )
    parser.add_argument("--skills", type=str, help="Comma-separated skill IDs to install")
    parser.add_argument("--rules", type=str, help="Comma-separated standalone rule IDs to install")
    parser.add_argument("--all", action="store_true", help="Select all catalog skills and rules")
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
        selection = resolve_flag_selection(
            REPOSITORY_ROOT,
            workspace,
            skills_arg=args.skills,
            rules_arg=args.rules,
            select_all=args.all,
        )
        plan = create_install_plan(REPOSITORY_ROOT, workspace, selection=selection)
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))

    if not plan.has_changes:
        if plan.self_install_rules_ignored:
            print(
                "Self-installation detected: root AGENTS.md is authoritative and will not be modified"
            )
        print(f"Already up to date: {workspace}")
        return 0

    preview_install_plan(plan)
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
        apply_install_plan(plan, REPOSITORY_ROOT)
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))

    print(f"Installed skills in {workspace}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
