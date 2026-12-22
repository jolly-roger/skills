<div align="center">
  <img src="./assets/logo.svg" alt="Jolly Roger's Skills Logo" width="120" height="120" />
  <h1>Jolly Roger's Skills</h1>
  <p><em>Code by the rules. Sail with the agents.</em></p>
</div>

A centralized repository for building and distributing hierarchical coding-agent skills, shared engineering rules, and workspace installation tooling across Codex and Antigravity projects.

## Purpose

- **Center engineering on functional programming** as the primary focus and shared foundation for code quality, correctness, and maintainability.
- **Build skills hierarchically** so specialized capabilities layer cleanly on top of foundational ones (for example: `pragmatic-functional-programming` → `javascript` → `typescript`), alongside focused workflow skills for code review and branch integration.
- **Standardize agent behavior** by maintaining shared conventions, safety boundaries, and instructions in one version-controlled repository.
- **Install safely into workspaces** by updating managed `AGENTS.md` sections and copying self-contained skills with manifest-backed ownership—preserving project-specific rules and local modifications.

## Repository contents

- [`AGENTS.md`](./AGENTS.md) — authoritative shared development conventions, safety boundaries, and documentation guidance:
  - [Pragmatic Functional Programming Rules](./AGENTS.md#pragmatic-functional-programming-rules)
  - [JavaScript Rules](./AGENTS.md#javascript-rules)
  - [TypeScript Rules](./AGENTS.md#typescript-rules)
  - [Implementation Planning](./AGENTS.md#implementation-planning)
  - [Git Safety](./AGENTS.md#git-safety)
  - [Jira Safety](./AGENTS.md#jira-safety)
  - [MongoDB Safety](./AGENTS.md#mongodb-safety)
  - [SCSS Rules](./AGENTS.md#scss-rules)
  - [JSX Rules](./AGENTS.md#jsx-rules)
  - [README Guidance](./AGENTS.md#readme-guidance)
- [`skills/`](./skills/README.md) — reusable agent workflows:
  - [`pragmatic-functional-programming`](./skills/pragmatic-functional-programming/SKILL.md)
  - [`javascript`](./skills/javascript/SKILL.md) — builds on `pragmatic-functional-programming`
  - [`typescript`](./skills/typescript/SKILL.md) — requires `pragmatic-functional-programming` and `javascript`
  - [`merge-master`](./skills/merge-master/SKILL.md)
  - [`review`](./skills/review/SKILL.md)
  - [`review-diff`](./skills/review-diff/SKILL.md)
  - [`implementation-plan`](./skills/implementation-plan/SKILL.md)
- [`tools/cli.py`](./tools/cli.py) — unified interactive CLI and subcommands (`install`, `update`, `status`, `uninstall`) for selective skill and `AGENTS.md` rule management.
- [`tools/install.py`](./tools/install.py) — updates the managed section of a workspace’s `AGENTS.md` and copies skills into `.agents/skills/` with manifest-backed tracking while preserving project-specific instructions.
- [`tools/uninstall.py`](./tools/uninstall.py) — removes managed instructions and exact manifest-verified skill copies from a workspace.
- [`rules/`](./rules/catalog.json) — declarative skill/rule catalog and modular `AGENTS.md` rule fragments.
- [`tests/`](./tests/) — test suite verifying installer and uninstaller updates, repeatability, conflict handling, and preservation of existing workspace content.

## Install shared rules

Run the unified interactive CLI from any directory:

```bash
python3 /path/to/skills/tools/cli.py
```

Or invoke subcommands directly (`install`, `update`, `status`, `uninstall`):

```bash
python3 /path/to/skills/tools/cli.py install --workspace /path/to/workspace --skills typescript,review --rules git-safety --yes
python3 /path/to/skills/tools/cli.py update --workspace /path/to/workspace --yes
python3 /path/to/skills/tools/cli.py status --workspace /path/to/workspace
```

You can also run the standalone installer directly:

```bash
python3 /path/to/skills/tools/install.py --workspace /path/to/workspace
```

When the repository is inside the workspace, `--workspace` can be omitted; the installer defaults to the repository's parent directory. It previews the root `AGENTS.md` change and skill installations, then asks before applying either. Project-specific instructions outside the managed markers are preserved. Run the installer again after changing shared rules or skills; it updates only managed content. A repeated install with no source changes does nothing.

To use the repository while developing it, install it into its own directory:

```bash
python3 tools/install.py --workspace .
```

Self-installation leaves the authoritative `AGENTS.md` unchanged and copies skills under `.agents/skills/` along with the ownership manifest. Those generated artifacts are ignored by Git in this repository.

Each skill in `skills/` is copied as a self-contained directory at `<workspace>/.agents/skills/<name>`. Codex and Antigravity both discover workspace skills there. Existing unmanaged or locally modified skills are never overwritten; a conflict stops installation so it can be resolved first.

## Uninstall shared rules

To remove managed rules and copied skills from a workspace:

```bash
python3 /path/to/skills/tools/uninstall.py --workspace /path/to/workspace
```

The uninstaller removes the managed block from the workspace `AGENTS.md` while preserving project-owned rules. If the managed block was the only content, `AGENTS.md` is removed. It removes exact manifest-verified skill copies and provable legacy links from the current checkout. Locally modified skill copies, project-owned skills, and unproven symlinks are preserved with warnings. Cleanup removes empty `.agents/skills` and `.agents` directories. Self-uninstallation preserves the repository's authoritative `AGENTS.md`.

Both `tools/install.py` and `tools/uninstall.py` support `--dry-run` to preview changes and `--yes` for unattended execution; see `--help` on each tool for option details.

## Requirements

- Python 3.13 or 3.14 (syntax compatible with Python 3.10+ standard library). Tooling relies strictly on the Python standard library with no third-party dependencies.

## Testing

Run the test suite:

```bash
python3 -m unittest discover tests
```

## Notes

- This repository contains agent instructions, reusable skills, and installation tooling rather than application code.
- Only the section between the managed markers in a workspace’s `AGENTS.md` is managed by `tools/install.py`.
