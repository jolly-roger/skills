# D-00008: Review Skill Inline Comment Output Format

## Status

Accepted

## Date

2026-12-14

## Context

Outputs from the `review` and `review-diff` skills are primarily used as inline comments on GitLab and GitHub merge/pull requests. Currently, both skills define git setup and review scope, but do not specify an output format. As a result, after running a review, the user repeatedly has to ask the agent to rewrite findings into short, human-sounding inline comments using simple wording and only keyboard-typable ASCII characters.

At the same time, a reviewer needs quick triage context—such as where the issue is, its severity, and why it matters—to decide whether to post each comment, without having internal triage labels like severity copied into the GitLab/GitHub comment itself.

## Decision

1. **Embed the output format directly in review skills**: Define the output format section directly in `skills/review/SKILL.md` and `skills/review-diff/SKILL.md` (and any future branch-review skill) instead of creating a separate formatting skill or standalone `AGENTS.md` rule.
2. **Use a two-part per-finding structure, ordered by severity**:
   - Order findings from highest to lowest severity (`Blocker`, `High`, `Medium`, `Low`, `Nit`). Within each severity, sort by `Location` file path and then by numeric line number. For a range, use its first line. For a diff hunk, use the first line on the old or new side identified in `Location`. Put findings with a `Repository-wide` location last within that severity.
   - **Reviewer triage info (informational only)**:
     - Actual issue location by file and line, range, or diff hunk. For a diff hunk, identify the old or new side that represents the finding. Use `Repository-wide` as the `Location` when no single file represents the issue. Include the posting location when it differs. Identify the old side for a deleted line or the new side for an added line when a path and line number could point to either side of the diff.
     - One severity level based on demonstrated impact. Severity stays in triage.
     - Brief technical note explaining why the issue matters
   - **Ready-to-post comment**:
     - Use an inline comment when the issue can be anchored directly to the diff. For a finding outside the diff, use the changed line that caused the issue when one is available and name the affected code in the comment. Use a general review comment when there is no suitable inline anchor.
     - Put only the comment body in a fenced plain-text block. Keep the heading and triage information outside the fence.
     - Short, humanized, conversational tone with simple wording
     - Strictly limited to keyboard-typable ASCII characters (no em/en dashes, curly quotes, Unicode arrows, ellipsis characters, emojis, or special symbols; use `-`, `'`, `"`, `->`, `...`, and backticks)
     - When the finding depends on a non-ASCII character, refer to it by name or code point in the comment and preserve the exact source text in the triage note when exact spelling matters.
     - Do not include severity labels, category prefixes (such as `[Medium]` or `Nit:`), or internal triage notes in the comment body.
3. **Avoid filler findings**: If no meaningful issues are found, state that clearly instead of generating low-value comments.

### Severity rubric

- **Blocker** applies when demonstrated impact makes merging unacceptable, such as a startup crash that prevents a supported deployment from serving requests.
- **High** applies to a serious bug or regression in a supported workflow with bounded impact, such as a crash confined to an optional workflow that users can recover from by reopening the app. Fix it as a high priority.
- **Medium** applies to a material problem under identifiable conditions, such as incorrect results for a supported input.
- **Low** applies to a limited issue with minor impact.
- **Nit** applies to optional polish worth mentioning. Omit filler.

## Boundaries

A request to run a review returns findings and comment text in the response only. It performs zero remote review writes on GitHub or GitLab, including creating drafts or posting, publishing, or submitting comments or reviews through MCP, CLI, or API. Both skills must explain that a review returns its findings in the response and that an explicit request to post is a separate action governed by existing capabilities and authorization rules. Adding remote posting or draft capabilities is outside scope.

The skill instructions must specify the comment format and the zero-write boundary. Verification is limited to the existing automated suite for repository compatibility. Review execution and manual checks are outside that verification scope.

## Alternatives considered

### Separate `review-comments` skill linked via `requires`

Creating a standalone `skills/review-comments/SKILL.md` and declaring it in `requires` inside `rules/catalog.json` would avoid duplicating a small output-format section across `review` and `review-diff`. It was not selected because it adds catalog, manifest, and documentation overhead and forces agents to load an extra skill on every review for a small formatting section.

### Standalone `AGENTS.md` rule

Placing the comment style under `rules/standalone/` would inject review-comment formatting instructions into `AGENTS.md` for all coding tasks in workspaces that enable it. It was not selected because the formatting rules only apply during code reviews and should not add noise to general coding context.

### Inline-comments-only output without triage info or severity

Outputting only short inline comments would minimize response length, but it removes technical reasoning and severity context needed by the reviewer to evaluate whether a subtle finding is accurate and worth posting.

## Consequences

### Positive

- Eliminates the recurring follow-up prompt after `review` and `review-diff`.
- Keeps `review` and `review-diff` self-contained with zero changes to `rules/catalog.json` or installer tooling.
- Gives the reviewer triage information and copy-pasteable comments even when a finding has no suitable inline anchor.
- Explicit ASCII examples reduce the likelihood of non-keyboard Unicode characters slipping into comments.

### Negative

- Duplicates a small output-format section across `skills/review/SKILL.md` and `skills/review-diff/SKILL.md`, requiring both files to be updated if the format evolves.
- Slightly increases response length compared to inline-comments-only output.

## Related documents

- [P-00008: Review skill inline comment output](../plans/P-00008-review-skill-inline-comment-output.md)

## Supersedes

None

## Superseded by

None
