"""Install / Configure command handler (interactive wizard and flag-based)."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from common.catalog import (
    Catalog,
    find_dependents,
    load_catalog,
    order_rule_selection,
    resolve_skill_selection,
)
from common.executor import apply_install_plan
from common.planning import (
    OldInstallationError,
    Selection,
    classify_workspace_identity,
    create_install_plan,
    format_old_version_message,
)
from tui.preview import build_install_diff_lines, render_install_summary
from tui.prompts import (
    CheckboxItem,
    prompt_checkboxes,
    prompt_review_action,
    prompt_text,
)
from tui.terminal import supports_color

_SKILL_GROUP_LABELS = {
    "engineering": "Engineering & Languages",
    "language": "Engineering & Languages",
    "workflow": "Workflows",
}

_RULE_GROUP_LABELS = {
    "safety": "Safety",
    "conventions": "Conventions",
}


def parse_selection_flag(raw: str, valid_ids: set[str], kind: str) -> tuple[str, ...]:
    """Parse a comma-separated --skills or --rules flag value."""
    stripped = raw.strip()
    if stripped == "":
        return ()

    items: list[str] = []
    seen: set[str] = set()
    for part in stripped.split(","):
        token = part.strip()
        if not token:
            raise ValueError(f"empty element in --{kind} value: {raw!r}")
        if token in seen:
            raise ValueError(f"duplicate {kind} identifier: {token!r}")
        if token not in valid_ids:
            raise ValueError(f"unknown {kind} identifier: {token!r}")
        seen.add(token)
        items.append(token)
    return tuple(items)


def resolve_flag_selection(
    repository_root: Path,
    workspace: Path,
    *,
    skills_arg: str | None,
    rules_arg: str | None,
    select_all: bool,
) -> Selection | None:
    """Resolve Selection from CLI flags, respecting axis omission semantics."""
    if select_all and (skills_arg is not None or rules_arg is not None):
        raise ValueError("--all cannot be combined with --skills or --rules")

    if not select_all and skills_arg is None and rules_arg is None:
        return None

    identity = classify_workspace_identity(repository_root, workspace)
    if identity.state == "old_version":
        raise OldInstallationError(
            format_old_version_message(workspace, identity.old_version_reasons)
        )

    catalog = load_catalog(repository_root)
    if select_all:
        return Selection(skills=catalog.skill_ids, rules=catalog.rule_ids)

    if identity.state == "v2" and identity.manifest_class.manifest is not None:
        recorded = identity.manifest_class.manifest.selection
        default_skills = (
            tuple(s for s in recorded.skills if s in catalog.skill_map)
            if recorded is not None
            else catalog.skill_ids
        )
        default_rules = (
            tuple(r for r in recorded.rules if r in catalog.rule_map)
            if recorded is not None
            else catalog.rule_ids
        )
    else:
        default_skills = catalog.skill_ids
        default_rules = catalog.rule_ids

    chosen_skills = (
        parse_selection_flag(skills_arg, set(catalog.skill_map.keys()), "skills")
        if skills_arg is not None
        else default_skills
    )
    chosen_rules = (
        parse_selection_flag(rules_arg, set(catalog.rule_map.keys()), "rules")
        if rules_arg is not None
        else default_rules
    )
    return Selection(skills=chosen_skills, rules=chosen_rules)


def _skill_checkbox_items(catalog: Catalog) -> list[CheckboxItem]:
    return [
        CheckboxItem(
            id=skill.id,
            label=skill.label,
            group=_SKILL_GROUP_LABELS.get(skill.category, skill.category.title()),
            description=skill.description,
        )
        for skill in catalog.skills
    ]


def _rule_checkbox_items(catalog: Catalog) -> list[CheckboxItem]:
    return [
        CheckboxItem(
            id=rule.id,
            label=rule.label,
            group=_RULE_GROUP_LABELS.get(rule.category, rule.category.title()),
            description=rule.description,
        )
        for rule in catalog.standalone_rules
    ]


def run_interactive_install(repository_root: Path, workspace: Path) -> int:
    """Run Steps 2-4 of the interactive Install / Configure wizard."""
    try:
        identity = classify_workspace_identity(repository_root, workspace)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if identity.state == "old_version":
        print(
            format_old_version_message(workspace, identity.old_version_reasons),
            file=sys.stderr,
        )
        return 1

    try:
        catalog = load_catalog(repository_root)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if identity.state == "v2" and identity.manifest_class.manifest is not None:
        recorded = identity.manifest_class.manifest.selection
        selected_skills = (
            tuple(s for s in recorded.skills if s in catalog.skill_map)
            if recorded is not None
            else catalog.skill_ids
        )
        selected_rules = (
            tuple(r for r in recorded.rules if r in catalog.rule_map)
            if recorded is not None
            else catalog.rule_ids
        )
    else:
        selected_skills = catalog.skill_ids
        selected_rules = catalog.rule_ids

    skill_items = _skill_checkbox_items(catalog)
    rule_items = _rule_checkbox_items(catalog)
    use_color = supports_color()

    step = 2
    while True:
        if step == 2:
            res = prompt_checkboxes(
                "Step 2 — Select Skills",
                "Copied to .agents/skills/ + linked activation rules in AGENTS.md",
                skill_items,
                selected_skills,
                resolve_selection=lambda ids: resolve_skill_selection(ids, catalog),
                find_dependents=lambda sid, ids: find_dependents(sid, ids, catalog),
            )
            if res.action in ("cancel", "back"):
                print("No changes made.")
                return 0
            selected_skills = res.selected
            step = 3
        elif step == 3:
            if identity.self_install:
                print(
                    "\nSelf-installation detected: root AGENTS.md is authoritative and will not be modified"
                )
                selected_rules = ()
                step = 4
                continue
            res = prompt_checkboxes(
                "Step 3 — Select Standalone Rules",
                "AGENTS.md only — no skill files copied",
                rule_items,
                selected_rules,
                resolve_selection=lambda ids: (order_rule_selection(ids, catalog), {}),
            )
            if res.action == "cancel":
                print("No changes made.")
                return 0
            if res.action == "back":
                step = 2
                continue
            selected_rules = res.selected
            step = 4
        elif step == 4:
            try:
                plan = create_install_plan(
                    repository_root,
                    workspace,
                    selection=Selection(skills=selected_skills, rules=selected_rules),
                )
            except (OSError, UnicodeError, ValueError) as error:
                print(f"Error: {error}", file=sys.stderr)
                return 1

            if not plan.has_changes:
                print(f"Already up to date: {workspace}")
                return 0

            summary = render_install_summary(plan, use_color=use_color)
            diff_lines = build_install_diff_lines(plan, use_color=use_color)
            choice = prompt_review_action(summary, diff_lines)
            if choice == "back":
                step = 2 if identity.self_install else 3
                continue
            if choice == "cancel":
                print("No changes made.")
                return 0

            try:
                apply_install_plan(plan, repository_root)
            except (OSError, ValueError, RuntimeError) as error:
                print(f"Error: {error}", file=sys.stderr)
                return 1

            print(f"Installed skills in {workspace}")
            return 0


def run_install_command(args: argparse.Namespace, repository_root: Path) -> int:
    """Execute the `install` subcommand."""
    workspace_input = args.workspace
    has_flags = bool(
        args.yes
        or args.dry_run
        or args.all
        or args.skills is not None
        or args.rules is not None
    )

    if workspace_input is None and not has_flags:
        default_ws = str(repository_root.parent)
        raw_ws = prompt_text("Workspace directory", default=default_ws)
        if raw_ws is None:
            print("No changes made.")
            return 0
        workspace_input = Path(raw_ws)

    workspace = (workspace_input or repository_root.parent).expanduser().resolve()
    if not workspace.is_dir():
        print(f"Error: workspace is not a directory: {workspace}", file=sys.stderr)
        return 1

    if not has_flags:
        return run_interactive_install(repository_root, workspace)

    try:
        selection = resolve_flag_selection(
            repository_root,
            workspace,
            skills_arg=args.skills,
            rules_arg=args.rules,
            select_all=args.all,
        )
        plan = create_install_plan(repository_root, workspace, selection=selection)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if plan.self_install_rules_ignored:
        print(
            "Self-installation detected: root AGENTS.md is authoritative and will not be modified"
        )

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

    if not args.yes:
        try:
            answer = input("\nApply this change? [y/N] ").strip().lower()
        except EOFError:
            answer = ""
        if answer not in {"y", "yes"}:
            print("No changes made.")
            return 0

    try:
        apply_install_plan(plan, repository_root)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Installed skills in {workspace}")
    return 0


def register_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "install",
        help="Install or configure skills and standalone rules in a workspace",
    )
    parser.add_argument("--workspace", type=Path, help="Workspace root (default: repository parent)")
    parser.add_argument("--skills", type=str, help="Comma-separated skill IDs to install")
    parser.add_argument("--rules", type=str, help="Comma-separated standalone rule IDs to install")
    parser.add_argument("--all", action="store_true", help="Select all catalog skills and rules")
    parser.add_argument("--yes", action="store_true", help="Apply without prompting")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    parser.set_defaults(handler=run_install_command)
