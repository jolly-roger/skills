---
name: review
description: Fetch the latest base branch, update the work branch, compare the work branch against the base branch, and review the changes together with their implementation context, returning triage info and ready-to-post comments. Use when the review should cover not only exact diff hunks, but also the surrounding function, method, component, helper, or related call sites touched by the change, including clear redundant logic or unnecessary repeated work introduced by the change.
---

# Review work branch against base branch with implementation context

Extract from the user request:

- repository/project name, if provided
- work branch identifier, if provided
- base branch, if provided

Workflow:

1. Move to the specified repository.
2. Determine the base branch.
   - Prefer the base branch explicitly named by the user.
   - Otherwise use the repository's standard integration branch, usually `master` or `main`.
3. Fetch the latest base branch:

   ```bash
   git fetch origin <base-branch> --prune
   ```

4. Determine the work branch to review.
   - Prefer the branch explicitly named by the user.
   - Otherwise use the current branch.
5. Checkout the work branch if necessary.
6. Pull latest changes for the work branch:

   ```bash
   git pull --ff-only
   ```

7. Review the work branch against latest `origin/<base-branch>`.
8. Expand the review beyond raw diff hunks:
   - If a function or method changed, review the whole function or method.
   - If a component changed, review the whole component.
   - If a helper changed, review its main callers and the values passed in and out.
   - If a type, interface, or schema changed, review the main consumers affected by that contract.
   - If a condition, calculation, or data transformation changed, verify the surrounding flow that produces and consumes that value.
9. Look explicitly for implementation waste introduced by the change:
   - redundant second passes over the same data
   - duplicate aggregation or recomputation of a value already available
   - dead assignments or fields that are structurally present but never meaningfully populated
   - helper splits that preserve behavior but leave unnecessary work behind
10. Focus findings on bugs, regressions, inconsistent behavior, missing propagation, unnecessary repeated work, misleading types, and missing tests.
11. Format all findings in the response using the Output format section below without performing any remote review writes.

Recommended comparison commands:

```bash
git status
git branch --show-current
git log --oneline origin/<base-branch>..HEAD
git diff --stat origin/<base-branch>...HEAD
git diff origin/<base-branch>...HEAD
```

Recommended context-gathering commands:

```bash
git diff origin/<base-branch>...HEAD -- <path>
sed -n '<start>,<end>p' <path>
rg "<symbol-name>" <path-or-dir>
```

## Output format

Return findings and comment text in the response only. Perform zero remote review writes on GitHub or GitLab, including creating drafts or posting, publishing, or submitting comments or reviews through MCP, CLI, or API. An explicit request to post comments is a separate action governed by existing capabilities and authorization rules.

### Ordering

Order findings from highest to lowest severity (`Blocker`, `High`, `Medium`, `Low`, `Nit`). Within each severity, sort by `Location` file path and then by numeric line number. For a range, use its first line. For a diff hunk, use the first line on the old or new side identified in `Location`. Put findings with a `Repository-wide` location last within that severity.

### Per-finding structure

For each finding, output:

1. **Reviewer triage**
   - **Location**: Actual issue location as `<path>:<line>`, a line range, or a diff hunk. For a diff hunk, identify the old or new side that represents the finding. Use `Repository-wide` when no single file represents the issue. Include a separate **Post at** location when the inline anchor differs. Identify the old side for a deleted line or the new side for an added line when a path and line number could point to either side of the diff.
   - **Severity**: One level from the severity rubric below (stays in triage).
   - **Note**: Brief technical explanation of why the issue matters in 1-2 short sentences.
2. **Ready-to-paste comment**
   - Use an **Inline comment** when the issue has a suitable anchor in the diff. For an issue outside the diff, anchor the comment to the changed line that caused it when one is available and name the affected code in the body.
   - Use a **General review comment** when no suitable inline anchor exists. Include enough location context in the body for the reader to find the issue.
   - Put only the comment body in its own fenced `text` block. Keep the comment label and all triage fields outside the fence.

### Severity rubric

- **Blocker**: Demonstrated impact makes merging unacceptable, such as a startup crash that prevents a supported deployment from serving requests.
- **High**: Serious bug or regression in a supported workflow with bounded impact, such as a crash confined to an optional workflow that users can recover from by reopening the app. Fix it as a high priority.
- **Medium**: Material problem under identifiable conditions, such as incorrect results for a supported input.
- **Low**: Limited issue with minor impact.
- **Nit**: Optional polish worth mentioning. Omit filler.

### Example output

- **Location** `src/pagination.ts:42`
- **Severity** Medium
- **Note** The next-page offset advances by `pageSize + 1`, so every full page drops the next record from the results.

**Inline comment**

```text
Can we advance by `pageSize` here? The extra 1 skips a record after every full page.
```

### Comment writing rules

- Keep each comment short, direct, and natural (human-sounding, simple wording, typically 1-3 sentences).
- Do not include severity labels, category prefixes (e.g., `[Medium]`, `Nit:`), or internal triage notes in the comment body.
- Use only characters that can be typed directly on a standard keyboard (plain ASCII):
  - Use `-` instead of em-dash or en-dash
  - Use straight quotes `'` and `"` instead of curly quotes
  - Use `->` instead of Unicode arrows
  - Use `...` instead of the single ellipsis character
  - Use plain backticks `` ` `` for code identifiers
  - Do not use emojis, Unicode bullets, or special typographic symbols
- When a finding depends on a non-ASCII character, refer to it by name or code point in the comment, such as `U+2019`. Preserve the exact source text in the triage note when exact spelling matters.
- If no actionable issues are found, state that briefly and do not invent filler comments.
