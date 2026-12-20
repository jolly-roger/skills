# P-00010: Git Worktree Safety Rules

## Status

Implemented

## Date

2026-12-20

## Objective

Extend the shared `git-safety` rule in `rules/standalone/git-safety.md` (and keep root `AGENTS.md` in parity) with simple, practical, repository-agnostic Git worktree safety rules, while strictly prohibiting remote pushes/mutations and all agent-invoked Git removal, pruning, maintenance, and discard operations—without bloating `AGENTS.md` with rare edge-case procedures.

## Scope

- Update `rules/standalone/git-safety.md` to the concise target content (~35 lines total):
  - Retain the `## Git Safety` top-level heading.
  - Organize into `### Remotes and Local Writes` and `### Worktree Safety` using standard unindented Markdown lists (`- ` top-level, `  - ` nested).
  - Allow remote reads and fetches that do not request pruning. Describe `git fetch` as updating local Git state.
  - Allow non-destructive writes with direct guardrails for staging, merging, stashing, and checkout creation. Keep ordinary merges usable in the active task worktree. Pause on a known risk to existing work or ignored local files.
  - Explicitly prohibit all remote-mutating operations and all agent-invoked Git removal, pruning, maintenance, and discard operations (even if requested or confirmed), including via aliases or wrappers.
  - Keep `### Worktree Safety` short (~12 lines) covering discovery/reuse, explicit creation, ignored-file protection, checkout verification, bare repositories, and handoff context.
- Synchronize root `AGENTS.md` so it matches `compose_agents_markdown` for all skills and standalone rules in `rules/catalog.json` byte-for-byte.
- Retain the updated `git-safety` description in `rules/catalog.json`.
- Verify repository integrity, catalog schema, and composition parity using `python3 -m unittest discover tests`.
- When implementation completes, update `D-00009` (`Accepted`), `P-00010` (`Implemented`), `docs/decisions/README.md`, and `docs/plans/README.md` in the same change.

## Boundaries

### File modification boundaries

- **Allowed to modify during implementation:**
  - `rules/standalone/git-safety.md`
  - `AGENTS.md` (only the `## Git Safety` section, matching `compose_agents_markdown` output verbatim)
  - `docs/decisions/D-00009-git-worktree-safety-rules.md` and `docs/decisions/README.md` (status update on completion)
  - `docs/plans/P-00010-git-worktree-safety-rules.md` and `docs/plans/README.md` (status update on completion)
- **Must not be modified during implementation:**
  - `rules/catalog.json` (the `git-safety` entry already has the intended description)
  - Any other file in `rules/standalone/` or `rules/skills/`
  - Any skill under `skills/` (including `skills/merge-master/SKILL.md`, `skills/review/SKILL.md`, and `skills/review-diff/SKILL.md`)
  - Any Python code under `tools/`
  - `README.md` (root `README.md` already links to `./AGENTS.md#git-safety`, which remains valid)
  - Any test under `tests/`

### Behavioral and policy boundaries

- **Command-level scope:** The rule covers commands and flags invoked by the agent, including through aliases or wrappers. Skip commands already known to trigger prohibited effects. User-owned Git configuration, Git's built-in housekeeping, and user-managed maintenance schedules stay outside the implementation.
- **No remote pushes or remote mutations:** Applies to `git push`, `git push --force`, `git push --delete`, tag pushes, and `git remote` mutations. A user request or confirmation does not permit these operations.
- **No agent-invoked Git removal, pruning, maintenance, or discard operations:** Worktree removal, pruning, unlocking, `git gc`, `git maintenance`, explicit fetch pruning (`--prune`/`-p`/`--prune-tags`/`-P`), ref or stash deletion, Git discard commands (`git reset --hard`, `git clean`, `git restore`, `git checkout --`), `git worktree add -B`, and manual worktree directory deletion (`rm -rf`) are prohibited even if requested or confirmed. Ordinary task edits to project files remain within the task's scope.
- **Practical local workflows:** Use explicit task paths for staging, an explicit merge source, and the intended stash entry when applying a stash. Restrict commands and behaviors directly. Use the normal task worktree when it is safe. Additional merge-strategy procedures, stash object checks, and routine isolation are outside scope.
- **Zero routine overhead:** Routine Git reads and non-destructive local writes require no per-command maintenance prefixes, configuration probes, or approval workflows.
- **Repository-agnostic rules only:** Rules must work identically for regular clones with linked worktrees and for bare repositories. Do not include project-specific repository aliases, ticket-based branch naming, worktree directory naming/placement rules, bare `.git/` layout conventions, or build/dev-server routing (for example Tilt settings). Those belong in each workspace's project-owned `AGENTS.md` outside the managed markers.
- **Verification boundary:** Run only the existing `python3 -m unittest discover tests` suite. Manual steps, disposable-repository walkthroughs, live agent-compliance checks, and new tests or verification harnesses are excluded from scope.

## Non-goals

- Adding a new standalone rule ID (such as `git-worktree-safety`) or a new skill under `skills/`.
- Supporting agent-executed worktree removal, pruning, branch deletion, or remote pushes.
- Writing multi-paragraph procedures for rare merge-strategy, autostash, or stash-index edge cases.
- Using interactive TTY Git commands such as `git add -p`.
- Rewriting `skills/merge-master/SKILL.md`, `skills/review/SKILL.md`, or `skills/review-diff/SKILL.md` (track separately as a follow-up).
- Reformatting bullet indentation or prose in other unrelated `rules/standalone/*.md` or `rules/skills/*.md` files.
- Changing installer, uninstaller, CLI, or manifest code under `tools/`.
- Modifying any external consumer workspace's `AGENTS.md`.
- Adding manual acceptance steps, disposable-repository tests, or new test harnesses.

## Related decisions

- [D-00009: Git worktree safety rules](../decisions/D-00009-git-worktree-safety-rules.md)
- [D-00002: Documentation organization](../decisions/D-00002-documentation-organization.md)
- [D-00007: Interactive CLI and modular skill/rule installation](../decisions/D-00007-interactive-cli-and-modular-installation.md)

## Design

### Target content for `rules/standalone/git-safety.md`

```markdown
## Git Safety

### Remotes and Local Writes

- Use `git ls-remote` to read remote refs. `git fetch` updates local Git state. Never request fetch pruning (`--prune`/`-p` or `--prune-tags`/`-P`).
- Local non-destructive writes are allowed, including:
  - `git checkout --no-overwrite-ignore -b` and `git switch --no-overwrite-ignore -c`
  - `git branch` (creating or listing branches only)
  - `git worktree add`
  - `git add -- <task-paths>` for explicit task-owned paths. Never use `git add -p`. Avoid `git add -A`, `git add .`, and `git commit -a` when unrelated changes exist. Pause if task changes cannot be separated from user edits.
  - `git commit`
  - `git merge --no-overwrite-ignore <source>`. Always name the source and never request `--autostash`. Pause if the merge could overwrite existing work or ignored local files.
  - `git stash push -- <task-paths>` for task-owned tracked paths only, without `-u`/`--include-untracked` or `-a`/`--all`. Use `git stash apply <stash>` for the intended entry and preserve existing work.
  - `git tag` (local creation only)
- Remote-mutating operations are prohibited even if requested or confirmed, including:
  - `git push`, `git push --force`, `git push --delete`, and pushing tags
  - `git remote set-url`, `git remote add`, `git remote remove`, and `git remote rename`
- Git removal, pruning, maintenance, and discard operations are prohibited even if requested or confirmed, including:
  - `git worktree remove` (with or without `--force`), `git worktree prune`, and `git worktree unlock`
  - `git gc` and `git maintenance`
  - `git branch -d` and `git branch -D`
  - Other ref deletion and stash deletion (`git stash drop`, `git stash pop`, `git stash clear`)
  - Git discard commands (`git reset --hard`, `git clean`, `git restore`, `git checkout --`)
  - Manual deletion of a worktree directory (such as `rm -rf`)
- These bans apply through aliases and wrappers. Skip commands already known to trigger prohibited effects. Leave remote pushes and removal operations to the user.

### Worktree Safety

- **Before adding a worktree or switching branches:**
  - Run `git worktree list --porcelain` and check the requested branch and any destination path. Reuse an accessible checkout of the branch; pause on conflicts and leave unrelated entries alone.
  - Use an explicit branch, `-b` with a start ref, or `--detach` with a commit when adding a worktree. Never use `-B` or override another worktree's checkout.
  - Use `--no-overwrite-ignore` for in-place `git checkout` or `git switch`, and pause on ignored-file conflicts.
- **Before editing, testing, staging, committing, or merging:**
  - Verify the absolute worktree root and checked-out branch (or detached `HEAD`).
  - Check existing changes, untracked files, and in-progress Git operations before reusing, switching, or merging a checkout. Preserve existing work, keep unrelated staged changes out of commits, and pause on overlap, active Git operations, or a need for isolation.
  - Run file operations and tests in the verified worktree, use an explicit Git working directory or `git -C <path>`, and keep working-tree operations out of bare repositories.
- **When handing off a task:**
  - Include the repository, branch (or detached `HEAD`), absolute worktree path, and base ref when relevant.
```

### Catalog description

Retain `"Local-only non-destructive git writes; blocks remote pushes and removals; worktree safety"` on the `git-safety` entry in `rules/catalog.json`.

### Parity and compatibility checks

- `tools/common/agents_file.py` (`compose_agents_markdown`) concatenates fragments verbatim under `# Development Rules\n\n`. Keeping `## Git Safety` as the first line preserves:
  - `tests/test_catalog.py` (`test_load_repository_catalog_and_parity_with_root_agents_md` and `test_compose_agents_markdown_subsets`)
  - `tests/test_cli.py` (`self.assertIn("## Git Safety", agents_text)`)
  - `README.md` anchor `[Git Safety](./AGENTS.md#git-safety)`
- `AGENTS.md` must match `compose_agents_markdown(catalog.skill_ids, catalog.rule_ids, catalog, REPOSITORY_ROOT)` byte-for-byte.

## Implementation steps

1. Replace the contents of `rules/standalone/git-safety.md` with the concise target Markdown specified in **Design**.
2. Synchronize the `## Git Safety` section in root `AGENTS.md` so it matches `compose_agents_markdown` output verbatim and leaves all other sections untouched.
3. Run `python3 -m unittest discover tests` and require a passing result before updating the status records.
4. Update status records in the same change:
   - Set `docs/decisions/D-00009-git-worktree-safety-rules.md` status to `Accepted` and update its row in `docs/decisions/README.md`.
   - Set `docs/plans/P-00010-git-worktree-safety-rules.md` status to `Implemented` and update its row in `docs/plans/README.md`.

## Test plan

Run `python3 -m unittest discover tests` to verify repository compatibility:

- `tests/test_catalog.py`: catalog validation, exact `catalog.rule_ids` preservation, `compose_agents_markdown` subset checks (`## Git Safety` header), and exact byte-for-byte parity between composed fragments and root `AGENTS.md`.
- `tests/test_agents_file.py`: managed block insertion, update, diff, and removal with the updated `AGENTS.md`.
- `tests/test_cli.py`, `tests/test_install.py`, `tests/test_uninstall.py`: selective installation, update propagation, and clean uninstallation of `git-safety`.

This existing suite is the only verification step.

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Root `AGENTS.md` drifts from `rules/standalone/git-safety.md`. | Synchronize `AGENTS.md` with `compose_agents_markdown` and verify via `tests/test_catalog.py` parity test. |
| `git worktree add -B` resets an existing branch. | Require explicit creation targets and explicitly forbid `-B`. |
| Broad staging absorbs unrelated edits or `git add -p` hangs in a non-interactive terminal. | Stage explicit paths with `git add -- <task-paths>`, prohibit `git add -p`, and avoid `-A`/`.`/`commit -a` when unrelated changes exist. |
| Unrelated staged changes in a reused worktree get swept into a new commit. | Preserve existing work, keep unrelated staged changes out of commits, and pause on overlap or isolation needs. |
| A merge uses an unintended upstream or risks existing files. | Name the source, use `--no-overwrite-ignore`, prohibit requesting `--autostash`, and pause when an overwrite risk is identified. Use `--no-overwrite-ignore` on in-place switches too. |
| A stash takes unrelated work or application uses the wrong entry. | Scope stash creation to task-owned tracked paths and explicitly name the intended entry when applying. Preserve existing work. |
| Fetch or automatic maintenance has removal effects through Git settings. | Prohibit explicit pruning and skip any command already known to produce a prohibited effect. Leave configuration and maintenance settings user-owned. |
| A locked or missing worktree entry blocks unrelated work. | Scope conflicts to the requested branch and destination path and leave unrelated entries alone. |
| Existing skill instructions (`merge-master`, `review`, `review-diff`) request fetch pruning or assume in-place branch switching. | The shared safety rule takes precedence; skill updates remain out of scope for this plan. |
| Updating a workspace that previously allowed a confirmed push changes its workflow. | Record that the ban takes effect on update and that pushes and cleanup now hand off to the user. |

## Acceptance criteria

- `rules/standalone/git-safety.md` retains `## Git Safety` and the compact worktree subsection. It prohibits remote mutations and agent-invoked removal, pruning, maintenance, and discard operations, even if requested or confirmed and including through aliases or wrappers. It also prohibits knowingly triggering those effects through another command.
- The rule describes fetch as updating local state and prohibits requesting pruning. Staging is task-scoped with an unconditional `git add -p` prohibition. Routine merges name their source and stash application names the intended entry. The rule adds no routine probes or special procedures for rare Git configurations.
- `rules/standalone/git-safety.md` contains zero project-specific conventions and zero `Why:` rationale paragraphs.
- `AGENTS.md` matches the composed output of `rules/catalog.json` byte-for-byte.
- `rules/catalog.json` retains the updated `git-safety` description without altering rule IDs or catalog structure.
- No files outside the declared **File modification boundaries** are modified.
- `python3 -m unittest discover tests` passes with zero failures.
- `D-00009`, `P-00010`, `docs/decisions/README.md`, and `docs/plans/README.md` reflect `Accepted` / `Implemented` status upon completion.

## Open questions

None
