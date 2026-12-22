# Template and sections

## Precedence between local templates and engineering rules

Before using the skill's fallback template (`templates/plan.md`), check the
workspace for repository-owned planning rules (`AGENTS.md`, `docs/plans/`, or
repository-local planning templates and authoring guides):

- **Repository-specific templates** govern document structure, section names,
  metadata, naming, terminology, and formatting.
- **This skill** governs the required planning information and engineering rigor
  (planning-only boundary, solution fidelity, concern boundaries, persisted
  readiness, automated-only verification, simple behavior-focused tests).
- When a local template organizes required information under different headings,
  populate its corresponding sections rather than introducing duplicate
  headings.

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
    `Readiness` is `Draft — blocked (do not implement)`.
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
