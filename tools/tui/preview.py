"""Summary and diff rendering helpers for install, update, uninstall, and status."""

from __future__ import annotations

from common.agents_file import diff_content
from common.planning import InstallPlan, UninstallPlan, WorkspaceStatus
from common.skill_manifest import serialize_manifest
from tui.terminal import style


def render_colored_diff(diff_lines: list[str], use_color: bool = False) -> list[str]:
    """Apply ANSI colors to unified diff lines when use_color is True."""
    if not use_color:
        return diff_lines
    colored: list[str] = []
    for line in diff_lines:
        if line.startswith("+++") or line.startswith("---"):
            colored.append(style(line, "bold", enabled=True))
        elif line.startswith("@@"):
            colored.append(style(line, "cyan", enabled=True))
        elif line.startswith("+"):
            colored.append(style(line, "green", enabled=True))
        elif line.startswith("-"):
            colored.append(style(line, "red", enabled=True))
        else:
            colored.append(line)
    return colored


def render_install_summary(plan: InstallPlan, use_color: bool = False) -> list[str]:
    """Render a compact summary of an InstallPlan."""
    lines: list[str] = [f"Workspace: {plan.workspace}"]

    if plan.self_install:
        lines.append("Self-installation: root AGENTS.md is authoritative and will not be modified.")

    for action in plan.skill_actions:
        if action.action == "create":
            lines.append(style(f"  + install skill: {action.name}", "green", enabled=use_color))
        elif action.action == "update":
            lines.append(style(f"  ~ update skill: {action.name}", "yellow", enabled=use_color))
        elif action.action in ("retire", "remove_deselected"):
            lines.append(style(f"  - remove skill: {action.name}", "red", enabled=use_color))

    if not plan.skill_actions:
        if plan.resolved_selection.skills:
            lines.append(f"  = skills unchanged ({len(plan.resolved_selection.skills)} selected)")
        else:
            lines.append("  = no skills selected")

    if not plan.self_install:
        rules = plan.resolved_selection.rules
        lines.append(
            f"  Standalone rules ({len(rules)}): "
            + (", ".join(rules) if rules else "none")
        )

    if plan.agents_action == "write":
        lines.append(f"  ~ update {plan.agents_path}")
    elif plan.agents_action == "remove":
        lines.append(f"  - remove {plan.agents_path}")
    else:
        lines.append(f"  = {plan.agents_path} unchanged")

    if plan.manifest_action == "create":
        lines.append(f"  + create {plan.canonical_manifest_path}")
    elif plan.manifest_action == "update":
        lines.append(f"  ~ update {plan.canonical_manifest_path}")
    elif plan.manifest_action == "remove":
        lines.append(f"  - remove {plan.canonical_manifest_path}")

    return lines


def build_install_diff_lines(plan: InstallPlan, use_color: bool = False) -> list[str]:
    """Build unified diff lines for AGENTS.md and manifest in an InstallPlan."""
    diffs: list[str] = []
    if plan.before_agents != plan.after_agents:
        diffs.extend(diff_content(plan.before_agents, plan.after_agents, plan.agents_path))

    before_manifest = plan.before_manifest_raw or ""
    after_manifest = (
        serialize_manifest(plan.after_manifest) if plan.after_manifest is not None else ""
    )
    if before_manifest != after_manifest:
        diffs.extend(diff_content(before_manifest, after_manifest, plan.canonical_manifest_path))

    return render_colored_diff(diffs, use_color=use_color)


def render_uninstall_summary(plan: UninstallPlan, use_color: bool = False) -> list[str]:
    """Render a compact summary of an UninstallPlan."""
    lines: list[str] = [f"Workspace: {plan.workspace}"]
    for warning in plan.warnings:
        lines.append(style(f"  ! Warning: {warning}", "yellow", enabled=use_color))

    if plan.agents_action == "rewrite":
        lines.append(f"  ~ update {plan.agents_path} (remove managed block)")
    elif plan.agents_action == "remove":
        lines.append(style(f"  - remove {plan.agents_path} (managed block was only content)", "red", enabled=use_color))

    for action in plan.skill_actions:
        if action.action == "remove_copy":
            lines.append(style(f"  - remove copied skill: {action.name}", "red", enabled=use_color))
        elif action.action == "remove_legacy_link":
            lines.append(style(f"  - remove legacy skill link: {action.name}", "red", enabled=use_color))
        elif action.action == "clean_stale_manifest":
            lines.append(f"  ~ clean stale manifest entry: {action.name}")

    if plan.manifest_path is not None:
        if plan.manifest_action == "remove":
            lines.append(style(f"  - remove manifest: {plan.manifest_path}", "red", enabled=use_color))
        elif plan.manifest_action == "update":
            lines.append(f"  ~ update manifest (preserving modified copies): {plan.manifest_path}")

    return lines


def build_uninstall_diff_lines(plan: UninstallPlan, use_color: bool = False) -> list[str]:
    """Build unified diff lines for AGENTS.md and manifest in an UninstallPlan."""
    diffs: list[str] = []
    if plan.agents_action in ("rewrite", "remove"):
        diffs.extend(diff_content(plan.before_content, plan.after_content, plan.agents_path))

    if plan.manifest_path is not None and plan.manifest_action == "update" and plan.after_manifest is not None:
        before = plan.before_manifest_raw or ""
        after = serialize_manifest(plan.after_manifest)
        diffs.extend(diff_content(before, after, plan.manifest_path))

    return render_colored_diff(diffs, use_color=use_color)


def render_status(status: WorkspaceStatus, use_color: bool = False) -> list[str]:
    """Render read-only WorkspaceStatus lines."""
    lines: list[str] = [
        f"Workspace: {status.workspace}",
        f"Status: {status.summary}",
    ]

    if status.state == "old_version":
        lines.append("Old installation details:")
        for reason in status.old_version_reasons:
            lines.append(f"  - {reason}")
        lines.append(
            f"Run uninstall first: python3 tools/uninstall.py --workspace {status.workspace}"
        )
        for warning in status.warnings:
            lines.append(style(f"Warning: {warning}", "yellow", enabled=use_color))
        return lines

    if status.self_install and status.selected_skills:
        lines.append("Rules: root AGENTS.md is authoritative (not manifest-managed)")
    elif status.selected_rules:
        lines.append(f"Standalone rules: {', '.join(status.selected_rules)}")

    if status.rules_outdated and not status.self_install:
        lines.append(style("  AGENTS.md rules are outdated", "yellow", enabled=use_color))

    if status.skill_details:
        lines.append("Skills:")
        for detail in status.skill_details:
            suffix = f" ({detail.detail})" if detail.detail else ""
            lines.append(f"  - {detail.name}: {detail.status}{suffix}")

    for warning in status.warnings:
        lines.append(style(f"Warning: {warning}", "yellow", enabled=use_color))

    return lines
