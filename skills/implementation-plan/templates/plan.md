# <Concise plan title — optionally prefixed with Ticket ID and/or Service>

> Plan status: Planned <!-- Allowed: `Planned`, `In progress`, `Blocked`, `In review`, `Done`, `Archived` -->
> Readiness: Execution-ready <!-- Allowed: `Execution-ready`, `Draft — blocked (do not implement)` --> <!-- Omit when `Plan status` is `Archived` -->
> Created: YYYY-MM-DD
> Updated: YYYY-MM-DD
> Owner: <Full Name or Unassigned>
> Primary service: `<repository-or-module>` <!-- Omit if single-app or not applicable -->
> Implementation: Not started <!-- Allowed: `Not started`, `In progress`, `Done`, `Not applicable (no code changes required)` -->

<!-- Full header metadata contract, lifecycle combinations, date handling, and supplementary fields: [template-and-sections.md](../references/template-and-sections.md#header-metadata-contract). Remove all instructional comments when instantiating a plan. -->

## Context and goal

Explain the problem, the approved or proposed solution direction, why the change
is needed, and the concrete outcome required.

## Evidence and assumptions

### Verified codebase and context evidence

- Cite verified files, symbols, contracts, architectural decisions, and existing
  reusable patterns.

### Assumptions and stop conditions

- List non-blocking assumptions and explicit conditions under which
  implementation must stop and escalate rather than improvise.

### Unresolved blockers (include when Readiness is Draft — blocked; retain unresolved blockers for archived plans)

- List missing or contradictory authoritative requirements and which
  execution-readiness conditions remain unsatisfied; retain unresolved blockers
  for archived plans even when `Readiness` is omitted.

## Scope

### In scope

- Concrete concerns, behaviors, contracts, and verification owned by this plan.

### Out of scope

- Adjacent code, responsibilities belonging to other layers or services,
  follow-ups, and environment/infrastructure/configuration changes excluded from
  this plan.

### Preserved behavior

- Existing behaviors, contracts, and error semantics that must remain unchanged.

## Current implementation

Describe the relevant existing architecture, code paths, data contracts,
reusable abstractions, and failure boundary.

## Implementation plan

### 1. <First logical step>

- **Targets:** Existing verified file(s)/symbol(s) and any explicitly marked
  proposed new file(s)/symbol(s).
- **Change:** Required behavior, implementation approach, contracts, and
  reused abstractions.
- **Edge cases and failure behavior:** Relevant boundary/falsy inputs (where
  applicable), error handling, and preserved invariants.
- **Dependencies and verification:** Preceding steps (if any) and how this step
  is verified.

### 2. <Next logical step>

- **Targets:** Exact verified or proposed file(s) and symbol(s).
- **Change:** Required behavior, implementation approach, and contracts.
- **Edge cases and failure behavior:** Relevant boundary conditions and error
  semantics.

## Acceptance criteria

1. WHEN <trigger or condition>, THE SYSTEM SHALL <observable outcome>.
2. WHEN <boundary or failure condition>, THE SYSTEM SHALL <observable outcome>.

## Tests and verification

### New or modified automated tests

- `<test-file-path>`: Simple, deterministic, self-contained behavior tests with
  zero external dependencies covering happy paths, relevant boundary cases, and
  failure cases.

### Automated verification commands

- `<exact focused test command from repository config>`
- `<exact lint / typecheck / schema / build command from repository config>`
