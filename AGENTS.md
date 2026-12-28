# Development Rules

## Pragmatic Functional Programming Rules

For every coding task, including new code generation, feature implementation, bug fixes, modifications, optimization, tests, code review, and refactoring, apply pragmatic functional programming in any language.

Before changing, generating, or reviewing code, read the `pragmatic-functional-programming` skill when it is accessible. Consult its reference documents selectively as relevant. If the skill is unavailable, still apply these defaults:

- Distinguish data, deterministic calculations, and actions with side effects.
- Prefer pure domain logic, immutable boundaries, and explicit state transitions when practical.
- Do not mutate caller-owned inputs unexpectedly; keep dependencies explicit and isolate I/O and other effects at understandable boundaries.
- Prefer readable composition, clear domain models, and idiomatic error handling.
- Validate untrusted inputs at boundaries and preserve contracts and observable behavior unless the requested change intentionally updates them.
- Respect existing architecture, framework conventions, performance, concurrency, and operational requirements.
- Allow classes, loops, owned local mutation, and other imperative constructs when clearer or idiomatic.
- Do not introduce FP libraries, unnecessary abstractions, or unrelated refactoring.

Prioritize correctness, project conventions, readability, maintainability, simplicity, and testability over functional purity.

## JavaScript Rules

For tasks that write, modify, test, or review JavaScript (`.js`, `.jsx`, `.mjs`, `.cjs`) or JSDoc-typed JavaScript, and for ECMAScript runtime semantics used by TypeScript/TSX and other JavaScript-ecosystem specializations, load and apply `pragmatic-functional-programming` first as foundational guidance, then read and apply the `javascript` skill when it is accessible.

`pragmatic-functional-programming` has precedence for general engineering decisions; `javascript` is the canonical ECMAScript base for language semantics, runtime validation, ownership, and async lifecycles. Pair `javascript` with separate runtime, framework, or TypeScript skills (`.ts`, `.tsx`) for host APIs, UI conventions, or static type-system rules. Consult the skill's references for the behavior being changed, preserve observable contracts unless explicitly requested, and verify changes through deterministic tests and the project's existing checks.

If `pragmatic-functional-programming` is unavailable, do not apply `javascript`.

## TypeScript Rules

For every TypeScript and TSX coding task, load and apply `pragmatic-functional-programming` first, `javascript` second, and `typescript` third when accessible. Consult each skill's reference documents selectively as relevant.

`pragmatic-functional-programming` owns general engineering decisions, `javascript` owns ECMAScript runtime semantics, and `typescript` owns static type-system rules. On conflict, `pragmatic-functional-programming` has precedence over `javascript`, and `javascript` has precedence over `typescript` for runtime/ECMAScript semantics.

If `pragmatic-functional-programming` is unavailable, do not apply `javascript`, `typescript`, or their fallback rules. If `javascript` is unavailable, do not apply or claim to apply the dependent `typescript` skill, but retain the mandatory TypeScript modeling policies and fallback safety rules below.

Apply these mandatory policies:

- Prefer `interface` for named object contracts, especially public and domain-facing objects. An object `type` alias is permitted when an established project convention or TypeScript constraint makes it the clearer representation; do not convert existing code solely for stylistic uniformity.
- Use `type` for unions, tuples, primitive aliases, mapped or conditional types, and shapes that are not naturally expressed as interfaces.
- Avoid deriving domain and API models through `Omit` or chains of utility types. Prefer explicit contracts or genuinely meaningful shared interfaces.
- Permit a narrow utility-type use in a local adapter, generic helper, or third-party integration only when it is clearer than an explicit duplicate contract and does not weaken domain semantics.
- Prefer shallow, cohesive models, but preserve meaningful nested concepts rather than flattening them mechanically.

When `pragmatic-functional-programming` and `javascript` are available but the `typescript` skill is not (or when `javascript` is unavailable per the rule above), apply these fallback rules:

- Do not introduce `any`, TypeScript suppression directives, or weaker compiler or linter settings merely to silence errors.
- Use `unknown`, narrowing, or runtime validation when a value crosses a trust boundary identified by `pragmatic-functional-programming`; do not rely on a TypeScript assertion as runtime validation.
- Do not leave unintended floating promises; use TypeScript-aware tooling and explicit supervision for intentionally detached work.

## Implementation Planning

For tasks that create, file, refine, update, or review plans (including
implementation plans) for features, fixes, migrations, or cross-service work,
read and apply the `implementation-plan` skill when available.

Determine the effective schema before creating, refining, or reviewing a plan:
an explicit repository-owned plan template or authoring guide (for example,
under `docs/plans/` or the repository's documentation directory) governs the
fields and conventions it covers, including explicit omissions; use
`templates/plan.md` for aspects the repository leaves unspecified. Sibling and
legacy plans are never schema sources. Apply this precedence in every mode and
in the completion checklist, and read and apply any other relevant language,
framework, or engineering skills.

When creating a plan, applying status changes, or performing an authorized
removal, update any maintained repository plan index or README summary
(relevant entries and any maintained summary counts) in the same change using
the documented repository labels.

Creating, refining, or reviewing a plan is a planning-only activity:
investigate the codebase and project context without modifying application
code, tests, dependencies, or configuration. Enforce strict concern-based
boundaries, preserve approved solutions, exclude environment/configuration
changes unless explicitly required, and keep all verification steps automated,
simple, and behavior-focused.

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

## Jira Safety

  - Treat Jira as assigned-to-me only by default.
  - Every Jira search must include `assignee = currentUser()` unless I explicitly request a broader query.
  - Before reading or mutating a specific Jira issue, verify its assignee is `currentUser()`.
  - Before implementation, fetch the latest ticket data when needed and use it as part of the implementation context.
  - In other cases, a cached ticket version may be used if one is already available.
  - If assignee verification is unavailable or the issue is not assigned to me, ask before proceeding.
  - Never mutate Jira issues not assigned to me unless I explicitly name the issue and request the mutation.

## MongoDB Safety

  - Treat `db` as the workspace-local MongoDB alias for the active project.
  - All MongoDB operations must target only the local database referenced by `db`.
  - Do not read, query, aggregate, export, mutate, or inspect any other MongoDB database, including `admin`, `config`, and `local`, unless I explicitly request it.
  - Before any MongoDB write operation, state the exact target database and collection.

## SCSS Rules

- The main class in a component SCSS file must use the component name in kebab case.
- All child classes must be nested according to the component hierarchy and usage.
- Avoid flat, loosely named selectors when the styles belong to a specific component.
- Always use `rem` units in SCSS, with `1rem = 16px`.

## JSX Rules

- JSX markup ternary operators must not contain nested ternary operators.

## README Guidance

  - README files should stay high-level and summarize the broader information.
  - Do not duplicate detailed content that already exists in other markdown files.
  - When details are needed, link or refer to the source markdown file instead of repeating the information.
  - README files should describe the repository content and purpose, not explain why or how the README was written.
  - README files should not refer to themselves or explain the README content as content.
