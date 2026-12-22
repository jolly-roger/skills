# P-00011: Implementation Plan Skill Integration

## Status

Implemented

## Date

2026-12-22

## Objective

Integrate the implementation planning skill staged in `raw-skills/implementation-plan-skill/` as a first-class library skill (`skills/implementation-plan/`) with a paired `AGENTS.md` activation rule fragment (`rules/skills/implementation-plan.md`), following the same catalog, modular rule composition, and manifest-backed installation conventions used by the existing skills in this repository.

Sanitize organization- and project-specific examples in the integrated copy while preserving all strict planning, scoping, and verification rules verbatim in spirit. Retire `docs/plans/TEMPLATE.md` so future implementation plans in this repository use `skills/implementation-plan/templates/plan.md`.

## Scope

- Add `skills/implementation-plan/` containing regular, non-symlink files (normalized to `0644` permissions; directories `0755`) adapted and sanitized from `raw-skills/implementation-plan-skill/implementation-plan/`:
  - `SKILL.md`
  - `templates/plan.md`
  - `references/acceptance-and-verification.md`
  - `references/discovery-and-evidence.md`
  - `references/implementation-detail.md`
  - `references/plan-lifecycle.md`
  - `references/rollout-and-coordination.md`
  - `references/scope-and-boundaries.md`
  - `references/template-and-sections.md`
- Add `rules/skills/implementation-plan.md` (`## Implementation Planning`), adapted and sanitized from `raw-skills/implementation-plan-skill/AGENTS.example.md`.
- Register `implementation-plan` in `rules/catalog.json` under `skills` with `category: "workflow"`, `requires: []`, and `rule_file: "rules/skills/implementation-plan.md"`.
- Synchronize root `AGENTS.md` to include `## Implementation Planning` in exact catalog composition order (`compose_agents_markdown` byte-for-byte parity).
- Remove `docs/plans/TEMPLATE.md` and update `docs/plans/README.md` to reference `skills/implementation-plan/templates/plan.md` as the plan template going forward.
- Document `implementation-plan` in `skills/README.md` and root `README.md`.
- Update `tests/test_catalog.py` and `tests/test_install.py` to cover catalog parity, modular `AGENTS.md` composition, installed file tree (`references/` and `templates/plan.md`), exclusion of `AGENTS.example.md`, and internal relative Markdown link integrity.
- Verify fresh installs with and without `implementation-plan` selected and run `python3 -m unittest discover tests`.
- When implementation completes, update `P-00011` status to `Implemented` in both this document and `docs/plans/README.md` in the same change.

## Boundaries

### File modification boundaries

- **Proposed additions:**
  - `skills/implementation-plan/SKILL.md`
  - `skills/implementation-plan/templates/plan.md`
  - `skills/implementation-plan/references/acceptance-and-verification.md`
  - `skills/implementation-plan/references/discovery-and-evidence.md`
  - `skills/implementation-plan/references/implementation-detail.md`
  - `skills/implementation-plan/references/plan-lifecycle.md`
  - `skills/implementation-plan/references/rollout-and-coordination.md`
  - `skills/implementation-plan/references/scope-and-boundaries.md`
  - `skills/implementation-plan/references/template-and-sections.md`
  - `rules/skills/implementation-plan.md`
- **Allowed to modify during implementation:**
  - `rules/catalog.json`
  - `AGENTS.md` (add `## Implementation Planning` matching `compose_agents_markdown` output verbatim; leave all other sections unchanged)
  - `docs/plans/README.md`
  - `docs/plans/P-00011-implementation-plan-skill-integration.md` (status update on completion)
  - `skills/README.md`
  - `README.md`
  - `tests/test_catalog.py`
  - `tests/test_install.py`
- **Allowed to remove during implementation:**
  - `docs/plans/TEMPLATE.md`
- **Must not be modified during implementation:**
  - Any file under `raw-skills/` (including `raw-skills/implementation-plan-skill/` and `raw-skills/implementation-plan-skill-v1.0.zip`)
  - Any Python tooling under `tools/`
  - Any existing skill under `skills/` (`pragmatic-functional-programming`, `javascript`, `typescript`, `review`, `review-diff`, `merge-master`)
  - Any existing rule fragment under `rules/skills/` or `rules/standalone/`
  - Any accepted historical decision under `docs/decisions/` (including `D-00002`) or prior plan under `docs/plans/` (`P-00001`–`P-00010`)
  - `docs/decisions/TEMPLATE.md`

### Preserved behavior and stop conditions

- **Preserved behavior:**
  - Existing installer, uninstaller, and CLI behavior (`tools/install.py`, `tools/uninstall.py`, `tools/cli.py`) requires no code changes; `tools/common/skill_files.py` already recursively snapshots subdirectories (`references/` and `templates/`).
  - Existing workflow skills (`review`, `review-diff`, `merge-master`) remain `rule_file: null` and their subset composition test (`("review", "merge-master")` -> `""`) remains unchanged.
  - `implementation-plan` is optional like the other skills. A fresh install that omits it creates neither the skill files nor the managed `## Implementation Planning` section. Existing installations retain their recorded selections by default. If users explicitly deselect the skill in an existing installation, the installer applies its current removal and conflict rules. An unchanged managed copy can be removed, and a locally modified managed copy causes the installer to report a conflict before applying changes.
  - All strict planning rules from the raw skill (planning-only boundary, local-template precedence, solution fidelity, persisted blocked readiness, concern-based boundaries, default env/config/infra exclusion, zero manual steps, and strict behavior-over-layout automated testing) are preserved without softening.
- **Stop conditions:**
  - Stop if any of the listed source files are missing or unreadable in the local raw skill directory.
  - Stop and escalate if `tools/common/skill_files.py` or `tools/common/catalog.py` rejects `templates/plan.md` or a `workflow` skill with a non-null `rule_file` (current verified code supports both).
  - Stop and escalate if `compose_agents_markdown` output for the full catalog differs from root `AGENTS.md` on any existing section.

## Non-goals

- Modifying, moving, or deleting anything under `raw-skills/`.
- Changing installer, uninstaller, CLI, or manifest Python code under `tools/`.
- Copying `raw-skills/implementation-plan-skill/AGENTS.example.md` into `skills/implementation-plan/`.
- Softening or relaxing any strict rules in the `implementation-plan` skill (such as zero manual steps or strict behavior-over-layout test assertions).
- Rewriting `docs/decisions/D-00002-documentation-organization.md` or modifying `docs/decisions/TEMPLATE.md`.
- Retroactively reformatting existing plans (`P-00001`–`P-00010`) to the new template.
- Adding environment, CI/CD, or runtime configuration changes.

## Related decisions

- [D-00004: Copy Skills into Workspaces](../decisions/D-00004-copy-skills-into-workspaces.md)
- [D-00005: Repository and Installation Identity](../decisions/D-00005-repository-and-installation-identity.md)
- [D-00007: Interactive CLI and Modular Skill/Rule Installation](../decisions/D-00007-interactive-cli-and-modular-installation.md)

## Design

### Local source

Use the unpacked files in `raw-skills/implementation-plan-skill/`. The directory is Git-ignored and must be available locally when implementing this plan. Paths under `raw-skills/` below refer to this checkout.

### Skill directory layout

```text
skills/implementation-plan/
├── SKILL.md
├── references/
│   ├── acceptance-and-verification.md
│   ├── discovery-and-evidence.md
│   ├── implementation-detail.md
│   ├── plan-lifecycle.md
│   ├── rollout-and-coordination.md
│   ├── scope-and-boundaries.md
│   └── template-and-sections.md
└── templates/
    └── plan.md
```

- All files are regular files (`0644`), all directories are `0755`, with zero symlinks.
- All relative Markdown links inside `skills/implementation-plan/` (`references/*.md`, `templates/plan.md`) must resolve inside `skills/implementation-plan/`.
- `AGENTS.example.md` is not copied into `skills/implementation-plan/`.

### Sanitization plan (preserving strictness)

Every change from `raw-skills/implementation-plan-skill/` to `skills/implementation-plan/` and `rules/skills/implementation-plan.md` is strictly limited to removing org-/project-specific examples and normalizing permissions. No strict planning, scope, or verification rule is weakened.

| Source File | Item to Sanitize | Sanitized Replacement |
| --- | --- | --- |
| `AGENTS.example.md` -> `rules/skills/implementation-plan.md` | `(for example, \`agent-context/templates/plan.md\` and \`agent-context/documentation/plan-authoring.md\`)` | Generic repository-agnostic wording: check the repository for a local plan template and authoring guide first (for example, under `docs/plans/` or the repository's documentation directory) |
| `implementation-plan/SKILL.md` | `(for example, \`agent-context/templates/plan.md\`)` in Workflow step 1 | Generic repository-agnostic wording (e.g., `docs/plans/` or another repository-defined documentation path) |
| `implementation-plan/references/template-and-sections.md` | `agent-context/templates/plan.md`, `agent-context/documentation/plan-authoring.md` | Generic examples (e.g., `AGENTS.md`, `docs/plans/`, or repository-local planning templates and authoring guides) |
| `implementation-plan/references/template-and-sections.md` | `# SER-1487 — Verification API \| Improve failure handling` and `# Slack Watcher \| Implement message deduplication` | Generic neutral examples: `# PROJ-123 — Billing API \| Improve failure handling` and `# Notification Worker \| Implement message deduplication` |
| All copied files in `skills/implementation-plan/` | Restrictive permissions in the unpacked source | Standard regular file permissions (`0644` files, `0755` directories) |

Copy `templates/plan.md` verbatim, including its readiness default. Copy `acceptance-and-verification.md`, `discovery-and-evidence.md`, `implementation-detail.md`, `plan-lifecycle.md`, `rollout-and-coordination.md`, and `scope-and-boundaries.md` verbatim unless a broken internal link or org-specific identifier is found during verification. Normalize permissions on all copied files.

### Catalog and `AGENTS.md` integration

1. **`rules/skills/implementation-plan.md`:**
   - Top-level heading: `## Implementation Planning`
   - Adapted from `raw-skills/implementation-plan-skill/AGENTS.example.md` with the `agent-context/...` path examples sanitized to generic repository-agnostic wording while keeping the exact activation scope, companion-skill loading requirement, planning-only boundary, concern-based boundaries, solution fidelity, env/config exclusion, and automated behavior-focused verification rules.
2. **`rules/catalog.json`:**
   - Add entry under `"skills"` after `"merge-master"`:
     ```json
     {
       "id": "implementation-plan",
       "label": "Implementation Plan",
       "category": "workflow",
       "description": "Create, refine, and review execution-ready implementation plans",
       "requires": [],
       "rule_file": "rules/skills/implementation-plan.md"
     }
     ```
3. **Root `AGENTS.md`:**
   - Insert `## Implementation Planning` after `## TypeScript Rules` and before `## Git Safety`—the exact position emitted by `compose_agents_markdown(catalog.skill_ids, catalog.rule_ids, catalog, REPOSITORY_ROOT)`.

### Plan template transition (`docs/plans/`)

- P-00011 sets the current template location for future plans in this repository. It supersedes the template location shown in [D-00002](../decisions/D-00002-documentation-organization.md). Keep the existing `P-` filename pattern and plan index conventions.
- Delete `docs/plans/TEMPLATE.md`.
- Update the footer note in `docs/plans/README.md` from:
  `Use [the plan template](./TEMPLATE.md) when creating an implementation plan. When a plan status changes, update both its document and this table in the same change.`
  to:
  `Use [the implementation plan template](../../skills/implementation-plan/templates/plan.md) when creating an implementation plan. When a plan status changes, update both its document and this table in the same change.`

### Documentation updates

- **`skills/README.md`:** Add `implementation-plan` under `## Available Skills` with links to `SKILL.md`, all seven `references/*.md` files, and `templates/plan.md`.
- **`README.md`:**
  - Add `[Implementation Planning](./AGENTS.md#implementation-planning)` under the `AGENTS.md` section list (after `[TypeScript Rules]`, before `[Git Safety]`).
  - Add `[implementation-plan](./skills/implementation-plan/SKILL.md)` under the `skills/` section list.

## Implementation steps

1. **Locate the local source:** Confirm that `AGENTS.example.md` and the nine files listed under **Skill directory layout** can be read under `raw-skills/implementation-plan-skill/`.
2. **Create `skills/implementation-plan/`:** Copy `SKILL.md`, `templates/plan.md`, and all seven `references/*.md` files from `raw-skills/implementation-plan-skill/implementation-plan/` into `skills/implementation-plan/` with `0644` file permissions (`0755` directories), applying only the sanitization replacements defined in **Design** and excluding `AGENTS.example.md`.
3. **Create `rules/skills/implementation-plan.md`:** Author the sanitized `## Implementation Planning` rule fragment adapted from `raw-skills/implementation-plan-skill/AGENTS.example.md`.
4. **Update `rules/catalog.json`:** Add the `implementation-plan` skill entry under `"skills"` pointing to `"rules/skills/implementation-plan.md"`.
5. **Synchronize root `AGENTS.md`:** Add the `## Implementation Planning` section matching `compose_agents_markdown` output verbatim between `## TypeScript Rules` and `## Git Safety`.
6. **Retire `docs/plans/TEMPLATE.md` and update `docs/plans/README.md`:** Remove `docs/plans/TEMPLATE.md` and point `docs/plans/README.md` to `../../skills/implementation-plan/templates/plan.md`.
7. **Update `skills/README.md` and `README.md`:** Document `implementation-plan` (including its references and template) and link `[Implementation Planning](./AGENTS.md#implementation-planning)` in root `README.md`.
8. **Update automated tests:**
   - `tests/test_catalog.py`: Add `"implementation-plan"` to the expected `catalog.skill_ids` tuple in `test_load_repository_catalog_and_parity_with_root_agents_md`, and assert that `compose_agents_markdown(("implementation-plan",), (), catalog, REPOSITORY_ROOT)` includes `## Implementation Planning`.
   - `tests/test_install.py`: Add `"implementation-plan"` to the expected installed skill tuple; assert all seven `references/*.md` files and `templates/plan.md` exist as regular non-symlink files and are present in the manifest; assert `AGENTS.example.md` is excluded; assert all relative Markdown links inside `.agents/skills/implementation-plan/` resolve within that directory; assert `## Implementation Planning` is present in the installed managed `AGENTS.md` block.
   - `tests/test_install.py`: In a fresh temporary workspace, run the installer with `--skills review --rules git-safety --yes`. Verify that `review` and the managed Git Safety rule are installed and that `implementation-plan` is absent from the skill directory and manifest, with no `## Implementation Planning` section in the managed block.
9. **Run verification checks:**
   - Run `python3 -m unittest discover tests` and confirm all tests pass.
   - Run `python3 tools/install.py --workspace . --skills implementation-plan --dry-run` to verify that the skill can be explicitly selected for self-installation regardless of the recorded selection.
10. **Finalize plan status:** Only after all checks pass, update `P-00011` status to `Implemented` in both `docs/plans/P-00011-implementation-plan-skill-integration.md` and `docs/plans/README.md`.

## Test plan

- **Full automated test suite:** `python3 -m unittest discover tests`
  - `tests/test_catalog.py`: validates `rules/catalog.json` schema, skills directory parity, `implementation-plan` rule fragment composition, and exact byte-for-byte parity between `compose_agents_markdown(...)` and root `AGENTS.md`.
  - `tests/test_install.py`: validates full installation of `skills/implementation-plan/` (including `references/*.md` and `templates/plan.md`), manifest tracking, exclusion of `AGENTS.example.md`, internal relative link integrity, managed `AGENTS.md` inclusion of `## Implementation Planning`, and idempotent re-install. A selective install in a fresh workspace verifies that the files, manifest entry, and activation section are absent when the skill is omitted.
  - `tests/test_cli.py`, `tests/test_uninstall.py`, `tests/test_agents_file.py`, `tests/test_skill_files.py`, `tests/test_skill_manifest.py`: confirm zero regressions in selective installation, CLI workflows, and clean uninstallation.
- **Self-install preview with explicit selection:** `python3 tools/install.py --workspace . --skills implementation-plan --dry-run`

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Root `AGENTS.md` drifts from `rules/skills/implementation-plan.md` or catalog order | Verify exact byte-for-byte equality via `tests/test_catalog.py` (`test_load_repository_catalog_and_parity_with_root_agents_md`). |
| Org-specific strings (`agent-context/`, `SER-1487`, `Slack Watcher`) remain in the integrated skill or rule fragment | Grep `skills/implementation-plan/` and `rules/skills/implementation-plan.md` after sanitization to confirm zero remaining matches. |
| Restrictive permissions copied from the unpacked source | Explicitly normalize permissions (`0644` files, `0755` directories) when creating `skills/implementation-plan/`. |
| Broken relative links in `skills/implementation-plan/` or `docs/plans/README.md` | Validate all relative Markdown links in `tests/test_install.py` and verify the `docs/plans/README.md` link target exists. |

## Acceptance criteria

- `skills/implementation-plan/` contains `SKILL.md`, `templates/plan.md`, and all seven `references/*.md` files as regular non-symlink files (`0644`), with zero copies of `AGENTS.example.md` and all relative Markdown links resolving within `skills/implementation-plan/`.
- `skills/implementation-plan/` and `rules/skills/implementation-plan.md` contain zero occurrences of `agent-context/`, `SER-1487`, or `Slack Watcher`, while retaining all strict planning, scoping, and verification rules.
- `rules/catalog.json` includes `implementation-plan` with `category: "workflow"`, `requires: []`, and `rule_file: "rules/skills/implementation-plan.md"`.
- Root `AGENTS.md` includes `## Implementation Planning` and matches `compose_agents_markdown(catalog.skill_ids, catalog.rule_ids, catalog, REPOSITORY_ROOT)` byte-for-byte.
- `docs/plans/TEMPLATE.md` is removed, and `docs/plans/README.md` links to `../../skills/implementation-plan/templates/plan.md`.
- `skills/README.md` and `README.md` document and link `implementation-plan` and `## Implementation Planning`.
- `tests/test_catalog.py` and `tests/test_install.py` cover `implementation-plan`, and `python3 -m unittest discover tests` passes with zero failures or skipped tests.
- In a fresh target workspace, selecting `implementation-plan` installs the skill, adds its managed activation section, and records it in the manifest. A fresh install that omits the skill leaves all three absent.
- `docs/plans/P-00011-implementation-plan-skill-integration.md` and `docs/plans/README.md` are updated to `Implemented` upon completion.

## Open questions

None.
