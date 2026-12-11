"""Declarative skill and standalone rule catalog loading, validation, and dependency resolution."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
from typing import Iterable

_CATALOG_ID_REGEX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_SKILL_CATEGORIES = ("engineering", "language", "workflow")
_RULE_CATEGORIES = ("safety", "conventions")


@dataclass(frozen=True)
class CatalogSkill:
    id: str
    label: str
    category: str
    description: str
    requires: tuple[str, ...]
    rule_file: str | None


@dataclass(frozen=True)
class CatalogRule:
    id: str
    label: str
    category: str
    description: str
    rule_file: str


@dataclass(frozen=True)
class Catalog:
    version: int
    skills: tuple[CatalogSkill, ...]
    standalone_rules: tuple[CatalogRule, ...]
    raw_bytes: bytes

    @property
    def skill_ids(self) -> tuple[str, ...]:
        return tuple(skill.id for skill in self.skills)

    @property
    def rule_ids(self) -> tuple[str, ...]:
        return tuple(rule.id for rule in self.standalone_rules)

    @property
    def skill_map(self) -> dict[str, CatalogSkill]:
        return {skill.id: skill for skill in self.skills}

    @property
    def rule_map(self) -> dict[str, CatalogRule]:
        return {rule.id: rule for rule in self.standalone_rules}


def validate_catalog_id(identifier: str, kind: str = "catalog") -> str:
    """Validate safe identifier syntax for catalog skills and standalone rules."""
    if not isinstance(identifier, str) or not _CATALOG_ID_REGEX.match(identifier):
        raise ValueError(f"invalid {kind} identifier: {identifier!r}")
    return identifier


def _validate_non_empty_string(value: object, field_name: str, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context} field {field_name!r} must be a non-empty string")
    return value


def _validate_rule_file_path(
    raw_path: object,
    repository_root: Path,
    expected_prefix: str,
    context: str,
) -> str:
    if not isinstance(raw_path, str) or not raw_path or raw_path.startswith("/") or "\\" in raw_path:
        raise ValueError(f"{context} has invalid rule_file path: {raw_path!r}")

    posix = PurePosixPath(raw_path)
    if any(part in ("", ".", "..") for part in posix.parts):
        raise ValueError(f"{context} rule_file cannot contain traversal or relative parts: {raw_path!r}")

    normalized = str(posix)
    if normalized != raw_path:
        raise ValueError(f"{context} rule_file path {raw_path!r} is not normalized")

    expected_parts = PurePosixPath(expected_prefix).parts
    if len(posix.parts) <= len(expected_parts) or posix.parts[: len(expected_parts)] != expected_parts:
        raise ValueError(f"{context} rule_file must reside under {expected_prefix!r}: {raw_path!r}")

    # Verify no symlinks along the path under repository_root and that target is a regular file.
    rules_root = repository_root / "rules"
    subtree_root = repository_root / PurePosixPath(expected_prefix)
    for check_dir in (rules_root, subtree_root):
        if check_dir.is_symlink() or not check_dir.is_dir():
            raise ValueError(f"rules directory is missing or symlinked: {check_dir}")

    current = repository_root
    for part in posix.parts:
        current = current / part
        try:
            st = current.lstat()
        except FileNotFoundError as err:
            raise ValueError(f"{context} rule_file does not exist: {raw_path!r}") from err
        if stat.S_ISLNK(st.st_mode):
            raise ValueError(f"{context} rule_file path cannot traverse symlinks: {raw_path!r}")

    if not stat.S_ISREG(current.lstat().st_mode):
        raise ValueError(f"{context} rule_file must be a regular file: {raw_path!r}")

    resolved_subtree = subtree_root.resolve()
    resolved_target = current.resolve()
    try:
        resolved_target.relative_to(resolved_subtree)
    except ValueError as err:
        raise ValueError(
            f"{context} rule_file escapes designated subtree {expected_prefix!r}: {raw_path!r}"
        ) from err

    return normalized


def _check_dependency_cycles(skills: tuple[CatalogSkill, ...]) -> None:
    skill_map = {skill.id: skill for skill in skills}
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited

    def visit(skill_id: str, stack: list[str]) -> None:
        current_state = state.get(skill_id, 0)
        if current_state == 1:
            cycle = " -> ".join([*stack[stack.index(skill_id) :], skill_id])
            raise ValueError(f"cyclic skill dependency detected: {cycle}")
        if current_state == 2:
            return
        state[skill_id] = 1
        stack.append(skill_id)
        for dep_id in skill_map[skill_id].requires:
            visit(dep_id, stack)
        stack.pop()
        state[skill_id] = 2

    for skill in skills:
        if state.get(skill.id, 0) == 0:
            visit(skill.id, [])


def _validate_skills_directory_parity(repository_root: Path, catalog_skill_ids: set[str]) -> None:
    skills_dir = repository_root / "skills"
    if skills_dir.is_symlink() or not skills_dir.is_dir():
        raise ValueError(f"repository skills directory is missing or invalid: {skills_dir}")

    discovered_dirs: set[str] = set()
    for entry in sorted(os.scandir(skills_dir), key=lambda item: item.name):
        entry_path = Path(entry.path)
        st = entry.stat(follow_symlinks=False)
        if stat.S_ISLNK(st.st_mode):
            raise ValueError(f"skill entry cannot be a symlink: {entry_path}")
        if stat.S_ISDIR(st.st_mode):
            skill_md = entry_path / "SKILL.md"
            if skill_md.is_symlink() or not skill_md.is_file():
                raise ValueError(f"skill directory {entry.name!r} must contain a regular SKILL.md")
            discovered_dirs.add(entry.name)

    missing_from_catalog = sorted(discovered_dirs - catalog_skill_ids)
    if missing_from_catalog:
        raise ValueError(f"skills present in skills/ missing from catalog: {', '.join(missing_from_catalog)}")

    missing_from_disk = sorted(catalog_skill_ids - discovered_dirs)
    if missing_from_disk:
        raise ValueError(f"catalog skills missing from skills/: {', '.join(missing_from_disk)}")


def load_catalog(repository_root: Path) -> Catalog:
    """Load and validate rules/catalog.json against repository_root."""
    catalog_path = repository_root / "rules" / "catalog.json"
    if catalog_path.is_symlink() or not catalog_path.is_file():
        raise ValueError(f"catalog file is missing or not a regular file: {catalog_path}")

    raw_bytes = catalog_path.read_bytes()
    try:
        data = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as err:
        raise ValueError(f"invalid catalog JSON: {err}") from err

    if not isinstance(data, dict):
        raise ValueError("catalog root must be a JSON object")

    version = data.get("version")
    if version != 1:
        raise ValueError(f"unsupported catalog version: {version!r}")

    raw_skills = data.get("skills")
    raw_rules = data.get("standalone_rules")
    if not isinstance(raw_skills, list):
        raise ValueError("catalog 'skills' must be a list")
    if not isinstance(raw_rules, list):
        raise ValueError("catalog 'standalone_rules' must be a list")

    skills: list[CatalogSkill] = []
    seen_skill_ids: set[str] = set()
    for item in raw_skills:
        if not isinstance(item, dict):
            raise ValueError("catalog skill entry must be a JSON object")
        skill_id = validate_catalog_id(item.get("id"), kind="skill")
        if skill_id in seen_skill_ids:
            raise ValueError(f"duplicate catalog skill id: {skill_id!r}")
        seen_skill_ids.add(skill_id)

        context = f"catalog skill {skill_id!r}"
        label = _validate_non_empty_string(item.get("label"), "label", context)
        category = _validate_non_empty_string(item.get("category"), "category", context)
        if category not in _SKILL_CATEGORIES:
            raise ValueError(f"{context} has invalid category {category!r}")
        description = _validate_non_empty_string(item.get("description"), "description", context)

        requires_raw = item.get("requires")
        if not isinstance(requires_raw, list) or not all(isinstance(r, str) for r in requires_raw):
            raise ValueError(f"{context} 'requires' must be a list of strings")
        requires = tuple(validate_catalog_id(req, kind="dependency") for req in requires_raw)

        rule_file_raw = item.get("rule_file")
        if rule_file_raw is None:
            rule_file: str | None = None
        else:
            rule_file = _validate_rule_file_path(
                rule_file_raw, repository_root, "rules/skills", context
            )

        skills.append(
            CatalogSkill(
                id=skill_id,
                label=label,
                category=category,
                description=description,
                requires=requires,
                rule_file=rule_file,
            )
        )

    for skill in skills:
        for dep_id in skill.requires:
            if dep_id not in seen_skill_ids:
                raise ValueError(f"catalog skill {skill.id!r} requires unknown skill {dep_id!r}")

    skills_tuple = tuple(skills)
    _check_dependency_cycles(skills_tuple)
    _validate_skills_directory_parity(repository_root, seen_skill_ids)

    rules: list[CatalogRule] = []
    seen_rule_ids: set[str] = set()
    for item in raw_rules:
        if not isinstance(item, dict):
            raise ValueError("catalog standalone_rule entry must be a JSON object")
        rule_id = validate_catalog_id(item.get("id"), kind="rule")
        if rule_id in seen_rule_ids:
            raise ValueError(f"duplicate catalog rule id: {rule_id!r}")
        seen_rule_ids.add(rule_id)

        context = f"catalog rule {rule_id!r}"
        label = _validate_non_empty_string(item.get("label"), "label", context)
        category = _validate_non_empty_string(item.get("category"), "category", context)
        if category not in _RULE_CATEGORIES:
            raise ValueError(f"{context} has invalid category {category!r}")
        description = _validate_non_empty_string(item.get("description"), "description", context)
        rule_file = _validate_rule_file_path(
            item.get("rule_file"), repository_root, "rules/standalone", context
        )

        rules.append(
            CatalogRule(
                id=rule_id,
                label=label,
                category=category,
                description=description,
                rule_file=rule_file,
            )
        )

    return Catalog(
        version=version,
        skills=skills_tuple,
        standalone_rules=tuple(rules),
        raw_bytes=raw_bytes,
    )


def resolve_skill_selection(
    selected_ids: Iterable[str],
    catalog: Catalog,
) -> tuple[tuple[str, ...], dict[str, tuple[str, ...]]]:
    """Return dependency-closed skill IDs in canonical order and required-by dependents map."""
    skill_map = catalog.skill_map
    initial = list(selected_ids)
    for skill_id in initial:
        if skill_id not in skill_map:
            raise ValueError(f"unknown skill identifier: {skill_id!r}")

    resolved_set: set[str] = set()
    queue = list(initial)
    while queue:
        current = queue.pop(0)
        if current in resolved_set:
            continue
        resolved_set.add(current)
        for dep_id in skill_map[current].requires:
            if dep_id not in resolved_set:
                queue.append(dep_id)

    ordered = tuple(skill.id for skill in catalog.skills if skill.id in resolved_set)

    # Compute transitive dependents within resolved_set for each skill.
    transitive_deps_cache: dict[str, set[str]] = {}

    def _all_requires(skill_id: str) -> set[str]:
        if skill_id in transitive_deps_cache:
            return transitive_deps_cache[skill_id]
        deps: set[str] = set()
        for direct in skill_map[skill_id].requires:
            deps.add(direct)
            deps.update(_all_requires(direct))
        transitive_deps_cache[skill_id] = deps
        return deps

    required_by: dict[str, tuple[str, ...]] = {}
    for skill_id in ordered:
        dependents = tuple(
            candidate
            for candidate in ordered
            if candidate != skill_id and skill_id in _all_requires(candidate)
        )
        required_by[skill_id] = dependents

    return ordered, required_by


def find_dependents(
    skill_id: str,
    selected_ids: Iterable[str],
    catalog: Catalog,
) -> tuple[str, ...]:
    """Return currently selected skill IDs (in canonical order) that depend on skill_id."""
    skill_map = catalog.skill_map
    if skill_id not in skill_map:
        raise ValueError(f"unknown skill identifier: {skill_id!r}")

    selected_set = set(selected_ids)
    for sid in selected_set:
        if sid not in skill_map:
            raise ValueError(f"unknown skill identifier: {sid!r}")

    def _depends_on(candidate: str, target: str) -> bool:
        stack = list(skill_map[candidate].requires)
        seen: set[str] = set()
        while stack:
            dep = stack.pop()
            if dep == target:
                return True
            if dep not in seen:
                seen.add(dep)
                stack.extend(skill_map[dep].requires)
        return False

    return tuple(
        skill.id
        for skill in catalog.skills
        if skill.id in selected_set and skill.id != skill_id and _depends_on(skill.id, skill_id)
    )


def order_rule_selection(selected_ids: Iterable[str], catalog: Catalog) -> tuple[str, ...]:
    """Validate and return standalone rule IDs in canonical catalog order."""
    rule_map = catalog.rule_map
    selected_set: set[str] = set()
    for rule_id in selected_ids:
        if rule_id not in rule_map:
            raise ValueError(f"unknown standalone rule identifier: {rule_id!r}")
        selected_set.add(rule_id)
    return tuple(rule.id for rule in catalog.standalone_rules if rule.id in selected_set)
