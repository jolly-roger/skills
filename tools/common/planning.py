"""Pure planning and read-only status inspection for install, update, and uninstall."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

from common.agents_file import (
    ManagedBlockClassification,
    classify_managed_block,
    compose_agents_markdown,
    managed_block_from_content,
    removed_content,
    updated_content,
    validate_markers,
)
from common.catalog import (
    Catalog,
    load_catalog,
    order_rule_selection,
    resolve_skill_selection,
)
from common.identity import CANONICAL_IDENTITY, InstallationIdentity
from common.skill_files import (
    LegacyLinkInfo,
    SourceSkillSnapshot,
    TargetSkillSnapshot,
    discover_repository_skills,
    inspect_target_skill,
    is_proven_current_checkout_link,
)
from common.skill_manifest import (
    VERSION_1,
    VERSION_2,
    ManifestEntry,
    ManifestSelection,
    SkillManifest,
    SkillManifestEntry,
    WorkspaceManifestClassification,
    compare_skill_inventory,
    create_manifest,
    inspect_workspace_manifests,
    serialize_manifest,
)


class OldInstallationError(ValueError):
    """Raised when an old (v1 or legacy) installation blocks install or update."""


class NotInstalledError(ValueError):
    """Raised when update is invoked on an uninstalled workspace."""


@dataclass(frozen=True)
class Selection:
    skills: tuple[str, ...]
    rules: tuple[str, ...]


@dataclass(frozen=True)
class WorkspaceIdentityStatus:
    state: str  # "fresh", "v2", "old_version"
    self_install: bool
    agents_path: Path
    before_agents: str
    block_class: ManagedBlockClassification
    manifest_class: WorkspaceManifestClassification
    proven_legacy_links: tuple[LegacyLinkInfo, ...]
    foreign_links: tuple[Path, ...]
    unmanaged_entries: tuple[Path, ...]
    old_version_reasons: tuple[str, ...]


@dataclass(frozen=True)
class PlannedSkillInstall:
    name: str
    target_dir: Path
    action: str  # "create", "update", "retire", "remove_deselected"
    source_snapshot: SourceSkillSnapshot | None
    existing_target: TargetSkillSnapshot | None


@dataclass(frozen=True)
class InstallPlan:
    workspace: Path
    agents_path: Path
    agents_action: str  # "keep", "write", "remove"
    before_agents: str
    after_agents: str
    manifest_action: str  # "create", "update", "remove", "keep"
    canonical_manifest_path: Path
    before_manifest_raw: str | None
    after_manifest: SkillManifest | None
    skill_actions: tuple[PlannedSkillInstall, ...]
    resolved_selection: Selection
    catalog_raw_bytes: bytes
    self_install: bool = False
    self_install_rules_ignored: bool = False
    retired_rules: tuple[str, ...] = ()

    @property
    def has_changes(self) -> bool:
        if self.before_agents != self.after_agents:
            return True
        if self.agents_action != "keep":
            return True
        if self.manifest_action == "remove" and self.before_manifest_raw is not None:
            return True
        before_manifest = self.before_manifest_raw or ""
        after_manifest_str = (
            serialize_manifest(self.after_manifest) if self.after_manifest is not None else ""
        )
        if before_manifest != after_manifest_str:
            return True
        return any(
            act.action in ("create", "update", "retire", "remove_deselected")
            for act in self.skill_actions
        )


@dataclass(frozen=True)
class PlannedSkillUninstall:
    name: str
    target_path: Path
    action: str  # "remove_copy", "remove_legacy_link", "clean_stale_manifest"
    raw_symlink: str | None = None
    expected_entries: tuple[ManifestEntry, ...] = ()


@dataclass(frozen=True)
class UninstallPlan:
    workspace: Path
    agents_path: Path
    agents_action: str  # "keep", "rewrite", "remove"
    before_content: str
    after_content: str
    manifest_action: str  # "keep", "update", "remove"
    manifest_path: Path | None
    manifest_identity: InstallationIdentity | None
    before_manifest_raw: str | None
    after_manifest: SkillManifest | None
    skill_actions: tuple[PlannedSkillUninstall, ...]
    warnings: tuple[str, ...] = ()

    @property
    def has_changes(self) -> bool:
        return (
            self.agents_action != "keep"
            or self.manifest_action != "keep"
            or len(self.skill_actions) > 0
        )


@dataclass(frozen=True)
class SkillStatusDetail:
    name: str
    status: str  # "up_to_date", "outdated", "modified", "retired", "missing", "unmanaged"
    detail: str = ""


@dataclass(frozen=True)
class WorkspaceStatus:
    workspace: Path
    state: str  # "not_installed", "up_to_date", "outdated", "old_version", "modified", "unmanaged"
    summary: str
    self_install: bool
    selected_skills: tuple[str, ...] = ()
    selected_rules: tuple[str, ...] = ()
    skill_details: tuple[SkillStatusDetail, ...] = ()
    rules_outdated: bool = False
    old_version_reasons: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()


def validate_workspace_boundaries(workspace: Path) -> tuple[Path, Path]:
    agents_dir = workspace / ".agents"
    skills_dir = agents_dir / "skills"

    if agents_dir.is_symlink() or skills_dir.is_symlink():
        raise ValueError("refusing to operate through a symlinked .agents directory")
    if agents_dir.exists() and not agents_dir.is_dir():
        raise ValueError(f"agents path is not a directory: {agents_dir}")
    if skills_dir.exists() and not skills_dir.is_dir():
        raise ValueError(f"skills path is not a directory: {skills_dir}")

    return agents_dir, skills_dir


def format_old_version_message(workspace: Path, reasons: tuple[str, ...]) -> str:
    reason_lines = "\n".join(f"  - {reason}" for reason in reasons)
    return (
        f"Previous installation detected in {workspace}:\n"
        f"{reason_lines}\n"
        "In-place upgrade from v1 or legacy installations is not supported.\n"
        "Run uninstall first:\n"
        f"  python3 tools/uninstall.py --workspace {workspace}\n"
        "or:\n"
        f"  python3 tools/cli.py uninstall --workspace {workspace}"
    )


def classify_workspace_identity(
    repository_root: Path,
    workspace: Path,
) -> WorkspaceIdentityStatus:
    """Validate and classify workspace markers, manifests, and skill symlinks.

    This function is intentionally catalog-independent so uninstall and old-version
    detection continue to work even if rules/catalog.json or source skills are absent.
    """
    target_agents = workspace / "AGENTS.md"
    if target_agents.is_symlink():
        raise ValueError(f"refusing to operate on symlink: {target_agents}")

    _, skills_dir = validate_workspace_boundaries(workspace)
    self_install = workspace.resolve() == repository_root.resolve()

    before_agents = target_agents.read_text(encoding="utf-8") if target_agents.exists() else ""
    block_class = classify_managed_block(before_agents)
    manifest_class = inspect_workspace_manifests(workspace)

    proven_links: list[LegacyLinkInfo] = []
    foreign_links: list[Path] = []
    unmanaged_entries: list[Path] = []
    managed_names = set(manifest_class.manifest.skills.keys()) if manifest_class.manifest else set()

    if skills_dir.is_dir():
        for entry in sorted(skills_dir.iterdir()):
            if entry.is_symlink():
                try:
                    raw_target = os.readlink(entry)
                except OSError:
                    raw_target = ""
                if entry.name not in managed_names and is_proven_current_checkout_link(
                    entry, raw_target, repository_root, entry.name
                ):
                    proven_links.append(
                        LegacyLinkInfo(
                            name=entry.name,
                            link_path=entry,
                            raw_target=raw_target,
                            proven_current_checkout=True,
                        )
                    )
                elif entry.name not in managed_names:
                    foreign_links.append(entry)
            elif entry.name not in managed_names:
                unmanaged_entries.append(entry)

    reasons: list[str] = []
    if manifest_class.kind == "legacy":
        reasons.append(f"legacy manifest: {manifest_class.manifest_path}")
    elif manifest_class.manifest is not None and manifest_class.manifest.version == VERSION_1:
        reasons.append(f"version 1 manifest: {manifest_class.manifest_path}")

    if block_class.kind == "legacy" and not self_install:
        reasons.append("legacy agent-toolkit markers in AGENTS.md")

    for link in proven_links:
        reasons.append(f"legacy skill symlink: {link.link_path}")

    if reasons:
        state = "old_version"
    elif manifest_class.manifest is not None and manifest_class.manifest.version == VERSION_2:
        state = "v2"
    else:
        state = "fresh"

    return WorkspaceIdentityStatus(
        state=state,
        self_install=self_install,
        agents_path=target_agents,
        before_agents=before_agents,
        block_class=block_class,
        manifest_class=manifest_class,
        proven_legacy_links=tuple(proven_links),
        foreign_links=tuple(foreign_links),
        unmanaged_entries=tuple(unmanaged_entries),
        old_version_reasons=tuple(reasons),
    )


def _initial_selection_from_workspace(
    identity: WorkspaceIdentityStatus,
    catalog: Catalog,
) -> tuple[Selection, tuple[str, ...]]:
    """Derive default Selection for an install/update when no explicit selection is passed."""
    if identity.state == "v2" and identity.manifest_class.manifest is not None:
        recorded = identity.manifest_class.manifest.selection
        if recorded is not None:
            active_skills = tuple(s for s in recorded.skills if s in catalog.skill_map)
            active_rules = tuple(r for r in recorded.rules if r in catalog.rule_map)
            retired_rules = tuple(r for r in recorded.rules if r not in catalog.rule_map)
            resolved_skills, _ = resolve_skill_selection(active_skills, catalog)
            resolved_rules = order_rule_selection(active_rules, catalog)
            return Selection(skills=resolved_skills, rules=resolved_rules), retired_rules

    return Selection(skills=catalog.skill_ids, rules=catalog.rule_ids), ()


def create_install_plan(
    repository_root: Path,
    workspace: Path,
    selection: Selection | None = None,
) -> InstallPlan:
    identity = classify_workspace_identity(repository_root, workspace)
    if identity.state == "old_version":
        raise OldInstallationError(
            format_old_version_message(workspace, identity.old_version_reasons)
        )

    catalog = load_catalog(repository_root)
    _, skills_dir = validate_workspace_boundaries(workspace)

    retired_rules: tuple[str, ...] = ()
    if selection is None:
        effective, retired_rules = _initial_selection_from_workspace(identity, catalog)
    else:
        resolved_skills, _ = resolve_skill_selection(selection.skills, catalog)
        resolved_rules = order_rule_selection(selection.rules, catalog)
        effective = Selection(skills=resolved_skills, rules=resolved_rules)
        if identity.state == "v2" and identity.manifest_class.manifest is not None:
            recorded = identity.manifest_class.manifest.selection
            if recorded is not None:
                retired_rules = tuple(r for r in recorded.rules if r not in catalog.rule_map)

    self_install_rules_ignored = False
    if identity.self_install:
        if effective.rules:
            self_install_rules_ignored = True
        effective = Selection(skills=effective.skills, rules=())

    before_agents = identity.before_agents
    if identity.self_install:
        after_agents = before_agents
        agents_action = "keep"
    else:
        composed = compose_agents_markdown(
            effective.skills,
            effective.rules,
            catalog,
            repository_root,
        )
        block = managed_block_from_content(composed, CANONICAL_IDENTITY)
        if block:
            after_agents = updated_content(before_agents, block, CANONICAL_IDENTITY)
            agents_action = "write" if after_agents != before_agents else "keep"
        else:
            after_agents = removed_content(before_agents)
            if before_agents != after_agents:
                agents_action = "remove" if not after_agents.strip() else "write"
            else:
                agents_action = "keep"

    current_manifest = identity.manifest_class.manifest
    before_manifest_raw = identity.manifest_class.raw_text
    canonical_manifest_path = workspace / CANONICAL_IDENTITY.manifest_relative_path

    sources = discover_repository_skills(repository_root)
    source_map = {s.name: s for s in sources}
    selected_skill_set = set(effective.skills)

    planned_actions: list[PlannedSkillInstall] = []
    new_manifest_skills: dict[str, SkillManifestEntry] = {}

    known_skill_names: set[str] = set(selected_skill_set)
    if current_manifest is not None:
        known_skill_names.update(current_manifest.skills.keys())
    if skills_dir.is_dir():
        for entry in skills_dir.iterdir():
            known_skill_names.add(entry.name)

    conflicts: list[str] = []

    for name in sorted(known_skill_names):
        target = skills_dir / name
        target_snap = (
            inspect_target_skill(target) if target.exists() or target.is_symlink() else None
        )
        source_snap = source_map.get(name)
        manifest_entry = current_manifest.skills.get(name) if current_manifest else None
        is_selected = name in selected_skill_set

        if is_selected and source_snap is not None:
            if target_snap is None or not target_snap.exists:
                planned_actions.append(
                    PlannedSkillInstall(
                        name=name,
                        target_dir=target,
                        action="create",
                        source_snapshot=source_snap,
                        existing_target=target_snap,
                    )
                )
                new_manifest_skills[name] = SkillManifestEntry(
                    name=name,
                    target=f"skills/{name}",
                    entries=source_snap.entries,
                )
            elif target_snap.is_symlink:
                conflicts.append(f"unproven or foreign symlink at skill path: {target}")
            elif not target_snap.is_dir:
                conflicts.append(f"skill path is not a directory: {target}")
            elif manifest_entry is not None:
                if compare_skill_inventory(manifest_entry.entries, target_snap.entries):
                    if source_snap.entries != target_snap.entries:
                        planned_actions.append(
                            PlannedSkillInstall(
                                name=name,
                                target_dir=target,
                                action="update",
                                source_snapshot=source_snap,
                                existing_target=target_snap,
                            )
                        )
                    new_manifest_skills[name] = SkillManifestEntry(
                        name=name,
                        target=f"skills/{name}",
                        entries=source_snap.entries,
                    )
                else:
                    conflicts.append(f"locally modified managed skill copy: {target}")
            else:
                conflicts.append(f"unmanaged skill directory: {target}")
        elif manifest_entry is not None:
            # Either deselected (still in source_map) or retired (removed from source_map)
            action_kind = "remove_deselected" if source_snap is not None else "retire"
            conflict_label = (
                f"locally modified deselected skill copy: {target}"
                if source_snap is not None
                else f"locally modified retired skill copy: {target}"
            )
            if target_snap is not None and target_snap.exists:
                if target_snap.is_dir and compare_skill_inventory(
                    manifest_entry.entries, target_snap.entries
                ):
                    planned_actions.append(
                        PlannedSkillInstall(
                            name=name,
                            target_dir=target,
                            action=action_kind,
                            source_snapshot=None,
                            existing_target=target_snap,
                        )
                    )
                else:
                    conflicts.append(conflict_label)
        elif target_snap is not None and target_snap.is_symlink:
            # Foreign/unproven symlink at unselected path is preserved unless selected
            pass

    if conflicts:
        details = "\n".join(f"  {c}" for c in conflicts)
        raise ValueError(f"installation conflict detected:\n{details}")

    if not effective.skills and not effective.rules:
        after_manifest = None
        manifest_action = "remove" if identity.manifest_class.manifest_path is not None else "keep"
    else:
        after_manifest = create_manifest(
            new_manifest_skills,
            identity=CANONICAL_IDENTITY,
            version=VERSION_2,
            selection=ManifestSelection(skills=effective.skills, rules=effective.rules),
        )
        manifest_action = "update" if identity.manifest_class.kind == "canonical" else "create"

    return InstallPlan(
        workspace=workspace,
        agents_path=identity.agents_path,
        agents_action=agents_action,
        before_agents=before_agents,
        after_agents=after_agents,
        manifest_action=manifest_action,
        canonical_manifest_path=canonical_manifest_path,
        before_manifest_raw=before_manifest_raw,
        after_manifest=after_manifest,
        skill_actions=tuple(planned_actions),
        resolved_selection=effective,
        catalog_raw_bytes=catalog.raw_bytes,
        self_install=identity.self_install,
        self_install_rules_ignored=self_install_rules_ignored,
        retired_rules=retired_rules,
    )


def create_update_plan(repository_root: Path, workspace: Path) -> InstallPlan:
    identity = classify_workspace_identity(repository_root, workspace)
    if identity.state == "old_version":
        raise OldInstallationError(
            format_old_version_message(workspace, identity.old_version_reasons)
        )
    if identity.state != "v2":
        raise NotInstalledError(
            f"Workspace is not installed; run 'install' first ({workspace})"
        )
    return create_install_plan(repository_root, workspace, selection=None)


def create_uninstall_plan(repository_root: Path, workspace: Path) -> UninstallPlan:
    """Create a catalog-independent safe uninstall plan for v2, v1, and legacy workspaces."""
    target = workspace / "AGENTS.md"
    if target.is_symlink():
        raise ValueError(f"refusing to operate on symlink: {target}")

    _, skills_dir = validate_workspace_boundaries(workspace)
    self_uninstall = workspace.resolve() == repository_root.resolve()

    before = target.read_text(encoding="utf-8") if target.exists() else ""
    validate_markers(before)
    block_class = classify_managed_block(before)

    if self_uninstall or not target.exists() or block_class.kind == "none":
        agents_action = "keep"
        after = before
    else:
        after = removed_content(before)
        agents_action = "remove" if not after.strip() else "rewrite"

    manifest_class = inspect_workspace_manifests(workspace)
    manifest = manifest_class.manifest
    before_manifest_raw = manifest_class.raw_text
    manifest_path = manifest_class.manifest_path
    manifest_identity = manifest_class.identity

    skill_actions: list[PlannedSkillUninstall] = []
    warnings: list[str] = []
    retained_manifest_skills: dict[str, SkillManifestEntry] = {}
    processed_names: set[str] = set()

    if manifest is not None:
        for name, m_skill in manifest.skills.items():
            processed_names.add(name)
            target_path = skills_dir / name
            snap = (
                inspect_target_skill(target_path)
                if target_path.exists() or target_path.is_symlink()
                else None
            )

            if snap is None or not snap.exists:
                skill_actions.append(
                    PlannedSkillUninstall(
                        name=name,
                        target_path=target_path,
                        action="clean_stale_manifest",
                    )
                )
            elif snap.is_dir:
                if compare_skill_inventory(m_skill.entries, snap.entries):
                    skill_actions.append(
                        PlannedSkillUninstall(
                            name=name,
                            target_path=target_path,
                            action="remove_copy",
                            expected_entries=snap.entries,
                        )
                    )
                else:
                    retained_manifest_skills[name] = m_skill
                    warnings.append(f"preserving modified managed skill copy: {target_path}")
            else:
                retained_manifest_skills[name] = m_skill
                warnings.append(
                    f"preserving modified managed skill (unexpected type): {target_path}"
                )

    if skills_dir.is_dir():
        for entry in sorted(skills_dir.iterdir()):
            if entry.name in processed_names:
                continue
            if entry.is_symlink():
                try:
                    raw_target = os.readlink(entry)
                except OSError:
                    raw_target = ""

                if is_proven_current_checkout_link(
                    entry, raw_target, repository_root, entry.name
                ):
                    skill_actions.append(
                        PlannedSkillUninstall(
                            name=entry.name,
                            target_path=entry,
                            action="remove_legacy_link",
                            raw_symlink=raw_target,
                        )
                    )
                else:
                    if not entry.exists():
                        warnings.append(
                            f"preserving unproven dangling skill link: {entry} -> {raw_target}"
                        )
                    else:
                        warnings.append(f"preserving unproven or foreign skill link: {entry}")

    if manifest is not None and manifest_identity is not None:
        if not retained_manifest_skills:
            manifest_action = "remove"
            after_manifest = None
        else:
            if manifest.version == VERSION_2:
                retained_order = tuple(
                    s for s in (manifest.selection.skills if manifest.selection else ())
                    if s in retained_manifest_skills
                ) or tuple(sorted(retained_manifest_skills.keys()))
                candidate_manifest = create_manifest(
                    retained_manifest_skills,
                    identity=manifest_identity,
                    version=VERSION_2,
                    selection=ManifestSelection(skills=retained_order, rules=()),
                )
            else:
                candidate_manifest = create_manifest(
                    retained_manifest_skills,
                    identity=manifest_identity,
                    version=VERSION_1,
                )
            if serialize_manifest(candidate_manifest) == before_manifest_raw:
                manifest_action = "keep"
                after_manifest = None
            else:
                manifest_action = "update"
                after_manifest = candidate_manifest
    else:
        manifest_action = "keep"
        after_manifest = None

    return UninstallPlan(
        workspace=workspace,
        agents_path=target,
        agents_action=agents_action,
        before_content=before,
        after_content=after,
        manifest_action=manifest_action,
        manifest_path=manifest_path,
        manifest_identity=manifest_identity,
        before_manifest_raw=before_manifest_raw,
        after_manifest=after_manifest,
        skill_actions=tuple(skill_actions),
        warnings=tuple(warnings),
    )


def inspect_workspace_status(repository_root: Path, workspace: Path) -> WorkspaceStatus:
    """Inspect workspace installation status without mutating anything."""
    identity = classify_workspace_identity(repository_root, workspace)
    warnings: list[str] = [
        f"unproven or foreign skill link: {link}" for link in identity.foreign_links
    ]

    if identity.state == "old_version":
        return WorkspaceStatus(
            workspace=workspace,
            state="old_version",
            summary="Old v1/legacy installation — run Uninstall first",
            self_install=identity.self_install,
            old_version_reasons=identity.old_version_reasons,
            warnings=tuple(warnings),
        )

    if identity.state == "fresh":
        if identity.unmanaged_entries or identity.foreign_links:
            details = tuple(
                SkillStatusDetail(name=p.name, status="unmanaged", detail=str(p))
                for p in (*identity.unmanaged_entries, *identity.foreign_links)
            )
            return WorkspaceStatus(
                workspace=workspace,
                state="unmanaged",
                summary=f"Not installed ({len(details)} unmanaged skill entry/entries)",
                self_install=identity.self_install,
                skill_details=details,
                warnings=tuple(warnings),
            )
        return WorkspaceStatus(
            workspace=workspace,
            state="not_installed",
            summary="Not installed",
            self_install=identity.self_install,
        )

    # Compatible v2 installation: load catalog and source skills for detailed comparison.
    manifest = identity.manifest_class.manifest
    assert manifest is not None and manifest.selection is not None

    catalog = load_catalog(repository_root)
    sources = {s.name: s for s in discover_repository_skills(repository_root)}
    _, skills_dir = validate_workspace_boundaries(workspace)

    details: list[SkillStatusDetail] = []
    has_modified = False
    has_outdated = False

    for name, m_entry in manifest.skills.items():
        target_dir = skills_dir / name
        snap = (
            inspect_target_skill(target_dir)
            if target_dir.exists() or target_dir.is_symlink()
            else None
        )
        source_snap = sources.get(name)

        if snap is None or not snap.exists:
            has_outdated = True
            details.append(SkillStatusDetail(name=name, status="missing", detail="missing on disk"))
        elif not snap.is_dir or not compare_skill_inventory(m_entry.entries, snap.entries):
            has_modified = True
            details.append(SkillStatusDetail(name=name, status="modified", detail="locally modified"))
        elif source_snap is None:
            has_outdated = True
            details.append(SkillStatusDetail(name=name, status="retired", detail="removed from repository"))
        elif source_snap.entries != snap.entries:
            has_outdated = True
            details.append(SkillStatusDetail(name=name, status="outdated", detail="update available"))
        else:
            details.append(SkillStatusDetail(name=name, status="up_to_date"))

    for entry in identity.unmanaged_entries:
        details.append(SkillStatusDetail(name=entry.name, status="unmanaged", detail=str(entry)))

    rules_outdated = False
    if not identity.self_install:
        active_skills = tuple(s for s in manifest.selection.skills if s in catalog.skill_map)
        active_rules = tuple(r for r in manifest.selection.rules if r in catalog.rule_map)
        composed = compose_agents_markdown(active_skills, active_rules, catalog, repository_root)
        expected_block = managed_block_from_content(composed, CANONICAL_IDENTITY)
        expected_agents = (
            updated_content(identity.before_agents, expected_block, CANONICAL_IDENTITY)
            if expected_block
            else removed_content(identity.before_agents)
        )
        if expected_agents != identity.before_agents or len(active_rules) != len(manifest.selection.rules):
            rules_outdated = True
            has_outdated = True

    if has_modified:
        state = "modified"
    elif has_outdated:
        state = "outdated"
    else:
        state = "up_to_date"

    skill_count = len(manifest.selection.skills)
    if identity.self_install:
        rules_desc = "root AGENTS.md authoritative (not manifest-managed)"
    else:
        rule_count = len(manifest.selection.rules)
        rules_desc = f"{rule_count} rule{'s' if rule_count != 1 else ''}"

    skill_desc = f"{skill_count} skill{'s' if skill_count != 1 else ''}"
    if state == "up_to_date":
        summary = f"{skill_desc}, {rules_desc} installed (up to date)"
    elif state == "outdated":
        summary = f"{skill_desc}, {rules_desc} installed (updates available)"
    else:
        summary = f"{skill_desc}, {rules_desc} installed (local modifications detected)"

    return WorkspaceStatus(
        workspace=workspace,
        state=state,
        summary=summary,
        self_install=identity.self_install,
        selected_skills=manifest.selection.skills,
        selected_rules=manifest.selection.rules,
        skill_details=tuple(details),
        rules_outdated=rules_outdated,
        warnings=tuple(warnings),
    )
