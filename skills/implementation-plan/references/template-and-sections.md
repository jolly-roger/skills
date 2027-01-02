# Template and sections

## Precedence between local templates and engineering rules

Determine the **effective schema** before creating, refining, or reviewing a
plan by checking the workspace for an explicit repository-owned plan template or
authoring guide (for example, in `AGENTS.md`, `docs/plans/`, or another
repository-owned documentation path):

- **Explicit repository-owned templates and authoring guides** govern document
  structure, section names, metadata, naming, terminology, formatting, and any
  explicit omissions they define. For example, a repository-authorized `State`
  key is valid under that repository's schema.
- **Fallback (`templates/plan.md`)** governs all aspects the repository leaves
  unspecified.
- **Sibling and legacy plans are never schema sources.** Do not infer a local
  convention by copying header fields or formatting from older or sibling plan
  documents.
- Apply this precedence in every mode (`Create`, `Refine`, and `Review`) and in
  the completion checklist.
- **This skill** governs the required planning information and engineering rigor
  (planning-only boundary, solution fidelity, concern boundaries, persisted
  readiness, automated-only verification, simple behavior-focused tests).
- When a local template organizes required information under different headings,
  populate its corresponding sections rather than introducing duplicate
  headings.

## Header metadata contract

When using the fallback schema (`templates/plan.md`), use the standard header
block in the exact field order below:

| Field | Allowed values / format | Guidance |
| --- | --- | --- |
| `Status` | `Planned`, `In progress`, `Blocked`, `In review`, `Done`, `Archived` | Current lifecycle state of the plan. |
| `Readiness` | `Execution-ready`, `Draft — blocked (do not implement)` | Indicates whether the plan can be acted on. Omit this field when `Status` is `Archived`. |
| `Created` | ISO 8601 calendar date (e.g., `2026-12-28`) | Set once at creation and never overwritten on subsequent updates. |
| `Updated` | ISO 8601 calendar date (e.g., `2026-12-28`) | Refreshed on meaningful content or status edits. |
| `Owner` | Full name or `Unassigned` | Person responsible for the plan, or `Unassigned`. |
| `Primary service` | Backtick-wrapped repository or module name | Omit for single-app repositories or when not applicable. |
| `Implementation` | `Not started`, `In progress`, `Done`, `Not applicable (no code changes required)` | Records implementation progress. Use only the enum value and put branch names, PR links, or prose in supplementary fields for new or edited metadata. |

### Fallback lifecycle invariants

- `Planned`, `In progress`, `In review`, and `Done` pair with `Execution-ready`.
- `Blocked` requires `Draft — blocked (do not implement)` and an `Unresolved blockers` section.
- `Done` requires `Implementation: Done` or `Implementation: Not applicable (no code changes required)`.
- Under the fallback, an archived plan omits `Readiness` and retains its recorded implementation progress and any unresolved blockers. An archived plan is ineligible for implementation, including when the repository represents archival using its own schema.
- Other `Status` and `Implementation` combinations are left unspecified.

### Optional / supplementary metadata fields

Always place optional or supplementary metadata fields below the standard block
using canonical key names when needed:

- `Jira` (or `Ticket`)
- `Index`
- `Branch`
- `Base branch`
- `MR` (or `PR`)
- `Verification`
- `Implementation notes`
- `Initiative`
- `Note`
- `Related plans:` (with nested `> - ...` bullets)

For selective linkage, populate `Related plans:` using nested
`> - <path or link> — <brief relationship>` bullets (or the local template's
equivalent field or section when an explicit repository-owned template defines
one) whenever discovery finds plans that **materially affect** the current
plan—such as a shared initiative, contract, dependency, or rollout order; a
relied-upon architectural decision, constraint, or rationale; or a prerequisite,
follow-up, overlapping in-flight plan, or superseded plan. Honor an explicit
omission of related-plan metadata or a related-plan section in the effective
schema, and use the fallback `Related plans:` field when the repository leaves
the convention unspecified. Omit incidental search matches that merely mention
the same file or keyword without materially affecting the plan, and omit
placeholder links when none apply. When the plan relies on a specific decision
or constraint from a related plan, cite those relied-upon decisions or
constraints in `Evidence and assumptions` (or `Dependencies` when they impose an
ordering or contract dependency), or their effective-schema equivalents,
including when the schema explicitly omits related-plan metadata.

## Fallback title and metadata flexibility

When using `templates/plan.md` in repositories without a local template, include
ticket identifiers and service names **only when applicable**:

- Ticket + service: `# PROJ-123 — Billing API | Improve failure handling`
- Service/app only: `# Notification Worker | Implement message deduplication`
- Single-app / ticketless: `# Implement configuration loading`

Omit `Primary service` or ticket metadata when the project is a single
application or has no issue tracker.

## Required vs. conditional planning information

When using `templates/plan.md`:

- **Always required:**
  - `Context and goal`
  - `Evidence and assumptions`
  - `Scope` (`In scope`, `Out of scope`, and `Preserved behavior`)
  - `Current implementation`
  - `Implementation plan`
  - `Acceptance criteria`
  - `Tests and verification`
- **Conditional (include only when genuinely relevant; omit rather than leaving empty):**
  - `Unresolved blockers` (under `Evidence and assumptions`) — required whenever
    `Readiness` is `Draft — blocked (do not implement)`. Retain unresolved
    blockers for archived plans even when the fallback omits `Readiness`.
  - `Dependencies` — external services, releases, or blocking decisions.
  - `Rollout and operational considerations` — deployment ordering,
    compatibility windows, observability, or rollback.
  - `Decisions and execution notes` — living log for multi-session or
    fresh-agent handoffs.
  - `Source notes` — links to tickets, merge requests, contracts, or reference
    docs.

## Template hygiene rules

- Replace every placeholder before finalizing.
- Delete all instructional prose and HTML comments from the template.
- Never leave empty headings.
