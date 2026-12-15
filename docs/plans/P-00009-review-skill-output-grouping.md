# P-00009: Review Skill Output Grouping

## Status

Implemented

## Date

2026-12-15

## Objective

This plan follows [P-00008](./P-00008-review-skill-inline-comment-output.md). Group each ready-to-paste comment with its finding and require an exact, selectable diff anchor for every inline comment in `review` and `review-diff`.

Currently, each finding renders a bullet list (`Location`, `Severity`, `Note`) followed by a standalone top-level bold heading (`**Inline comment**` or `**General review comment**`) and a top-level fenced `text` block. In terminal and Markdown renderers, the comment block looks disconnected from its triage header and reads like the start of a new section or separate finding.

## Scope

- Update `### Per-finding structure` and `### Example output` in `skills/review/SKILL.md`.
- Update `### Per-finding structure` and `### Example output` in `skills/review-diff/SKILL.md` with the identical formatting specification.
- Verify repository compatibility with the existing automated regression suite.

## Strict boundaries

- Limit implementation to `### Per-finding structure` and `### Example output` in the two source skill files. After verification, the only additional edits are the P-00009 status here and in the plans index.
- Preserve git setup, review depth, ordering, the severity rubric, ASCII and no-findings rules, and the two-part triage and comment structure. Use numbered headings to separate findings without horizontal rules.
- Preserve the response-only review boundary, including zero remote review writes. Explicit posting requests remain separate actions subject to existing authorization.
- Limit verification to the existing automated regression suite and one-off, read-only automated source checks for section scope and parity. All manual checks are excluded, including manual diff inspection, live review execution, rendering checks, and trial posting. Do not add test files, scripts, or dependencies.

## Non-goals

- Adding or changing remote posting or draft capabilities.
- Updating installed copies under `.agents/skills/`, running toolkit updaters, or adding rollout or release documentation (the existing automated suite may still exercise install and update flows in its test fixtures).
- Modifying P-00008, D-00008, the catalog, `AGENTS.md`, tooling, test files, skill summaries, or other skills. Any expansion requires the user's approval.

## Related decisions

- [D-00008: Review skill inline comment output format](../decisions/D-00008-review-skill-inline-comment-output.md)

## Design

Both skills use the same numbered heading, nested comment block, and anchor rules.

### Per-finding structure

For each finding, output a numbered `###` heading followed by a single bullet list:

1. **Finding heading**: ``### <N>. [<Severity>] `<Location>` ``
   - `<N>` is the 1-based finding number in sorted order.
   - `<Severity>` is one level from the severity rubric (stays in the heading/triage, never inside the comment body).
   - `<Location>` is the actual issue location as `<path>:<line>`, a line range, or a diff hunk. Specify the old or new side for every hunk and whenever a line or range is ambiguous. Use the old side for deleted lines and the new side for added lines. Wrap file locations in backticks and place the side qualifier outside them, as in `` `src/pagination.ts:42` (old side) ``. Use plain `Repository-wide` (no backticks) when no single file represents the issue.
2. **Finding details (bullet list under the heading)**:
   - For an inline comment, `- **Post at:** <location>` is the first bullet when the heading's `Location` does not already identify the exact selectable anchor. This includes a different file or line, a whole hunk without a precise target, and a broader range than the intended anchor. Follow the same backtick and old/new side rules. Keep the actual `Location` in the heading.
   - `- **Note:**` — brief technical explanation of why the issue matters in 1-2 short sentences.
   - `- **Inline comment:**` or `- **General review comment:**` — followed by a blank line and a 2-space-indented fenced `text` block containing only the ready-to-paste comment body.
     - Use **Inline comment** only when the reviewed diff provides one exact posting anchor. Include the diff path and either a selectable line or a contiguous range whose selectability is established for the target review. If range selectability cannot be established, use one precise selectable line on the applicable diff side. For an issue outside the diff, use the exact changed line that caused it if selectable and name the affected code in the body.
     - Use **General review comment** when no exact anchor can be established. Omit `Post at` and include enough location context in the body for the reader to find the issue.
     - Keep the comment label and all triage fields outside the fence.

### Example output

Show two consecutive findings in the example so the boundary between findings and both comment types are explicit. Keep the example wrapped in a 4-backtick `markdown` fence in both `SKILL.md` files so the example's `###` headings do not collide with `SKILL.md`'s own `###` section headings and the 2-space fence indentation remains visible:

````markdown
### 1. [Medium] `src/pagination.ts:40-47` (new side)

- **Post at:** `src/pagination.ts:42` (new side)
- **Note:** The next-page offset advances by `pageSize + 1`, so every full page drops the next record from the results.
- **Inline comment:**

  ```text
  Can we advance by `pageSize` here? The extra 1 skips a record after every full page.
  ```

### 2. [Low] `tests/pagination.test.ts:18-24`

- **Note:** The unchanged pagination test only covers one page, leaving cross-page offsets untested. The diff has no selectable anchor for this coverage gap.
- **General review comment:**

  ```text
  Consider adding a multi-page test case in `tests/pagination.test.ts` (around lines 18-24) so the offset calculation across page boundaries is covered.
  ```
````

## Implementation steps

1. Capture the pre-change contents of both skill files and the workspace's existing change state for the automated scope check.
2. Update `### Per-finding structure` and `### Example output` in both skill source files with identical text. Keep the example wrapped in a 4-backtick `markdown` fence.
3. Run the automated scope and parity checks and the existing regression suite described below.
4. After all checks pass, update `P-00009` status to `Implemented` in this document and in `docs/plans/README.md`.

## Test plan

- Run `python3 -m unittest discover tests` to confirm repository compatibility (skill discovery, manifest hashing, catalog parity, and install/update/uninstall flows). Consistent with `D-00008`, this suite verifies repository compatibility only and does not execute either review skill to validate live rendered output.
- Run a read-only automated comparison against the pre-change baseline. Fail if the implementation changes a path outside the two skill files or changes any text outside the bodies of `### Per-finding structure` and `### Example output` in either file. Compare the remaining text byte for byte, preserving the headings and treating headings inside fenced examples as example content. Preserve pre-existing workspace changes.
- Run a read-only automated comparison of the full `## Output format` sections. Fail if their contents differ.

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Output format instructions drift between `review` and `review-diff`. | Keep the `## Output format` section identical in both files and verify with `diff`. |
| Indented `text` fence under a bullet list item renders inconsistently if indented by the wrong number of spaces. | Specify 2-space indentation aligned with the bullet text and include a two-finding example in both skill files. |
| A broad or ambiguous location leaves the reviewer guessing where to post. | Keep the actual `Location` in the heading. Use `Post at` when `Location` does not identify the exact inline anchor. Fall back from an unconfirmed range to a precise selectable line, then to a general comment if no line is available. |

## Acceptance criteria

- `skills/review/SKILL.md` and `skills/review-diff/SKILL.md` specify identical `## Output format` sections using the numbered `### <N>. [<Severity>]` heading and nested comment bullet structure without horizontal rules.
- Both skills require an exact selectable anchor through `Location` or `Post at`. An unconfirmed range falls back to a precise selectable line, then to a general comment if no line is available. The matching examples show an inline comment with `Post at` and a general comment without it.
- Automated checks confirm that the implementation stayed within the two permitted section bodies in each skill and that the complete output sections match. Only the P-00009 status entries are updated after verification.
- `python3 -m unittest discover tests` passes with zero failures.

## Open questions

None
