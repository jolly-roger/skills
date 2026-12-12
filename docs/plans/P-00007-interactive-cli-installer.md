# P-00007: Interactive CLI Installer

## Status

Implemented

## Date

2026-12-11

## Objective

Implement [D-00007](../decisions/D-00007-interactive-cli-and-modular-installation.md) by introducing a zero-dependency interactive CLI (`tools/cli.py`) that lets users selectively install, update, inspect, and uninstall skills and standalone `AGENTS.md` rules, while preserving all existing safety, manifest-ownership, preview, and rollback guarantees.

## Scope

- Add a declarative catalog (`rules/catalog.json`) and modular `AGENTS.md` rule fragments (`rules/skills/*.md` and `rules/standalone/*.md`).
- Keep root `AGENTS.md` synchronized with full modular catalog composition via automated parity tests.
- Implement pure catalog loading, validation, dependency-graph resolution, and modular `AGENTS.md` assembly in `tools/common/`.
- Extend `.agents/jolly-roger-skills-manifest.json` to `version: 2` with recorded `selection` (`skills`, `rules`); detect older (`version: 1` / legacy `agent-toolkit`) installations during `install` and `update` and direct the user to run `uninstall` first, while keeping `uninstall` able to safely remove every proven, unmodified artifact from `version: 1` and legacy installations.
- Refactor install/uninstall planning and staged apply/rollback execution into reusable `tools/common/planning.py` and `tools/common/executor.py` modules.
- Preserve preview/apply consistency during uninstall by revalidating planned target absence before cleaning stale manifest entries, and keep repeated partial uninstall attempts mutation-free when no safely removable artifact or manifest byte would change.
- Build zero-dependency stdlib terminal UI primitives in `tools/tui/` (raw-mode arrow/checkbox menus, ANSI diff/summary preview, and non-TTY `input()` fallback).
- Add `tools/cli.py` and modular command handlers in `tools/commands/` (`install`, `update`, `status`, `uninstall`).
- Clearly separate **Skills** (copied to `.agents/skills/` + linked activation rules) from **Standalone Rules** (`AGENTS.md`-only) in the interactive flow.
- Preserve `tools/install.py` and `tools/uninstall.py` as supported entry points with their existing command paths and simple preview/confirmation style; old-version install migration intentionally changes to uninstall-first.
- Add comprehensive unit, TUI-fallback, and end-to-end tests in `tests/` and update `README.md` concisely.

## Non-goals

- Introducing third-party Python packages, virtual environments, `pyproject.toml` packaging, or non-Python runtimes.
- Modifying any existing file under `skills/` (`SKILL.md` or `references/`), changing the three-tier skill precedence (`D-00006`), or altering any skill content.
- Modifying root `AGENTS.md` or rewording, reformatting, or semantically changing any rule text when extracting fragments into `rules/skills/*.md` and `rules/standalone/*.md`.
- Modifying any files under `raw-skills/`, `assets/`, or prior `docs/decisions/` (`D-00001`–`D-00006`) and `docs/plans/` (`P-00001`–`P-00006`) records.
- Merging locally modified installed skill copies with newer repository versions.
- Automatically modifying a consuming workspace's `.gitignore`.
- Implementing multi-workspace registry/sync, saved custom profiles, or skill scaffolding in this initial milestone (the command architecture prepares for them, but they are deferred to future plans).
- Supporting in-place `version: 1` -> `version: 2` manifest upgrades, in-place legacy `agent-toolkit` identity migration, or legacy symlink replacement inside `install` or `update` (users uninstall the old version first using `uninstall`).
- Adding network operations or Git-state inspection to the installer.
- Adding configurable catalog defaults, new public selection flags, a durable transaction journal, crash-recovery infrastructure, or a different non-TTY interaction model.
- Adding migration/conflict-resolution UI, cross-version manifest or content merging, forced removal of modified artifacts, or any old-version resolver other than the existing safe uninstaller.
- Making uninstall or old-version status classification depend on the new catalog, current source skills, or modular rule fragments.
- Treating future command examples in the architecture as implementation scope for this plan.

## Related decisions

- [D-00001: Project Tooling Layout](../decisions/D-00001-project-tooling-layout.md)
- [D-00004: Copy Skills into Workspaces](../decisions/D-00004-copy-skills-into-workspaces.md)
- [D-00005: Repository and Installation Identity](../decisions/D-00005-repository-and-installation-identity.md)
- [D-00006: Skill Layering and Language Hierarchy](../decisions/D-00006-skill-layering-and-language-hierarchy.md)
- [D-00007: Interactive CLI and Modular Skill/Rule Installation](../decisions/D-00007-interactive-cli-and-modular-installation.md)

## Design

### Catalog and modular rules layout

Store the catalog and modular rule fragments under `rules/`:

```text
rules/
├── catalog.json
├── skills/
│   ├── pragmatic-functional-programming.md
│   ├── javascript.md
│   └── typescript.md
└── standalone/
    ├── git-safety.md
    ├── jira-safety.md
    ├── mongodb-safety.md
    ├── scss-rules.md
    ├── jsx-rules.md
    └── readme-guidance.md
```

`rules/catalog.json` defines the canonical ordering, metadata, and dependencies:

```json
{
  "version": 1,
  "skills": [
    {
      "id": "pragmatic-functional-programming",
      "label": "Pragmatic Functional Programming",
      "category": "engineering",
      "description": "Universal FP foundation for all languages",
      "requires": [],
      "rule_file": "rules/skills/pragmatic-functional-programming.md"
    },
    {
      "id": "javascript",
      "label": "JavaScript",
      "category": "language",
      "description": "Canonical ECMAScript runtime semantics",
      "requires": ["pragmatic-functional-programming"],
      "rule_file": "rules/skills/javascript.md"
    },
    {
      "id": "typescript",
      "label": "TypeScript",
      "category": "language",
      "description": "Static type-system modeling and tooling",
      "requires": ["pragmatic-functional-programming", "javascript"],
      "rule_file": "rules/skills/typescript.md"
    },
    {
      "id": "review",
      "label": "Review",
      "category": "workflow",
      "description": "Review branch changes with implementation context",
      "requires": [],
      "rule_file": null
    },
    {
      "id": "review-diff",
      "label": "Review Diff",
      "category": "workflow",
      "description": "Review branch diff against base branch",
      "requires": [],
      "rule_file": null
    },
    {
      "id": "merge-master",
      "label": "Merge Master",
      "category": "workflow",
      "description": "Pull and merge updated base branch into work branch",
      "requires": [],
      "rule_file": null
    }
  ],
  "standalone_rules": [
    {
      "id": "git-safety",
      "label": "Git Safety",
      "category": "safety",
      "description": "Local-only git writes unless remote write is confirmed",
      "rule_file": "rules/standalone/git-safety.md"
    },
    {
      "id": "jira-safety",
      "label": "Jira Safety",
      "category": "safety",
      "description": "Assigned-to-me default and mutation confirmation",
      "rule_file": "rules/standalone/jira-safety.md"
    },
    {
      "id": "mongodb-safety",
      "label": "MongoDB Safety",
      "category": "safety",
      "description": "Restrict operations to workspace-local db alias",
      "rule_file": "rules/standalone/mongodb-safety.md"
    },
    {
      "id": "scss-rules",
      "label": "SCSS Rules",
      "category": "conventions",
      "description": "Kebab-case root class, nested children, rem units",
      "rule_file": "rules/standalone/scss-rules.md"
    },
    {
      "id": "jsx-rules",
      "label": "JSX Rules",
      "category": "conventions",
      "description": "No nested ternary operators in JSX markup",
      "rule_file": "rules/standalone/jsx-rules.md"
    },
    {
      "id": "readme-guidance",
      "label": "README Guidance",
      "category": "conventions",
      "description": "High-level README structure without duplication",
      "rule_file": "rules/standalone/readme-guidance.md"
    }
  ]
}
```

Catalog validation rules (pure except for the explicitly supplied filesystem metadata used to validate catalog targets):

- Reject duplicate skill or rule IDs, unknown dependency IDs, dependency cycles, missing `rule_file` paths, and path traversal outside `rules/`.
- Require every catalog and rule-fragment path to be normalized and repository-relative, and every referenced fragment to be a regular, non-symlink file whose resolved path remains under its designated `rules/skills/` or `rules/standalone/` subtree.
- Verify that every directory discovered under `skills/` has a corresponding catalog entry and every catalog skill exists under `skills/`.

### Dependency resolution and modular `AGENTS.md` assembly

Pure calculations in `tools/common/catalog.py` and `tools/common/agents_file.py`:

- `resolve_skill_selection(selected_ids, catalog)` returns the transitive closure of required skills in canonical catalog order, plus a mapping of `skill_id -> tuple[dependent_ids]` so the UI can display why a skill is locked/required (e.g. `(required by typescript)`).
- `find_dependents(skill_id, selected_ids, catalog)` identifies currently selected skills that depend on `skill_id` when a user attempts to uncheck it.
- `compose_agents_markdown(selected_skills, selected_rules, catalog, repository_root)` produces:
  - Empty string (no managed block needed) if neither any selected skill with a `rule_file` nor any selected standalone rule produces content.
  - Otherwise `# Development Rules\n\n` followed by each included section separated by `\n\n` in canonical catalog order (selected skill rule fragments first, then selected standalone rules).
- Root `AGENTS.md` parity: when all catalog skills and all standalone rules are selected, `compose_agents_markdown` must produce bytes identical to root `AGENTS.md` (verified by unit test).

### Manifest version 2 format and migration

Store ownership and selection metadata at `.agents/jolly-roger-skills-manifest.json`:

```json
{
  "format": "jolly-roger.skills",
  "version": 2,
  "selection": {
    "skills": [
      "review"
    ],
    "rules": [
      "git-safety",
      "scss-rules",
      "jsx-rules"
    ]
  },
  "skills": {
    "review": {
      "target": "skills/review",
      "entries": [
        {
          "path": "SKILL.md",
          "type": "file",
          "sha256": "<lowercase-hex-digest>"
        }
      ]
    }
  }
}
```

Manifest compatibility and migration rules:

- `parse_manifest` accepts `version: 1` (canonical or legacy `agent-toolkit` identity, used by `uninstall`, `status`, and old-version detection) and `version: 2` with the canonical `jolly-roger.skills` format. Version 2 changes the schema only; it does not introduce a new format identity.
- **Uninstall-first migration (minimal compatibility):** `install` and `update` operate only on fresh workspaces or canonical `version: 2` workspaces. If a `version: 1` manifest (canonical or legacy `agent-toolkit`), legacy `agent-toolkit` markers in `AGENTS.md`, or a legacy skill symlink whose ownership is proven by the existing `D-00004` rules is detected, `install` and `update` refuse to mutate and report an actionable message instructing the user to uninstall the old version first (`python3 tools/uninstall.py --workspace <path>` or `python3 tools/cli.py uninstall --workspace <path>`). An unproven, dangling, or foreign symlink is reported as an ownership conflict and is not labeled as an old installation.
- For `version: 1`, `parse_manifest` validates the existing identity, version, target paths, entry inventories, normalized paths, types, and hashes. It neither requires nor synthesizes a `selection` object.
- For `version: 2`, `parse_manifest` additionally validates safe identifier syntax, duplicate-free `selection.skills` and `selection.rules`, and `set(selection.skills) == set(skills.keys())`. It must not reject an otherwise valid manifest merely because a previously installed skill or rule is absent from the current catalog, nor enforce catalog ordering during parsing.
- Planning reconciles parsed `version: 2` selections with the current catalog. Unknown inventoried skills are treated as retired; unknown selected skills are removed after safe retirement; unknown selected rules are removed by the previewed recomposition of the managed block.
- **Catalog-dependent invariants** (dependency-closed `selection.skills` and canonical catalog order for both selection lists) are enforced on emission for every normal `version: 2` manifest written after reconciliation. The only permitted residual exception is a partial uninstall `version: 2` manifest, which may omit prerequisites or retain a retired skill when a modified managed copy must be preserved for ownership safety (while still keeping `selection.skills` equal to the retained inventory keys and setting `selection.rules` to empty).
- Standalone-rules-only installations are valid: `skills` may be an empty object (`{}`) when `selection.skills` is empty and `selection.rules` is non-empty, and `executor.py` does not create `.agents/skills/` in that case.
- When both `selection.skills` and `selection.rules` are empty after a configuration change (or during full uninstall), the managed `AGENTS.md` block, manifest, and empty `.agents/skills/` and `.agents/` directories are removed using the existing safe uninstall rules.

### Selective planning, precondition revalidation, and safe deselection

Extend planning in `tools/common/planning.py` to take an explicit `Selection(skills: tuple[str, ...], rules: tuple[str, ...])`:

- **Identity classification before the old-version guard**: inspect and validate canonical and legacy marker and manifest artifacts first. Reject malformed markers, invalid manifests, duplicate forms, both canonical and legacy forms of the same artifact, symlinked/non-regular manifest paths, and other ambiguous ownership states before suggesting uninstall-first. Continue to recognize a valid partial-identity workspace, such as one legacy marker block with one canonical `version: 1` manifest, as an old installation.
- **Old-version guard (`install` and `update`)**: after valid identity classification, reject any workspace containing a `version: 1` manifest (canonical or legacy), legacy `agent-toolkit` markers, or a provable legacy skill symlink with a clear message telling the user to run `uninstall` first. Treat an unproven or foreign symlink as an ownership conflict; uninstall-first must not be presented as a path that can remove it.
- **`update` on uninstalled workspace**: if no manifest exists, `update` exits nonzero (or reports in interactive mode) with `Workspace is not installed; run 'install' first` and performs no mutation.
- **Selected skill**: `create`, `update`, or no-op (exact match). Any modified managed copy, unmanaged directory, or symlink aborts with a conflict.
- **Previously managed skill not in new selection (deselected)**:
  - If current workspace files match the manifest hashes exactly -> plan `remove_deselected` (using the same backup-and-rollback protection as `retire`).
  - If locally modified -> abort with a conflict identifying the modified skill rather than silently deleting local changes.
- **Previously managed skill removed from repository (retired)**: unchanged from `P-00003` (`retire` if exact match, conflict if modified).
- **Full uninstall request**: remove every exact-match managed skill, provable legacy link (for `version: 1`/legacy cleanup), and the managed `AGENTS.md` block. If a managed skill is locally modified or has an unexpected type, preserve it, report a partial uninstall warning, and retain its minimum ownership manifest in the **existing manifest version and identity**:
  - For a `version: 2` manifest: retain a minimal `version: 2` manifest whose `selection.skills` and `skills` inventory contain exactly the preserved managed skills, with `selection.rules` set to `[]`.
  - For a `version: 1` manifest (canonical or legacy): retain a `version: 1` manifest with the same identity and filename containing only the preserved managed skills.
  - Remove the manifest only when no managed skill ownership records remain.
  - A partial uninstall leaves the workspace installed at its existing version. `install` and `update` remain blocked by the old-version guard when that retained manifest is `version: 1` or legacy. The tooling reports the preserved paths but provides no conflict-resolution or migration workflow; after the preserved artifacts no longer conflict, the user reruns uninstall as the sole supported resolver.
  - Treat a manifest entry whose target is absent at preview time as a stale-entry cleanup only while that exact target remains absent at apply time. If a file, directory, or symlink appears there after preview, abort before changing the manifest so the new target is not left untracked.
  - Determine partial-uninstall manifest updates from the serialized before/after bytes. If modified managed copies must be preserved but no skill, managed block, or manifest byte can safely change, perform no write and report that no safely removable artifacts remain while still identifying the preserved modified paths; do not claim that the workspace is already or completely uninstalled.
- **Catalog-independent uninstall and old-version status**: uninstall planning reads only validated workspace markers, the observed v1/v2 manifest, recorded inventories, target snapshots, and legacy-link ownership facts. It must not load or validate `rules/catalog.json`, modular fragments, or current source skills. Status uses the same catalog-independent classification to report an old installation and the uninstall-first requirement; richer current-v2 update comparisons may load the catalog only after the workspace has been classified as compatible v2.
- **Managed `AGENTS.md` block**:
  - Self-install (`workspace == repository_root`) always leaves root `AGENTS.md` untouched and records `selection.rules` as `[]` (including under `--all` or default full-catalog install).
  - If composed rules are non-empty, insert/update the managed block.
  - If composed rules are empty and a managed block exists, remove the managed block (and remove `AGENTS.md` if the managed block was its only content).
- **Empty selection cleanup**:
  - If a workspace transitions to `Selection(skills=(), rules=())`, remove all exact-match managed skills (`remove_deselected`), remove the managed `AGENTS.md` block (or file if empty), remove the manifest, and remove `.agents/skills/` and `.agents/` only when empty.
  - If any deselected skill is locally modified, abort before mutation so no partial state is written.
- **Precondition revalidation before apply (`executor.py`)**:
  - Revalidate workspace boundaries, `AGENTS.md`, manifest bytes, source skill snapshots, and target skill snapshots (as in `P-00003`).
  - For every planned stale-manifest cleanup, revalidate that the recorded target path is still absent and is not a symlink immediately before apply. Abort with the existing workspace-changed guidance if it appeared after preview.
  - Always revalidate the exact `rules/catalog.json` bytes used for planning, including during self-installation, because catalog dependencies and ordering affect the skill plan.
  - When `not self_install`, also revalidate the selected `rules/**/*.md` fragments by re-composing the managed `AGENTS.md` block and asserting byte equality with `plan.after_agents`, aborting if any selected fragment changed after preview. Self-installation skips only fragment recomposition because root `AGENTS.md` is untouched.
  - Create `.agents/skills/` only when at least one skill copy is being created or updated.
- **Guarded apply and rollback boundary**: include setup and temporary-directory creation in the handled operation, restore the pre-operation workspace state on handled failure, and clean up only unique, workspace-confined temporary paths created and owned by that operation. Never reuse, traverse, or remove pre-existing workspace content as temporary storage. If owned temporary cleanup fails after commit, surface a distinct cleanup failure with its path and do not report clean success or claim rollback. If it fails while handling an earlier operation error, preserve that original error, report every remaining owned temporary path observed by the cleanup, and describe rollback cleanup as incomplete rather than claiming complete rollback.
  - Keep this hardening limited to operation-owned temporary-path cleanup. Do not replace or generalize the inherited rollback sequence, collect failures from every restoration step, add retries or recovery commands, introduce a transaction framework, or expand the crash/atomicity contract. Such changes require a separate decision and plan.

### Tooling architecture

```text
tools/
├── cli.py                  # Unified CLI entry point (interactive hub + subcommands)
├── install.py              # Supported legacy command path and thin wrapper
├── uninstall.py            # Supported legacy command path and thin wrapper
├── commands/
│   ├── __init__.py
│   ├── install.py          # Interactive & flag-based install/configure workflow (add, update, deselect)
│   ├── update.py           # Re-apply recorded manifest selection against latest repo
│   ├── status.py           # Read-only workspace inspection (installed, outdated, legacy, modified, unmanaged)
│   └── uninstall.py        # Full safe removal request; preserves modified managed copies
├── tui/
│   ├── __init__.py
│   ├── terminal.py         # TTY detection, guarded POSIX termios raw key reader, ANSI colors (NO_COLOR aware)
│   ├── prompts.py          # Single-select menu, grouped checkbox list with dependency hook, path input, confirm
│   └── preview.py          # Summary table & toggleable colored unified diff renderer
└── common/
    ├── __init__.py
    ├── agents_file.py      # Managed markers + modular AGENTS.md composition
    ├── catalog.py          # Catalog loading, schema validation, dependency resolution
    ├── executor.py         # Precondition validation, staging, backups, apply, rollback
    ├── filesystem.py       # Atomic writes and empty-dir cleanup
    ├── identity.py         # Canonical and legacy identities
    ├── planning.py         # Pure install/update/uninstall/status plan builders
    ├── skill_files.py      # Source/target snapshot inspection and staging
    └── skill_manifest.py   # Manifest v1/v2 parsing, serialization, and inventory comparison
```

Module boundary and import direction rules (extending `D-00001`):

- `tools/cli.py` imports from `tools/commands/` only.
- `tools/commands/` may import from `tools/tui/` and `tools/common/`, but command modules must not import one another.
- `tools/install.py` and `tools/uninstall.py` may import from `tools/common/` (or their matching command module), and must not import one another.
- `tools/common/` must never import from `tools/tui/` or `tools/commands/`.
- `tools/tui/` must never perform filesystem I/O or import `tools/common/executor.py`; it operates purely on passed-in state, view models, and callbacks.
- `tools/tui/terminal.py` must guard POSIX-only `termios` and `tty` imports so non-POSIX environments cleanly fall back to `input()` mode without raising `ImportError`.

Command modules in `tools/commands/` share a consistent interface so future features (`diff`, `profiles`, `sync-all`, `doctor`) can be registered in `tools/cli.py` without modifying existing commands.

### Interactive UX flow

Running `python3 /path/to/tools/cli.py` (with no subcommand on a TTY) launches an action menu with action-specific transitions using the existing steps and preview components:

1. **Step 1 — Action & Workspace**
   - Choose action: `Install / Configure`, `Update Installed`, `Inspect Status`, `Uninstall`.
   - Choose or enter workspace path (defaulting to current working directory or repository parent when invoked from inside a workspace), displaying an immediate one-line status summary (e.g. `Not installed`, `3 skills, 2 rules installed (updates available)`, `Old v1/legacy installation — run Uninstall first`).
   - If the workspace has a `version: 1` or legacy installation and the user chooses `Install / Configure` or `Update Installed`, stop immediately with an actionable message directing them to run `Uninstall` first.
2. **Step 2 — Select Skills** *(Install / Configure only; header explicitly states: "Copied to `.agents/skills/` + linked activation rules in `AGENTS.md`")*
   - Grouped by category (`Engineering & Languages`, `Workflows`).
   - Pre-checked with the workspace's current selection, or the full catalog on a fresh install to preserve existing installer behavior. No separate recommended-default metadata or profile is introduced.
   - Live dependency resolution: toggling `typescript` automatically checks `javascript` and `pragmatic-functional-programming` and labels them `(required by typescript)`. Attempting to uncheck a required skill shows a clear inline notice or asks to uncheck dependents.
3. **Step 3 — Select Standalone Rules** *(Install / Configure only; header explicitly states: "`AGENTS.md` only — no skill files copied")*
   - Grouped by category (`Safety`, `Conventions`).
   - Pre-checked with the workspace's current rule selection.
   - **Self-installation (`workspace == repository_root`)**: Step 3 is skipped with an explicit notice (`Self-installation detected: root AGENTS.md is authoritative and will not be modified`), and `selection.rules` is recorded as `[]` while `.agents/skills/` and the manifest track the selected self-installed skills.
4. **Step 4 — Review & Apply**
   - Compact summary of skill actions (`+ install`, `~ update`, `- remove`, `= unchanged`), standalone rule changes, and `AGENTS.md` / manifest updates.
   - Option to toggle full colored `AGENTS.md` / manifest diff (`[d]`), confirm (`[y]`), go back (`[b]`), or cancel (`[q]`).

Action routing does not add new screens or a conflict resolver:

- `Install / Configure` uses Steps 2–4.
- `Update Installed` skips Steps 2–3 and reviews reapplication of the recorded compatible `version: 2` selection before confirmation.
- `Inspect Status` displays the read-only status result and returns without an apply confirmation.
- `Uninstall` skips Steps 2–3 and reviews the full safe-removal plan before confirmation.
- Old-version detection stops `Install / Configure` and `Update Installed` at Step 1 with the uninstall-first instruction; it does not enter a migration or resolution flow.
- Self-install status does not report `0 rules installed`; it reports that repository-root `AGENTS.md` is authoritative and its rules are not manifest-managed.

Keyboard controls in TTY mode: `↑`/`↓` (or `j`/`k`) move, `Space` toggles checkbox, `a` toggles all in group/list, `Enter` confirms step, `Esc`/`q` cancels. EOF on raw stdin (for example, a closed PTY) must also cancel cleanly rather than spinning in the prompt loop.
Non-TTY / non-POSIX fallback: numbered prompt menus and comma-separated index toggles via `input()`, respecting `NO_COLOR` when ANSI colors are disabled.
EOF in fallback mode cancels cleanly without applying changes. Unattended callers must use a subcommand with explicit non-interactive options and `--yes`; the fallback is not an automation protocol.

### Compatibility and CLI flag contracts

- `python3 tools/cli.py` (no subcommand) launches the interactive action-menu flow and follows the action-specific transitions above.
- `python3 tools/cli.py <install|update|status|uninstall>` supports:
  - `--workspace PATH`
  - `--skills ID[,ID...]` and `--rules ID[,ID...]` (on `install`)
  - `--all` (on `install`, selects every skill and standalone rule in the catalog)
  - `--yes` and `--dry-run` (on mutating commands)
  - Running `tools/cli.py install` without `--yes`, `--dry-run`, `--skills`, `--rules`, or `--all` launches interactive Steps 2–4 (skipping the Step 1 action menu, and skipping the workspace prompt when `--workspace` is provided).
  - Running `tools/cli.py install` with `--yes`, `--dry-run`, or any selection flag (`--skills`, `--rules`, `--all`) runs directly without the multi-step checkbox wizard, using the exact axis-omission rules below.
- `python3 tools/install.py [--workspace PATH] [--skills ...] [--rules ...] [--all] [--yes] [--dry-run]`:
  - Preserves its simple preview + `Apply this change? [y/N]` prompt (does not launch the multi-step checkbox wizard).
  - On a `version: 1` or legacy installation: refuses to mutate and directs the user to run `uninstall` first.
  - On a fresh workspace (when neither `--skills` nor `--rules` is passed): defaults to the full catalog, preserving existing behavior.
  - On an existing `version: 2` selective workspace (when neither `--skills`, `--rules`, nor `--all` is passed): preserves the workspace's recorded `selection` (behaving like `update`) so running `tools/install.py` never unexpectedly overwrites a workspace's configured subset.
  - Passing `--all` explicitly expands both axes to the full catalog and is mutually exclusive with `--skills` and `--rules`.
  - Passing `--skills` or `--rules` replaces only that selection axis. On an existing `version: 2` manifest, an omitted axis preserves its recorded selection; on a fresh workspace, an omitted axis defaults to the full catalog. An explicitly empty value (for example, `--skills ""`) clears that axis. Values are trimmed, empty comma-separated elements are rejected except for the single empty value, duplicates are rejected, unknown active catalog IDs are rejected, and skill prerequisites are resolved before planning.
  - During self-installation, root `AGENTS.md` is authoritative: any requested rule selection, including explicit `--rules`, `--all`, or defaults, is normalized to `selection.rules = []`. The existing preview/output path prints a notice; no additional prompt or UI is added.
- `python3 tools/uninstall.py [--workspace PATH] [--yes] [--dry-run]` continues the existing safe uninstall behavior across both `version: 2` and older (`version: 1` / legacy `agent-toolkit`) installations: it requests full removal, preserves locally modified managed copies, retains their minimum ownership manifest in its existing version and identity, and reports a partial uninstall when complete removal is unsafe.
- Existing `tools/install.py` and `tools/uninstall.py` public functions used by existing tests remain compatible or are cleanly bridged where still applicable. Their command paths and preview/confirmation style remain supported; existing tests covering in-place `version: 1`/legacy installer migration are updated to verify the intentional uninstall-first behavior instead.

## Implementation steps

1. Extract modular rule fragments verbatim from root `AGENTS.md` into `rules/skills/*.md` and `rules/standalone/*.md` without modifying root `AGENTS.md` or any rule text, and author `rules/catalog.json`.
2. Implement `tools/common/catalog.py` (catalog loading, validation, dependency resolution, dependent lookup) and add unit tests, including a root `AGENTS.md` parity test.
3. Extend `tools/common/agents_file.py` with `compose_agents_markdown` while preserving all existing marker and whitespace behavior.
4. Extend `tools/common/skill_manifest.py` with explicit schema-specific parsing: support manifest `version: 2` (`selection` + `skills`) while retaining catalog-independent `version: 1` (canonical and legacy) read support for `uninstall`, `status`, and old-version detection without synthesizing v2 state.
5. Extract and unify pure planning (`tools/common/planning.py`) and staged transactional execution (`tools/common/executor.py`) from `tools/install.py` and `tools/uninstall.py`, adding support for selective installation, `remove_deselected`, and read-only workspace `status` inspection. Preserve rollback on handled failures without adding a durable journal or claiming crash-level atomicity: keep setup inside the guarded operation and use only unique, operation-owned temporary paths confined to the validated workspace. Surface post-commit cleanup failures separately without reporting clean success or claiming rollback; when operation-owned temporary-path cleanup itself fails during rollback, preserve the original operation error and report remaining owned temporary paths as incomplete cleanup. Do not generalize this into new rollback orchestration or recovery behavior. Keep uninstall planning and old-version status classification independent of catalog, fragments, and source-skill loading. Revalidate continued target absence for stale-manifest cleanup, and derive uninstall manifest actions from serialized byte changes so a retained-only partial uninstall is an explicit warning-only no-op rather than an identical rewrite.
6. Implement stdlib terminal UI primitives in `tools/tui/` (`terminal.py`, `prompts.py`, `preview.py`) with raw-mode keypress handling, live dependency hook support for checkboxes, `NO_COLOR` handling, and non-TTY fallback.
7. Implement command modules in `tools/commands/` (`install.py`, `update.py`, `status.py`, `uninstall.py`) and the unified `tools/cli.py` entry point.
8. Update `tools/install.py` and `tools/uninstall.py` to delegate to the shared core while preserving their CLI shape and simple preview/confirmation behavior, subject to the explicit uninstall-first old-version boundary.
9. Add unit, TUI-fallback, and end-to-end tests covering all scenarios in the test plan, including stale-target preview/apply races, repeated no-op partial uninstalls for both manifest versions, handled failures during apply setup and execution, and temporary cleanup failures after commit and during rollback. Keep each state-transition and rollback matrix in one core installer/executor test location. If a CLI test currently calls `apply_install_plan` or `apply_uninstall_plan` directly to repeat such a matrix, move any unique assertions into the corresponding core test and remove the duplicate CLI test. CLI-wrapper cleanup coverage invokes the command boundary and only needs to prove a nonzero result; do not duplicate the core filesystem-state or diagnostic matrix there.
10. Update `README.md` concisely to document `tools/cli.py`, selective skill/rule installation, and `status`/`update` usage.
11. Run the full test suite (`python3 -m unittest discover tests`) and manually test interactive TTY and non-TTY flows (install, reconfigure, deselect, update, status, uninstall, self-install, rollback).
12. When all acceptance criteria pass, mark this plan `Implemented` and update `docs/plans/README.md` in the same change.

## Test plan

### Catalog and modular `AGENTS.md` tests

- Validate valid `rules/catalog.json` loading and canonical ordering.
- Reject missing files, duplicate IDs, unknown dependency IDs, cyclic dependencies, path traversal in `rule_file`, symlinked fragments, non-regular fragments, and resolved fragment paths outside the designated rules subtree.
- Verify every directory in `skills/` matches `rules/catalog.json` (no uncataloged or missing skills).
- Verify `resolve_skill_selection` transitively includes prerequisites (`typescript` -> `pragmatic-functional-programming`, `javascript`, `typescript`).
- Verify `find_dependents` accurately identifies blocking dependents when attempting to uncheck a prerequisite.
- Verify `compose_agents_markdown` with all skills and rules matches root `AGENTS.md` byte-for-byte.
- Verify `compose_agents_markdown` with subsets (skills only, standalone rules only, mixed, empty selection).

### Manifest v1/v2 tests

- Parse and deterministically serialize `version: 2` manifests with `selection.skills` and `selection.rules`.
- Verify `version: 1` parsing accepts valid canonical and legacy manifests without a `selection` object and validates their existing inventory schema without synthesizing v2 state.
- Reject invalid `version: 2` selection shapes, unsafe identifier syntax, duplicate IDs, non-string entries, and mismatched `set(selection.skills) != set(skills.keys())` during `parse_manifest`.
- Verify emitted normal `version: 2` manifests store dependency-closed `selection.skills` and canonical catalog order for both selection lists.
- Parse existing `version: 1` canonical and legacy manifests for `uninstall`, `status`, and old-version detection.
- Parse a structurally valid `version: 2` manifest containing a removed catalog identifier, then verify planning classifies it as retired or obsolete instead of rejecting the manifest before reconciliation.

### Selective install, update, status, and uninstall tests

- Fresh selective install copies only selected skills into `.agents/skills/` and writes only selected skill/standalone rules into `AGENTS.md`.
- Selecting only standalone rules writes `AGENTS.md` and manifest (`"skills": {}`) without creating `.agents/skills/`.
- Selecting only workflow skills with no `rule_file` and no standalone rules copies skills and does not create an empty managed `AGENTS.md` block.
- Clearing all skills and standalone rules (`Selection(skills=(), rules=())`) safely removes exact-match skills, managed `AGENTS.md` content, manifest, and empty `.agents/skills/` and `.agents/` directories, while aborting if any deselected skill is locally modified.
- Reconfiguring a workspace adds newly checked skills/rules and safely removes unchecked exact-match skills (`remove_deselected`).
- Unchecking a locally modified skill aborts with a conflict and preserves local changes.
- Running `install` or `update` on a workspace with a `version: 1` manifest (canonical or legacy `agent-toolkit`), legacy markers, or a provable legacy skill symlink refuses to mutate and outputs an actionable uninstall-first message.
- Malformed or duplicate markers, both marker identities, both manifest identities, invalid manifest schemas, and symlinked/non-regular manifest paths are rejected as invalid or ambiguous before the old-version guard; valid partial-identity combinations are classified as old installations and receive uninstall-first guidance.
- A foreign, unproven, or dangling skill symlink is preserved and reported as an ownership conflict rather than an old installation; uninstall-first is not presented as able to remove it.
- Running `uninstall` on an unmodified `version: 1` or legacy `agent-toolkit` workspace completely removes it so a subsequent `version: 2` `install` succeeds. If uninstall is partial, the retained old manifest continues to block installation and no migration/conflict-resolution UI is offered.
- V1/legacy uninstall and old-version status classification still work when `rules/catalog.json`, a modular fragment, or the current source-skill tree is missing or invalid, proving that the mandated uninstall path is catalog-independent.
- Editing `rules/catalog.json` after preview causes precondition revalidation to abort safely before mutation, including during self-installation. Editing a selected `rules/**/*.md` fragment after preview aborts when the fragment contributes to a non-self-install managed block; fragment recomposition alone is skipped during self-installation.
- `update` refreshes only the workspace's recorded `version: 2` selection without adding unselected skills/rules, and exits nonzero without traceback (or reports cleanly in interactive mode) with an actionable message on an uninstalled workspace.
- Legacy `tools/install.py` preserves a workspace's recorded `version: 2` selection when invoked without `--skills`, `--rules`, or `--all`, selects the full catalog on fresh workspaces or with `--all`, and rejects `version: 1`/legacy workspaces with the uninstall-first message.
- `status` accurately reports absent, up-to-date, outdated, old `v1`/legacy (uninstall required), modified, and unmanaged states without mutating the workspace.
- Rollback restores removed/updated skills, `AGENTS.md`, and manifest on mid-operation failure.
- Handled failures during setup or execution restore the pre-operation workspace state; pre-existing temporary-name directories, their contents, and symlinks are preserved and never traversed as operation storage, while temporary paths created by the operation are cleaned up.
- Simulated install and uninstall cleanup failures are surfaced with the remaining operation-owned path, do not produce clean-success output, and are not mislabeled as successful rollback after the intended workspace state was already committed.
- Simulated operation-owned temporary-path cleanup failure during install and uninstall rollback preserves the original operation error, reports every remaining owned temporary path observed by that cleanup, and does not claim that rollback completed fully. This test does not authorize injecting or aggregating failures across unrelated rollback restoration steps. Core installer/executor tests exclusively own rollback filesystem-state and diagnostic matrices. CLI tests must not call the executor directly to repeat them; command-wrapper tests assert only the distinct nonzero result.
- Full uninstall removes all exact-match managed artifacts; when a managed copy is modified, it reports a partial uninstall, removes the managed rules, preserves the copy, and retains its minimum ownership manifest in the existing manifest version and identity (`version: 2` stays minimal `version: 2`; `version: 1` canonical/legacy stays `version: 1`).
- Planning stale-manifest cleanup while a managed target is absent, then creating a file, directory, or symlink at that target before apply, causes uninstall precondition validation to abort without modifying the manifest or the newly appeared target.
- Repeating a partial uninstall whose only remaining artifacts are preserved modified managed copies produces no identical manifest rewrite for either `version: 1` or `version: 2`; it retains warning output, reports that no safely removable artifacts remain, and does not say the workspace is already or completely uninstalled.
- The interactive action menu routes Install/Configure through selection and review, Update directly to recorded-selection review, Status directly to a read-only result, and Uninstall directly to removal review, without adding migration or conflict-resolution screens.
- Self-installation leaves root `AGENTS.md` unchanged, records `selection.rules` as `[]` (including under explicit `--rules`, `--all`, and default full-catalog install), and uses the existing output/preview path to explain the normalization.
- Self-install status reports root `AGENTS.md` as authoritative and not manifest-managed instead of reporting zero installed rules.

### TUI and CLI tests

- Test prompt logic and dependency auto-selection state transitions deterministically without requiring a real TTY.
- Test non-TTY and missing-`termios` fallback mode for menu selection, grouped checkboxes, confirmation, and cancellation (EOF / `q`), as well as raw-mode EOF handling (`os.read` returning `b""`) cancelling cleanly without spinning.
- Test `NO_COLOR` disables ANSI escape sequences.
- Verify `tools/cli.py` subcommands (`install`, `update`, `status`, `uninstall`) with `--workspace`, `--skills`, `--rules`, `--all`, `--dry-run`, and `--yes`.
- Verify per-axis replacement, omitted-axis preservation/defaulting, explicit empty-axis values, and `--all` mutual exclusion without adding new public selection flags.

### Regression tests

- Confirm all existing `tests/test_install.py` (with legacy/v1 in-place migration cases updated for the intentional uninstall-first boundary), `tests/test_uninstall.py`, `tests/test_agents_file.py`, `tests/test_skill_files.py`, and `tests/test_skill_manifest.py` suites pass.
- Confirm zero third-party dependencies and execution from any working directory by absolute path.
- Run the existing `python3 -m unittest discover tests` command in the project validation environment; this plan does not require verification against a specific Python minor version.

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Root `AGENTS.md` drifts from modular fragments under `rules/`. | Enforce byte-for-byte parity between root `AGENTS.md` and full catalog composition in the automated test suite. |
| Terminal raw mode (`termios`) leaves the user's terminal broken on crash or Ctrl-C. | Always restore original `termios` attributes in a `try/finally` block and handle `KeyboardInterrupt` cleanly. |
| Non-TTY environments (pipes, CI, editors) hang or render garbled ANSI codes. | Detect `sys.stdin.isatty()` / `sys.stdout.isatty()` and automatically switch to plain numbered `input()` prompts without ANSI codes. |
| Users accidentally install a Tier 3 skill (`typescript`) without Tier 1/2 prerequisites. | Enforce transitive dependency resolution in both the interactive checkbox state machine and the pure planner (so flag-based CLI calls are also protected). |
| Deselecting a skill deletes local user edits. | Require exact SHA-256 inventory verification against the manifest before removing any deselected skill; abort with a conflict on mismatch. |
| Existing `v1` or legacy workspaces encounter `version: 2` tooling. | Detect `version: 1` manifests, legacy `agent-toolkit` markers, and provable legacy symlinks before mutation in `install`/`update` and print an actionable uninstall-first instruction; keep `uninstall` able to safely remove `v1` and legacy installations. |
| Invalid or ambiguous identity artifacts are mistaken for a valid old installation. | Validate and classify marker and manifest identities first; reject malformed or conflicting states before applying uninstall-first guidance. |
| The sole old-version resolver is accidentally coupled to v2 catalog data. | Keep uninstall planning and old-version status classification independent of the catalog, fragments, and current source skills, with a fixture proving they work when those sources are unavailable or invalid. |
| An unproven or foreign symlink is mistaken for a removable old installation. | Apply the existing ownership proof: only provable legacy links trigger uninstall-first; report all other symlinks as preserved ownership conflicts. |
| A partial old-version uninstall is mistaken for a completed migration. | Retain the old manifest, keep install/update blocked, report the preserved paths, and provide no migration or conflict-resolution workflow beyond safe uninstall. |
| A target appears after stale-manifest cleanup is previewed, causing its ownership record to be removed while the new target remains. | Record expected absence in the uninstall plan and revalidate that the target is still absent and not a symlink immediately before apply; abort without manifest mutation if workspace state changed. |
| Repeated partial uninstall rewrites an identical retained manifest or misleadingly reports the workspace as uninstalled. | Compare serialized manifest bytes when deriving uninstall actions; when only modified preserved artifacts remain, perform a warning-only no-op and describe the remaining ownership state accurately. |
| A removed catalog entry makes an existing manifest unreadable before retirement can be planned. | Parse safe persisted identifiers independently of the current catalog, then reconcile retired skills and obsolete rules in planning. |
| Selection and ownership inventory disagree. | Require canonical, dependency-closed selections and exact selection/inventory key equality in normal version 2 output; retain only the explicit partial-uninstall exception. |
| Multi-file staging is mistaken for crash-level atomicity. | Describe and test rollback on handled failures; do not add a transaction journal or claim recovery from process termination or power loss. |
| Apply setup or rollback cleanup mutates pre-existing workspace content, follows a temporary-path symlink, or leaves partial setup behind. | Keep all post-validation mutations inside the guarded operation, use unique workspace-confined temporary paths owned by that operation, restore the pre-operation state on handled failure, and clean up only those owned paths. |
| An operation-owned temporary artifact remains after commit but the command reports clean success. | Verify cleanup, surface a distinct post-commit cleanup failure with the remaining path, and avoid claiming either clean success or rollback. |
| Temporary cleanup fails while an earlier operation error is being rolled back, but the command claims rollback completed. | Preserve the original error, report all remaining owned temporary paths observed by the cleanup as incomplete rollback cleanup, return failure, and keep detailed state coverage in one core test location. |
| Narrow temporary-cleanup hardening grows into a generalized rollback or recovery redesign. | Limit the change to detecting and reporting removal failures for operation-owned temporary paths. Do not add rollback-step aggregation, retries, recovery commands, transaction abstractions, or broader atomicity guarantees under this plan. |
| Adding future commands bloats `tools/cli.py`. | Isolate each command under `tools/commands/` behind a thin dispatcher and keep all business logic in `tools/common/`. |

## Acceptance criteria

- `python3 tools/cli.py` runs interactively using only the Python standard library, with arrow-key/checkbox selection on TTYs and numbered prompt fallback on non-TTYs.
- Interactive selection presents **Skills** and **Standalone Rules** in separate, clearly distinguished steps/sections.
- Selecting `typescript` automatically selects `javascript` and `pragmatic-functional-programming` and prevents invalid partial dependency states.
- Installed workspaces receive only the selected skills in `.agents/skills/` and only the selected skill/standalone rule sections in the managed `AGENTS.md` block.
- Root `AGENTS.md` remains byte-for-byte unchanged and matches full modular catalog composition byte-for-byte, verified by tests.
- All files under `skills/`, `raw-skills/`, `assets/`, and prior ADR/plan documents remain completely unchanged.
- Manifest `version: 2` retains the `jolly-roger.skills` format, deterministically records canonical dependency-closed selections and matching file inventories, and reconciles retired identifiers during planning.
- `install` and `update` reconcile only fresh or compatible canonical `version: 2` workspaces. They detect `version: 1` and legacy `agent-toolkit` installations without mutating them and direct the user to run `uninstall` first; a complete safe uninstall permits a subsequent `version: 2` install, while a partial old-version uninstall remains blocked.
- Deselecting an unmodified skill removes it safely; deselecting a modified skill aborts without data loss.
- Uninstall removes every safely removable artifact and explicitly reports a partial uninstall while retaining minimum ownership metadata in the existing manifest version and identity when modified managed copies must be preserved.
- Uninstall aborts without changing ownership metadata if a target planned as absent for stale-manifest cleanup appears before apply.
- A repeated partial uninstall with no safely removable changes does not rewrite an identical manifest and accurately reports the preserved modified artifacts without claiming complete uninstallation.
- On handled failure, apply and rollback restore the pre-operation workspace state and clean up only unique, workspace-confined temporary artifacts owned by the current operation.
- If operation-owned temporary cleanup fails after commit, install and uninstall surface the remaining path and do not report clean success or claim rollback.
- If operation-owned temporary-path cleanup fails during rollback, install and uninstall preserve the original operation error, identify the remaining owned temporary paths observed by that cleanup, return failure, and do not claim complete rollback; no generalized rollback-failure aggregation is required.
- Uninstall and old-version status classification remain operational without a valid current catalog, modular fragments, or source-skill tree.
- `update`, `status`, `install`, and `uninstall` work both interactively and non-interactively (`--yes`, `--dry-run`), and `update` exits nonzero without traceback (or reports cleanly in interactive mode) with an actionable message on an uninstalled workspace.
- `tools/install.py` and `tools/uninstall.py` remain supported entry points for `version: 2` install and `version: 1`/legacy/`version: 2` uninstall.
- The complete `unittest` suite passes with zero third-party dependencies using the existing test command.

## Open questions

- None.

## Scope guardrails

- Implement only the catalog, modular rule composition, manifest v2, selective planning/execution, four named commands, chosen TTY/fallback UI, compatibility wrappers, tests, and concise documentation described by this plan.
- Treat stale-target revalidation and no-op partial-uninstall handling strictly as hardening of the existing safe uninstaller; they do not authorize content merging, forced cleanup, migration assistance, conflict-resolution UI, or a new old-version resolver.
- Do not add third-party dependencies, configurable defaults, profiles, extra commands, extra public selection flags, migration/conflict-resolution UI, cross-version merging, journaled crash recovery, network/Git inspection, packaging changes, or unrelated refactoring.
- Treat operation-owned temporary-path cleanup reporting as the full extent of rollback hardening authorized here. Do not redesign rollback restoration, add exhaustive rollback-failure aggregation, retries, repair tooling, recovery workflows, or new transactional guarantees.
- Keep rollback state matrices exclusively in core installer/executor tests. Consolidate unique assertions there and remove any direct-executor duplicate from CLI tests rather than expanding either layer's coverage mandate.
- Treat future extension points as module-boundary justification only, not as authorization to implement future features.
- Preserve the existing content and historical-document boundaries exactly; if implementation appears to require crossing one, stop and revise the decision/plan before changing that content.
