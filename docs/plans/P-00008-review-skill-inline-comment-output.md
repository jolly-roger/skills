# P-00008: Review Skill Inline Comment Output

## Status

Implemented

## Date

2026-12-14

## Objective

Update the `review` and `review-diff` skills so each finding pairs triage information with a short, ready-to-paste GitLab or GitHub comment in plain ASCII. Use inline comments when a suitable diff anchor exists and general review comments when one is unavailable.

## Scope

- Update `skills/review/SKILL.md` to include the standardized two-part output format, posting guidance, and comment writing rules.
- Update `skills/review-diff/SKILL.md` to include the same guidance.
- Update `skills/README.md` descriptions for `review` and `review-diff` if needed so they accurately reflect the comment output.
- Verify repository compatibility with the existing automated regression suite.

## Boundaries

- A request to run a review returns findings and comment text in the response only. It performs zero remote review writes on GitHub or GitLab, including creating drafts or posting, publishing, or submitting comments or reviews through MCP, CLI, or API. Both skills must explain that a review returns its findings in the response and that an explicit request to post is a separate action governed by existing capabilities and authorization rules.
- The skill instructions must specify the comment format and the zero-write boundary. Verification is limited to the existing automated suite for repository compatibility. Review execution and manual checks are outside that verification scope.

## Non-goals

- Adding or changing remote posting or draft capabilities.
- Creating a new skill (such as `review-comments`) or adding a standalone rule in `rules/standalone/`.
- Modifying `rules/catalog.json`, `AGENTS.md`, or installer/uninstaller code under `tools/`.
- Changing the git workflow or review depth differences between `review` and `review-diff`.

## Related decisions

- [D-00008: Review skill inline comment output format](../decisions/D-00008-review-skill-inline-comment-output.md)

## Design

Both `skills/review/SKILL.md` and `skills/review-diff/SKILL.md` retain their existing git preparation and review scope steps. A final workflow step and an **Output format** section are added to each skill with the following structure:

### Per-finding output structure

Order findings from highest to lowest severity (`Blocker`, `High`, `Medium`, `Low`, `Nit`). Within each severity, sort by `Location` file path and then by numeric line number. For a range, use its first line. For a diff hunk, use the first line on the old or new side identified in `Location`. Put findings with a `Repository-wide` location last within that severity.

For each finding, output:

1. **Reviewer triage**
   - **Location** gives the actual issue location as `<path>:<line>`, a line range, or a diff hunk. For a diff hunk, identify the old or new side that represents the finding. Use `Repository-wide` as the `Location` when no single file represents the issue. Include a separate **Post at** location when the inline anchor differs. Identify the old side for a deleted line or the new side for an added line when a path and line number could point to either side of the diff.
   - **Severity** uses the impact rubric below and stays in triage.
   - **Note** explains the technical reason or impact in 1-2 short sentences.
2. **Ready-to-paste comment**
   - Use an **Inline comment** when the issue has a suitable anchor in the diff. For an issue outside the diff, anchor the comment to the changed line that caused it when one is available and name the affected code in the body.
   - Use a **General review comment** when no suitable inline anchor exists. Include enough location context in the body for the reader to find the issue.
   - Put only the comment body in its own fenced `text` block. Keep the comment label and all triage fields outside the fence.

### Severity rubric

- **Blocker** applies when demonstrated impact makes merging unacceptable, such as a startup crash that prevents a supported deployment from serving requests.
- **High** applies to a serious bug or regression in a supported workflow with bounded impact, such as a crash confined to an optional workflow that users can recover from by reopening the app. Fix it as a high priority.
- **Medium** applies to a material problem under identifiable conditions, such as incorrect results for a supported input.
- **Low** applies to a limited issue with minor impact.
- **Nit** applies to optional polish worth mentioning. Omit filler.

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

## Implementation steps

1. Update `skills/review/SKILL.md`:
   - Add a final workflow step referencing the output format.
   - Add an `Output format` section covering the two-part structure, ordering (including sort keys for ranges and diff hunks), posting guidance, severity rubric, comment-only fences, ASCII rules, no-issues behavior, the response-only boundary, and how explicit posting requests are handled as separate actions.
   - Optionally refine the frontmatter `description` to mention ready-to-post comments.
2. Update `skills/review-diff/SKILL.md`:
   - Add the matching final workflow step and `Output format` section so both review skills stay consistent.
   - Optionally refine the frontmatter `description` to match.
3. Update `skills/README.md` summaries for `review` and `review-diff` if needed to mention ready-to-post comments.
4. Run `python3 -m unittest discover tests` to verify all existing skill, catalog, and installer/uninstaller tests pass.
5. Upon completion, update `D-00008` status to `Accepted`, `P-00008` status to `Implemented`, and update both index tables (`docs/decisions/README.md` and `docs/plans/README.md`).

## Test plan

Run `python3 -m unittest discover tests` to check repository compatibility, including skill discovery, SHA-256 manifest generation, catalog parity, and install/update/uninstall flows. The suite does not execute either review skill to assess generated comments or remote writes.

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Output format instructions drift between `review` and `review-diff`. | Keep the `Output format` section identical in both files and update both together. |
| ASCII conversion changes a source literal used as evidence. | Use character names or code points in comments and keep exact source text in triage. |
| A finding outside the diff is posted on an unrelated line. | Use a changed line that caused the finding or provide a general review comment. |
| Copying a comment picks up the triage fields or severity label. | Put only the comment body inside the fenced text block, including literal backticks. |

## Acceptance criteria

- `skills/review/SKILL.md` and `skills/review-diff/SKILL.md` both specify the same two-part format, ordering, posting guidance, five-level severity rubric, ASCII rules, no-issues behavior, and zero remote review writes for a standard review.
- Both skills specify the sort keys for ranges and hunks and explain how to handle explicit posting requests as separate actions.
- No changes are made to `rules/catalog.json`, `AGENTS.md`, or `tools/`.
- `python3 -m unittest discover tests` passes with zero failures.

## Open questions

None
