# D-00007: Interactive CLI and Modular Skill/Rule Installation

## Status

Accepted

## Date

2026-12-11

## Context

The repository currently provides `tools/install.py` and `tools/uninstall.py`, which install or remove all repository skills and the complete root `AGENTS.md` as a single unit with minimal `input()` confirmation prompts.

As the skills library grows across language tiers (`pragmatic-functional-programming` -> `javascript` -> `typescript`), workflow skills (`merge-master`, `review`, `review-diff`), and domain-specific standalone rules (`Git Safety`, `Jira Safety`, `MongoDB Safety`, `SCSS Rules`, `JSX Rules`, `README Guidance`), consuming workspaces increasingly need:

1. **Selective installation** so a workspace only receives the skills and `AGENTS.md` rules relevant to its stack and workflow.
2. **Clear distinction between skills and standalone rules** during selection so users understand which choices copy directories into `.agents/skills/` and which choices only add instructions to `AGENTS.md`.
3. **An extensible interactive CLI architecture** capable of supporting future capabilities (such as workspace status inspection, updates, diff review, preset profiles, and multi-workspace synchronization) without coupling UI code to filesystem safety logic.
4. **Continued zero-dependency portability** using only the Python standard library, preserving the manifest-backed ownership, preview, rollback, and safety guarantees established by `D-00004` and `D-00005`.

## Decision

Adopt a zero-dependency interactive CLI with a declarative catalog, modular `AGENTS.md` composition, and manifest-tracked selection state:

### 1. Zero-dependency interactive CLI and extensible command layout

Extend the `tools/` layout from `D-00001` with a unified interactive entry point (`tools/cli.py`), reusable stdlib terminal UI primitives (`tools/tui/`), and self-contained command modules (`tools/commands/`):

```text
tools/
├── cli.py
├── install.py
├── uninstall.py
├── commands/
│   ├── install.py
│   ├── update.py
│   ├── status.py
│   └── uninstall.py
├── tui/
│   ├── terminal.py
│   ├── prompts.py
│   └── preview.py
└── common/
    ├── agents_file.py
    ├── catalog.py
    ├── executor.py
    ├── filesystem.py
    ├── identity.py
    ├── planning.py
    ├── skill_files.py
    └── skill_manifest.py
```

- All tooling continues to rely strictly on the Python standard library with no third-party dependencies. Verification runs the existing `python3 -m unittest discover tests` command in the project validation environment without introducing packaging or new CI infrastructure; this decision does not establish or require verification against a specific Python minor version.
- Interactive prompts use `termios`/`tty` raw keypresses and ANSI styling on POSIX interactive terminals, with automatic fallback to numbered `input()` prompts when stdin/stdout is not a TTY or when `termios`/`tty` are unavailable on the host OS. EOF cancels the fallback cleanly; unattended callers use subcommands with `--yes` rather than depending on prompts.
- Enforce a strict one-way module dependency direction extending `D-00001`:
  - `tools/cli.py` -> `tools/commands/`
  - `tools/commands/` -> `tools/tui/` and `tools/common/`
  - `tools/install.py` and `tools/uninstall.py` -> `tools/common/` (or `tools/commands/`), and must not import one another
  - `tools/common/` must never import `tools/tui/` or `tools/commands/`
  - `tools/tui/` must never perform filesystem I/O or import `tools/common/executor.py`
- Pure domain logic (catalog validation, dependency resolution, `AGENTS.md` assembly, planning, manifest transitions) remains strictly separated from filesystem execution and terminal I/O.
- Command boundaries are distinct: `install` (`Install / Configure`) owns adding, updating, and deselecting individual skills and standalone rules on fresh or `version: 2` workspaces; `uninstall` requests full removal of every safely removable managed skill, managed `AGENTS.md` content, and the manifest across both `version: 2` and older (`version: 1` / legacy `agent-toolkit`) installations. Consistent with `D-00004`, locally modified managed skill copies are preserved and keep the minimum manifest ownership record needed to identify them (retaining their existing manifest version and identity), so such an operation is reported as a partial uninstall rather than claiming complete removal.
- `tools/install.py` and `tools/uninstall.py` remain thin supported entry points delegating to the shared planning and execution core. Command-path compatibility is intentionally limited: rather than supporting in-place migration from `version: 1` or legacy `agent-toolkit` installations, `install` and `update` detect older installations and instruct the user to run `uninstall` first before installing `version: 2`.
- Installation reconciliation is limited to fresh workspaces and compatible canonical `version: 2` installations. It may add, update, or deselect manifest-owned `version: 2` artifacts, but it does not merge locally modified skill content, combine old and new manifest schemas, or resolve old-version conflicts.
- Because uninstall is the sole old-version resolver, uninstall planning and old-version status classification depend only on validated workspace markers, manifest identity/schema, recorded inventories, target snapshots, and existing ownership rules. They must not require the current catalog, source skill set, or modular rule fragments.

### 2. Declarative catalog and skill dependency enforcement

Introduce a repository-level catalog (`rules/catalog.json`) describing:

- **Skills**: identifier, display metadata, category (`engineering`, `language`, `workflow`), prerequisite skill dependencies, and optional linked `AGENTS.md` rule fragment.
- **Standalone rules**: identifier, display metadata, category (`safety`, `conventions`), and markdown rule fragment path.

Catalog and rule-fragment paths must be normalized repository-relative paths to regular, non-symlink files in their designated `rules/` subtree. Validation must reject lexical traversal and resolved paths that escape that subtree.

Enforce the three-tier skill hierarchy from `D-00006` during both interactive and non-interactive selection:

- Selecting a dependent skill automatically selects its prerequisites (for example, selecting `typescript` requires `javascript` and `pragmatic-functional-programming`).
- Deselecting a prerequisite either prevents deselection while dependents remain checked or explicitly deselects dependent skills with clear user feedback.

This amends the distribution note in `D-00006` that installation distributes all skills together without per-skill metadata, while preserving the three-tier layering, precedence order, and contractual skill instructions unchanged.

### 3. Modular `AGENTS.md` composition

Store `AGENTS.md` rule sections as composable markdown fragments under `rules/`:

- `rules/skills/*.md` for activation and policy sections paired with skills (`pragmatic-functional-programming`, `javascript`, `typescript`).
- `rules/standalone/*.md` for standalone rules (`git-safety`, `jira-safety`, `mongodb-safety`, `scss-rules`, `jsx-rules`, `readme-guidance`).

The installer deterministically composes a workspace's managed `AGENTS.md` block from only the selected skills (that have linked rule fragments) and the selected standalone rules, in canonical catalog order.

The repository's root `AGENTS.md` remains the complete authoritative reference for the full catalog and must remain byte-for-byte unchanged. Each fragment under `rules/skills/` and `rules/standalone/` must be a verbatim extraction of its corresponding section from root `AGENTS.md` with no wording, formatting, or semantic changes, verified by automated tests against full modular assembly so fragments and root `AGENTS.md` cannot drift.

### 4. Content preservation boundary

This tooling change must not modify existing repository content outside the new modular rule fragments, tooling, tests, and documentation:

- All files under `skills/` (including every `SKILL.md` and `references/` document) must remain byte-for-byte unchanged.
- Root `AGENTS.md` must remain byte-for-byte unchanged; extracted fragments under `rules/` must preserve exact rule wording and formatting verbatim.
- All files under `raw-skills/`, `assets/`, and prior records in `docs/decisions/` (`D-00001`–`D-00006`) and `docs/plans/` (`P-00001`–`P-00006`) must remain untouched.

The implementation must also remain within the selected solution boundary:

- Do not introduce third-party dependencies, a package manager, a second runtime, a full-screen TUI framework, saved profiles, configurable catalog defaults, or additional installation modes.
- Do not add new public selection flags solely to resolve omission semantics; define the existing `--skills`, `--rules`, and `--all` contracts precisely instead.
- Do not add a durable transaction journal or claim crash-level atomicity. Preserve the existing staged apply, precondition revalidation, and rollback-on-handled-failure model: all post-validation mutations participate in the guarded operation, temporary working paths are unique to and owned by that operation within the validated workspace boundary, and cleanup does not reuse or remove pre-existing workspace content. A failure to remove an operation-owned temporary artifact must be surfaced distinctly and must not be reported as clean success. After commit, it must not imply rollback; during rollback, the original operation failure remains primary and any remaining owned temporary paths are reported as incomplete rollback cleanup rather than claiming complete rollback.
- The temporary-artifact cleanup hardening above is deliberately narrow. It authorizes detecting and reporting failures while removing operation-owned temporary paths; it does not authorize redesigning the inherited rollback sequence, adding a general rollback-step failure accumulator, retry or recovery orchestration, a new transaction abstraction, or broader atomicity guarantees. Failures in other rollback restoration operations remain governed by the pre-existing rollback model and are outside this decision.
- Verification must preserve the same boundary. Filesystem-state and rollback matrices belong in the core installer/executor tests only; CLI tests must cover distinct command routing, output, or exit behavior and must not call the executor directly to repeat a core rollback scenario.
- Do not change the chosen numbered `input()` fallback into a different non-TTY interaction model. It must cancel cleanly on EOF and remain suitable for explicitly interactive fallback use.
- Do not add migration or conflict-resolution UI, cross-version merge behavior, or an alternate resolver for old installations. Uninstallation is the only supported old-version migration path; a partial uninstall remains blocked from `install` and `update`, and the user must rerun uninstall after the preserved artifacts no longer conflict.
- Future capabilities named as architectural examples are not authorized by this decision and require their own decision or plan before implementation.

### 5. Explicit UI separation between Skills and Standalone Rules

The interactive CLI must present **Skills** and **Standalone Rules** in separate, clearly labeled selection steps/sections:

- **Skills** explicitly indicate that they copy self-contained skill directories into `.agents/skills/` (and include any linked `AGENTS.md` activation rules).
- **Standalone Rules** explicitly indicate that they only add managed sections to `AGENTS.md` and copy no skill files.

### 6. Manifest version 2 with selection tracking and clean-uninstall migration

Extend `.agents/jolly-roger-skills-manifest.json` from `version: 1` to `version: 2` by adding a top-level `selection` object recording the workspace's chosen `skills` and `rules` alongside the existing SHA-256 `skills` file inventory.

- Manifest version 2 retains the canonical manifest format `jolly-roger.skills` established by `D-00005`; the schema version changes, not the installation identity.
- **Migration via uninstall-first (minimal compatibility):** `install` and `update` do not perform in-place `version: 1` -> `version: 2` upgrades, legacy `agent-toolkit` identity migration, or legacy symlink replacement. Workspace identity artifacts are validated and classified before applying the old-version guard: malformed, duplicate, or ambiguous same-artifact states remain errors; valid partial-identity combinations remain recognizable old installations. If an older installation is then detected (a `version: 1` canonical or legacy manifest, legacy `agent-toolkit` markers, or a provable legacy skill symlink), `install` and `update` refuse to mutate and print an actionable message instructing the user to uninstall the previous version first. Unproven or foreign symlinks are ownership conflicts, not old installations, and remain preserved. `uninstall` continues to read and safely remove `version: 1` and legacy installations, and `status` reports older installations as requiring uninstall before upgrading. If uninstall must preserve a modified managed copy, the retained old manifest continues to block `install` and `update`; no resolver beyond uninstall is introduced by this decision.
- Manifest parsing is schema-specific and catalog-independent. Version 1 parsing validates its existing format, version, target paths, inventories, entry paths, types, and hashes without requiring or synthesizing `selection`. Version 2 parsing additionally validates safe identifier syntax, duplicate-free selection lists, and `set(selection.skills) == set(skills.keys())`, without requiring every recorded identifier to remain in the current catalog. Planning reconciles parsed version 2 manifests with the current catalog so removed skills can follow the existing safe retirement path and removed rule selections can be dropped in the previewed update.
- Catalog-dependent invariants (canonical catalog ordering and dependency closure) are enforced on emission for every normal `version: 2` manifest written after reconciliation. A partial uninstall on a `version: 2` manifest may omit prerequisites (or retain a retired skill) only when a modified managed copy must be preserved for ownership safety, while still keeping `selection.skills` equal to the retained inventory keys and setting `selection.rules` to empty. A partial uninstall on a `version: 1` manifest retains its existing `version: 1` format and identity.
- Standalone-rules-only installations are valid (`"skills": {}` in manifest `version: 2`) without creating an empty `.agents/skills/` directory.
- Re-running the interactive CLI pre-selects the workspace's recorded selection.
- Deselecting a previously installed skill removes it only after verifying its current files match the manifest hashes exactly; locally modified copies are preserved with a conflict rather than overwritten or deleted.
- Fresh interactive and non-interactive installations use the full catalog as their default selection, preserving the existing installer behavior; the catalog does not introduce a separate default or profile mechanism.

## Alternatives considered

### Third-party Python TUI libraries (`questionary` / `InquirerPy` + `rich`)

Using third-party prompt and rendering libraries via `uv` (PEP 723) or a virtual environment would reduce custom terminal-handling code and offer richer built-in widgets. This was not selected because the project prioritizes zero-dependency portability using only the Python standard library.

### Full-screen TUI framework (`Textual`) or Node/TypeScript CLI (`@clack/prompts`)

A full-screen TUI dashboard adds heavy dependency and layout complexity beyond what a workspace installer requires. A Node/TypeScript CLI would introduce a second runtime alongside the existing Python `tools/common/` core and either duplicate safety logic or require an IPC contract.

### Keep `AGENTS.md` monolithic while only making skills selective

Installing the entire `AGENTS.md` regardless of selected skills would avoid fragment management, but would clutter unrelated workspaces with TypeScript, SCSS, JSX, Jira, or MongoDB rules and reference skills not installed in the workspace.

### Support in-place `version: 1` / legacy migration inside the `version: 2` installer

Synthesizing `version: 2` selections from `version: 1` manifests and migrating legacy `agent-toolkit` markers, manifests, and symlinks inside `install` and `update` adds significant compatibility complexity and branching for one-time transitions. Requiring users to run `uninstall` first keeps the `version: 2` install/update path clean and predictable while `uninstall` still provides a safe, verified cleanup path for older installations.

### Present skills and rules in a single combined checkbox list

Combining skills and rules into one list reduces one prompt step but blurs the operational difference between copying `.agents/skills/` directories and writing `AGENTS.md`-only rule sections. Separate steps/sections make the workspace impact unmistakable.

## Consequences

### Positive

- Workspaces install only the skills and `AGENTS.md` rules they actually use.
- Users can clearly distinguish skill installations from `AGENTS.md`-only standalone rules.
- Dependency resolution prevents broken partial installations of layered skills (`typescript` without `javascript` or `pragmatic-functional-programming`).
- Zero-dependency Python standard library portability is preserved.
- Command modules under `tools/commands/` keep the current `status` and `update` commands out of the dispatcher and provide a clean extension point for separately approved future features such as `diff`, profiles, and multi-workspace synchronization without growing a monolithic script.
- Recorded selections in manifest v2 make repeated updates fast and deterministic.

### Negative

- Custom stdlib terminal handling (`termios`/`tty` and ANSI rendering) requires careful testing across terminal states and a reliable non-TTY fallback.
- Maintaining modular rule fragments alongside root `AGENTS.md` introduces a synchronization invariant that must be enforced by tests.
- Requiring uninstall before upgrading from `version: 1` or legacy installations adds one extra command for existing workspaces, in exchange for a simpler, safer `version: 2` installer with minimal legacy compatibility overhead.
- `uninstall` and manifest parsing still need read support for `version: 1` (canonical and legacy) manifests so existing workspaces can cleanly uninstall before moving to `version: 2`.
- A partial old-version uninstall remains ineligible for `version: 2` installation; resolving preserved modified artifacts is intentionally outside this decision.

## Related documents

- [D-00001: Project Tooling Layout](./D-00001-project-tooling-layout.md)
- [D-00004: Copy Skills into Workspaces](./D-00004-copy-skills-into-workspaces.md)
- [D-00005: Repository and Installation Identity](./D-00005-repository-and-installation-identity.md)
- [D-00006: Skill Layering and Language Hierarchy](./D-00006-skill-layering-and-language-hierarchy.md)
- [P-00007: Interactive CLI Installer](../plans/P-00007-interactive-cli-installer.md)

## Amends

- [D-00005: Repository and Installation Identity](./D-00005-repository-and-installation-identity.md) only where it requires the installer to migrate a valid legacy installation in place. D-00005's canonical identity, legacy recognition, validation, preservation, and uninstall compatibility decisions remain unchanged. D-00005 itself remains an unchanged historical record.
- [D-00006: Skill Layering and Language Hierarchy](./D-00006-skill-layering-and-language-hierarchy.md) only where it states that installation distributes all repository skills together without per-skill metadata. D-00006's three-tier layering, precedence order, and contractual skill instructions remain unchanged. D-00006 itself remains an unchanged historical record.

## Supersedes

None

## Superseded by

None
