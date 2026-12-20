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
