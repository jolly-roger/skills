# D-00009: Git Worktree Safety Rules

## Status

Accepted

## Date

2026-12-20

## Context

Before this decision, the `git-safety` rule permitted remote writes after an explicit request and confirmation. It did not cover Git worktrees or explicitly prohibit destructive Git removal and discard operations. Regular clones with linked worktrees and bare repositories with linked worktrees share several practical failure modes:

- Creating a duplicate worktree or resetting an existing branch (`git worktree add -B`) when a checkout or branch already exists.
- Running file edits, tests, or Git commands in the wrong worktree—or inside a bare repository directory—because sibling checkouts share filenames and Git refs.
- Reusing an existing checkout without checking staged changes, overlapping unstaged edits, untracked files, or in-progress Git operations, or using broad staging (`git add -A`, `git add .`, `git commit -a`) that absorbs unrelated user changes.
- Running `git merge` without an explicit `<source>`, or overwriting ignored files during a branch switch or merge.
- Discarding uncommitted work, ignored local files (such as `.env`), detached commits, or worktree registrations through agent-invoked removal, pruning, maintenance, or discard commands (`git worktree remove`, `git worktree prune`, `git branch -d`/`-D`, `git gc`, `git maintenance`, `git reset --hard`, `git clean`, `git restore`, `git checkout --`, `git fetch --prune`, or `rm -rf`).
- Pushing to remote repositories or mutating remote configuration directly from an agent session.

At the same time, always-on rules in `AGENTS.md` are loaded into every conversation across consuming workspaces. They must stay **short, simple, and practical** for real-world use cases—prohibiting risky commands and flags directly rather than embedding multi-paragraph procedures for rare Git configuration or merge-strategy edge cases. Project-specific worktree conventions (repository aliases, ticket-based branch naming, folder naming schemes, bare `.git/` layouts, and local build or dev-server routing) belong in each workspace's project-owned `AGENTS.md`, outside the managed block.

## Decision

1. **Extend `rules/standalone/git-safety.md` with a short `### Worktree Safety` subsection** instead of creating a new standalone rule ID or a separate skill:
   - Preserve the top-level `## Git Safety` heading so `tools/common/agents_file.py`, `rules/catalog.json`, `README.md` anchors, and existing tests remain compatible.
   - Split `rules/standalone/git-safety.md` into two concise level-3 subsections: `### Remotes and Local Writes` and `### Worktree Safety`.
   - Keep the entire `git-safety.md` fragment compact (~35 lines) with zero routine command overhead and no rare-edge-case essays.
2. **Allow routine remote access and non-destructive local writes with direct command rules**:
   - Use `git ls-remote` to read remote refs. Allow `git fetch` to update local Git state without requesting pruning. Prohibit `--prune`/`-p` and `--prune-tags`/`-P`.
   - Allow non-destructive local writes with concise, direct guardrails:
     - `git checkout --no-overwrite-ignore -b` and `git switch --no-overwrite-ignore -c`
     - `git branch` (creating or listing branches only)
     - `git worktree add` (explicit target, never `-B`)
     - `git add -- <task-paths>` for explicit task-owned paths. Prohibit `git add -p`. Avoid `git add -A`, `git add .`, and `git commit -a` when unrelated changes exist. Pause if the task changes cannot be separated from user edits.
     - `git commit`
     - `git merge --no-overwrite-ignore <source>` in the active task worktree. Always name the source and never request `--autostash`. Pause if the merge could overwrite existing work or ignored local files.
     - `git stash push -- <task-paths>` for task-owned tracked paths. Prohibit `-u`/`--include-untracked` and `-a`/`--all`. Apply only the intended entry with `git stash apply <stash>` and preserve existing work.
     - `git tag` (local creation only)
3. **Prohibit all remote-mutating operations and all agent-invoked Git removal, pruning, maintenance, or discard operations** (even if requested or confirmed):
   - Prohibit `git push`, `git push --force`, `git push --delete`, pushing tags, and `git remote` mutations (`set-url`, `add`, `remove`, `rename`).
   - Prohibit `git worktree remove` (with or without `--force`), `git worktree prune`, `git worktree unlock`, `git gc`, `git maintenance`, `git branch -d`/`-D`, other ref deletion, stash deletion (`git stash drop`, `git stash pop`, `git stash clear`), Git discard commands (`git reset --hard`, `git clean`, `git restore`, `git checkout --`), and manual worktree directory deletion (`rm -rf`).
   - Apply the bans through aliases and wrappers. Skip a command if it is already known to trigger a prohibited effect through configuration. Leave remote pushes and removal operations to the user.
4. **Keep `### Worktree Safety` short and practical** (~12 lines) using standard unindented Markdown lists (`- ` top-level, `  - ` nested) and no `Why:` rationale prose, covering three lifecycle areas:
   - **Before adding a worktree or switching branches:** Run `git worktree list --porcelain` and check the requested branch and any destination path; reuse an accessible checkout of the branch; pause on conflicts and leave unrelated entries alone; use an explicit branch, `-b` with a start ref, or `--detach` with a commit (never `-B` or overriding another worktree's checkout); use `--no-overwrite-ignore` for in-place `git checkout` or `git switch` and pause on ignored-file conflicts.
   - **Before editing, testing, staging, committing, or merging:** Verify the absolute worktree root and checked-out branch (or detached `HEAD`); check existing changes, untracked files, and in-progress Git operations before reusing, switching, or merging; preserve existing work, keep unrelated staged changes out of commits, and pause on overlap, active Git operations, or a need for isolation; run file operations and tests in the verified worktree, use an explicit working directory or `git -C <path>`, and keep working-tree operations out of bare repositories.
   - **When handing off a task:** Include the repository, branch (or detached `HEAD`), absolute worktree path, and base ref when relevant.
5. **Retain the `git-safety` description in `rules/catalog.json`** without changing rule IDs or adding new catalog entries.
6. **Keep `AGENTS.md` in exact parity** with the composed output of `rules/catalog.json`, as enforced by `tests/test_catalog.py`.

## Boundaries

- **Shared safety vs. project conventions:** Shared rules in `rules/standalone/git-safety.md` govern only repository-agnostic Git and worktree safety invariants that apply to both regular clones and bare repositories. Project-specific conventions—such as repository aliases, ticket-based branch naming, worktree directory naming/placement, bare `.git/` repository layouts, and local build or dev-runner settings—belong exclusively in each workspace's project-owned `AGENTS.md` outside the managed block.
- **Command-level scope:** The rule governs the commands and flags the agent invokes and prohibited effects it already knows those commands would trigger. User-owned configuration and maintenance schedules stay outside the implementation. No routine configuration inspection or overrides are required.
- **No remote pushes or remote mutations:** All remote-mutating Git operations (`git push`, force/delete pushes, tag pushes, `git remote` mutations) are prohibited even when requested or confirmed.
- **No agent-invoked Git removal, pruning, maintenance, or discard operations:** Worktree removal or unlocking, `git worktree prune`, `git gc`, `git maintenance`, explicit fetch pruning (`--prune`/`-p`/`--prune-tags`/`-P`), ref or stash deletion, Git discard commands, `git worktree add -B`, and manual worktree directory deletion are prohibited even when requested or confirmed. Ordinary task edits to project files remain within the task's scope.
- **Practical local workflows:** Use direct commands, flags, and behavior limits. Normal feature-branch merges remain usable in the active task worktree. A known risk to existing files or user edits is grounds to pause. The rule does not require per-strategy merge procedures, stash object inspection, or blanket isolation for routine operations.
- **Zero routine overhead:** Routine Git reads and non-destructive local writes require no per-command maintenance prefixes, configuration probes, or approval workflows.
- **Verification boundary:** Use only the existing `python3 -m unittest discover tests` suite for catalog validity, `AGENTS.md` composition parity, and installer/uninstaller compatibility. Manual steps, disposable-repository walkthroughs, live agent-compliance checks, and new tests or harnesses are excluded from scope.
- **Out of scope for this decision:** Updating existing workflow skills (`merge-master`, `review`, `review-diff`), normalizing bullet indentation in other unrelated `rules/standalone/*.md` files, and modifying installer/uninstaller code under `tools/`.

## Alternatives considered

### Encode detailed multi-paragraph procedures for rare merge, autostash, and stash edge cases

Separate procedures for merge strategies, autostash settings, and stash internals add detail to rules loaded for every task. Direct guardrails keep standard feature-branch merges and stash operations usable. They also give the agent a clear reason to pause when it knows local work is at risk.

### Allow confirmation-gated worktree removal, pruning, and remote pushes

Permitting agents to run `git push`, `git worktree remove`, or `git worktree prune` after inspection and user confirmation would allow end-to-end cleanup inside an agent session. It was not selected because safe removal requires extensive preflight rules that bloat always-on `AGENTS.md` and still carry risk of irreversible data loss.

### Create a separate standalone rule (`git-worktree-safety`) or skill (`skills/git-worktree`)

Splitting worktree safety into a second rule ID or an on-demand skill would avoid adding lines to `git-safety`, but worktree safety must be always-on for any workspace using `git-safety`, and the concise subsection adds minimal overhead (~12 lines).

## Consequences

### Positive

- Every workspace using `git-safety` gets always-on worktree safety upon `update` without changing its rule selection.
- Keeps the entire `git-safety.md` fragment compact (~35 lines) and practical, minimizing always-on prompt overhead while keeping core prohibitions crystal clear.
- Prohibits agent-executed pushes, removals, pruning, explicit maintenance, discard commands, and risky flags (`--prune`, `-B`, `-p`, `--autostash`, `-u`/`-a`) without blocking routine local workflows such as feature-branch merges.
- Works uniformly across regular clones with linked worktrees and bare repositories, while preserving clean separation from project-owned workspace conventions.
- Requires zero changes to `tools/`, manifest schemas, or `catalog.rule_ids`.

### Negative

- Updating an existing `git-safety` installation ends confirmation-gated remote writes; pushes and cleanup now hand off to the user.
- Unknown Git configuration and built-in housekeeping can still cause side effects during routine commands. This is the tradeoff of leaving user-owned settings in place without routine probes. Skip known prohibited effects.
- Existing workflow skills (`merge-master`, `review`, `review-diff`) still invoke `git fetch ... --prune` and assume in-place branch switching. The shared rule takes precedence; skill updates remain outside this decision.

## Related documents

- [P-00010: Git worktree safety rules](../plans/P-00010-git-worktree-safety-rules.md)
- [D-00002: Documentation organization](./D-00002-documentation-organization.md)
- [D-00007: Interactive CLI and modular skill/rule installation](./D-00007-interactive-cli-and-modular-installation.md)

## Supersedes

None

## Superseded by

None
