"""Precondition revalidation, staged apply, backup, and rollback execution."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys

from common.agents_file import (
    compose_agents_markdown,
    managed_block_from_content,
    removed_content,
    updated_content,
)
from common.catalog import load_catalog
from common.filesystem import remove_empty_directory, write_atomically
from common.identity import CANONICAL_IDENTITY
from common.planning import (
    InstallPlan,
    UninstallPlan,
    validate_workspace_boundaries,
)
from common.skill_files import (
    inspect_source_skill,
    inspect_target_skill,
    stage_skill_copy,
)
from common.skill_manifest import (
    inspect_workspace_manifests,
    serialize_manifest,
)


def validate_install_preconditions(plan: InstallPlan, repository_root: Path) -> None:
    validate_workspace_boundaries(plan.workspace)

    catalog_path = repository_root / "rules" / "catalog.json"
    if catalog_path.is_symlink() or not catalog_path.is_file():
        raise ValueError("rules/catalog.json changed since preview; rerun the installer")
    if catalog_path.read_bytes() != plan.catalog_raw_bytes:
        raise ValueError("rules/catalog.json changed since preview; rerun the installer")

    current_agents = plan.agents_path.read_text(encoding="utf-8") if plan.agents_path.exists() else ""
    if current_agents != plan.before_agents:
        raise ValueError("workspace changed since preview; rerun the installer")

    if not plan.self_install:
        catalog = load_catalog(repository_root)
        composed = compose_agents_markdown(
            plan.resolved_selection.skills,
            plan.resolved_selection.rules,
            catalog,
            repository_root,
        )
        block = managed_block_from_content(composed, CANONICAL_IDENTITY)
        recomputed_agents = (
            updated_content(plan.before_agents, block, CANONICAL_IDENTITY)
            if block
            else removed_content(plan.before_agents)
        )
        if recomputed_agents != plan.after_agents:
            raise ValueError("rule fragments changed since preview; rerun the installer")

    manifest_class = inspect_workspace_manifests(plan.workspace)
    if plan.before_manifest_raw is not None:
        if manifest_class.kind != "canonical" or manifest_class.raw_text != plan.before_manifest_raw:
            raise ValueError("workspace manifest changed since preview; rerun the installer")
    else:
        if manifest_class.kind != "none":
            raise ValueError("workspace manifest was created since preview; rerun the installer")

    for action in plan.skill_actions:
        if action.source_snapshot is not None:
            source_current = inspect_source_skill(action.source_snapshot.source_dir)
            if source_current.entries != action.source_snapshot.entries:
                raise ValueError(
                    f"source skill {action.name} changed since preview; rerun the installer"
                )

        target_current = (
            inspect_target_skill(action.target_dir)
            if action.target_dir.exists() or action.target_dir.is_symlink()
            else None
        )
        if action.action in ("update", "retire", "remove_deselected"):
            if (
                not target_current
                or not action.existing_target
                or target_current.entries != action.existing_target.entries
            ):
                raise ValueError(
                    f"target skill {action.name} changed since preview; rerun the installer"
                )
        elif action.action == "create":
            if target_current and target_current.exists:
                raise ValueError(
                    f"target skill {action.name} was created since preview; rerun the installer"
                )


def apply_install_plan(plan: InstallPlan, repository_root: Path) -> None:
    validate_install_preconditions(plan, repository_root)

    agents_dir = plan.workspace / ".agents"
    skills_dir = agents_dir / "skills"

    needs_skills_dir = any(act.action in ("create", "update") for act in plan.skill_actions)
    needs_agents_dir = needs_skills_dir or plan.after_manifest is not None

    if needs_skills_dir:
        skills_dir.mkdir(parents=True, exist_ok=True)
    elif needs_agents_dir:
        agents_dir.mkdir(parents=True, exist_ok=True)

    staging_temp_parent: Path | None = None
    backup_dir: Path | None = None
    if needs_skills_dir or any(
        act.action in ("update", "retire", "remove_deselected") for act in plan.skill_actions
    ):
        agents_dir.mkdir(parents=True, exist_ok=True)
        staging_temp_parent = agents_dir / ".staging_tmp"
        staging_temp_parent.mkdir(parents=True, exist_ok=True)
        backup_dir = agents_dir / ".backup_tmp"
        backup_dir.mkdir(parents=True, exist_ok=True)

    backups: list[tuple[Path, Path]] = []
    staged_copies: list[tuple[Path, Path]] = []

    try:
        # Step 1: Stage all new/updated copies
        if staging_temp_parent is not None:
            for action in plan.skill_actions:
                if action.action in ("create", "update") and action.source_snapshot is not None:
                    staged = stage_skill_copy(action.source_snapshot, staging_temp_parent)
                    staged_copies.append((staged, action.target_dir))

        # Step 2: Backup existing targets for update, retire, or remove_deselected
        if backup_dir is not None:
            for action in plan.skill_actions:
                if action.action in ("update", "retire", "remove_deselected"):
                    bk = backup_dir / f"{action.name}.bak"
                    action.target_dir.rename(bk)
                    backups.append((action.target_dir, bk))

        # Step 3: Move staged copies into targets
        for staged, target in staged_copies:
            staged.rename(target)

        # Step 4: Write or remove AGENTS.md if changed
        if plan.agents_action == "write":
            write_atomically(plan.agents_path, plan.after_agents)
        elif plan.agents_action == "remove":
            plan.agents_path.unlink(missing_ok=True)

        # Step 5: Write or remove canonical manifest
        if plan.manifest_action == "remove":
            plan.canonical_manifest_path.unlink(missing_ok=True)
        elif plan.manifest_action in ("create", "update") and plan.after_manifest is not None:
            manifest_content = serialize_manifest(plan.after_manifest)
            write_atomically(plan.canonical_manifest_path, manifest_content)

    except Exception as error:
        # Rollback staged creations
        for _, target in staged_copies:
            if target.exists() and not any(b[0] == target for b in backups):
                if target.is_dir() and not target.is_symlink():
                    shutil.rmtree(target, ignore_errors=True)
                else:
                    target.unlink(missing_ok=True)

        # Restore backed-up directories
        for target, bk in reversed(backups):
            if bk.exists() or bk.is_symlink():
                if target.exists() or target.is_symlink():
                    if target.is_dir() and not target.is_symlink():
                        shutil.rmtree(target, ignore_errors=True)
                    else:
                        target.unlink(missing_ok=True)
                bk.rename(target)

        # Restore AGENTS.md
        if plan.before_agents != plan.after_agents:
            if plan.before_agents:
                write_atomically(plan.agents_path, plan.before_agents)
            else:
                plan.agents_path.unlink(missing_ok=True)

        # Restore canonical manifest
        if plan.before_manifest_raw is not None:
            write_atomically(plan.canonical_manifest_path, plan.before_manifest_raw)
        else:
            plan.canonical_manifest_path.unlink(missing_ok=True)

        if staging_temp_parent is not None:
            shutil.rmtree(staging_temp_parent, ignore_errors=True)
        if backup_dir is not None:
            shutil.rmtree(backup_dir, ignore_errors=True)
        raise RuntimeError(f"installation failed and was rolled back: {error}") from error

    if staging_temp_parent is not None:
        shutil.rmtree(staging_temp_parent, ignore_errors=True)
    if backup_dir is not None:
        shutil.rmtree(backup_dir, ignore_errors=True)

    if plan.manifest_action == "remove":
        try:
            remove_empty_directory(skills_dir)
            remove_empty_directory(agents_dir)
        except OSError as error:
            sys.stderr.write(f"Warning: directory cleanup failed: {error}\n")


def validate_uninstall_preconditions(plan: UninstallPlan, repository_root: Path) -> None:
    validate_workspace_boundaries(plan.workspace)

    current_agents = plan.agents_path.read_text(encoding="utf-8") if plan.agents_path.exists() else ""
    if current_agents != plan.before_content:
        raise ValueError("workspace changed since preview; rerun the uninstaller")

    manifest_class = inspect_workspace_manifests(plan.workspace)
    if plan.manifest_path is not None:
        if (
            manifest_class.manifest_path != plan.manifest_path
            or manifest_class.raw_text != plan.before_manifest_raw
        ):
            raise ValueError("workspace manifest changed since preview; rerun the uninstaller")
    else:
        if manifest_class.kind != "none":
            raise ValueError("workspace manifest was created since preview; rerun the uninstaller")

    for action in plan.skill_actions:
        if action.action == "remove_copy":
            snap = inspect_target_skill(action.target_path)
            if not snap.exists or not snap.is_dir or snap.entries != action.expected_entries:
                raise ValueError(
                    f"workspace changed before removing {action.target_path}; rerun the uninstaller"
                )
        elif action.action == "remove_legacy_link":
            if not action.target_path.is_symlink():
                raise ValueError(
                    f"workspace changed before removing {action.target_path}; rerun the uninstaller"
                )
            try:
                raw = os.readlink(action.target_path)
            except OSError as err:
                raise ValueError(
                    f"workspace changed before removing {action.target_path}; rerun the uninstaller"
                ) from err
            if raw != action.raw_symlink:
                raise ValueError(
                    f"workspace changed before removing {action.target_path}; rerun the uninstaller"
                )


def apply_uninstall_plan(plan: UninstallPlan, repository_root: Path) -> None:
    validate_uninstall_preconditions(plan, repository_root)

    agents_dir = plan.workspace / ".agents"
    skills_dir = agents_dir / "skills"

    backup_dir = agents_dir / ".uninstall_backup_tmp"
    backup_dir.mkdir(parents=True, exist_ok=True)

    backups: list[tuple[Path, Path, str]] = []

    try:
        for action in plan.skill_actions:
            if action.action == "remove_copy":
                bk = backup_dir / f"{action.name}.bak"
                action.target_path.rename(bk)
                backups.append((action.target_path, bk, "dir"))
            elif action.action == "remove_legacy_link":
                bk = backup_dir / f"{action.name}.bak"
                bk.symlink_to(action.raw_symlink or "")
                action.target_path.unlink()
                backups.append((action.target_path, bk, "symlink"))

        if plan.agents_action == "rewrite":
            write_atomically(plan.agents_path, plan.after_content)
        elif plan.agents_action == "remove":
            plan.agents_path.unlink()

        if plan.manifest_path is not None:
            if plan.manifest_action == "remove":
                plan.manifest_path.unlink(missing_ok=True)
            elif plan.manifest_action == "update" and plan.after_manifest is not None:
                manifest_content = serialize_manifest(plan.after_manifest)
                write_atomically(plan.manifest_path, manifest_content)

    except Exception as error:
        for target, bk, _ in reversed(backups):
            if bk.exists() or bk.is_symlink():
                if target.exists() or target.is_symlink():
                    if target.is_dir() and not target.is_symlink():
                        shutil.rmtree(target, ignore_errors=True)
                    else:
                        target.unlink(missing_ok=True)
                bk.rename(target)

        if plan.agents_action in ("rewrite", "remove"):
            if plan.before_content:
                write_atomically(plan.agents_path, plan.before_content)
            else:
                plan.agents_path.unlink(missing_ok=True)

        if plan.manifest_path is not None and plan.before_manifest_raw is not None:
            write_atomically(plan.manifest_path, plan.before_manifest_raw)

        shutil.rmtree(backup_dir, ignore_errors=True)
        raise RuntimeError(f"uninstallation failed and was rolled back: {error}") from error

    shutil.rmtree(backup_dir, ignore_errors=True)

    try:
        remove_empty_directory(skills_dir)
        remove_empty_directory(agents_dir)
    except OSError as error:
        sys.stderr.write(f"Warning: directory cleanup failed: {error}\n")
