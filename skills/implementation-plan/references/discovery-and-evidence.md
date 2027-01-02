# Discovery and evidence

## 1. Collect requirements and project context first

Before inspecting code or drafting steps, gather the authoritative requirement
sources available in the workspace or connected tools:

- **Ticket and discussion (if applicable):** Read the referenced ticket,
  acceptance notes, and relevant comments.
- **Proposed or approved solution:** Identify the exact technical direction
  already agreed upon.
- **Project context:** Inspect relevant documentation, architectural decision
  records (`decisions/`), related plans (`plans/`), and coordinating initiatives
  (`initiatives/`):
  - **When to search:** Run this targeted search in Create mode and when a
    refinement meets the search triggers in
    [Refine mode](plan-lifecycle.md#2-refine-mode).
  - **Where and how to search:** Include existing `plans/`, `decisions/`, and
    `initiatives/` directories and any existing repository-defined planning
    paths. Skip the search if none of those locations exists. Start by
    inspecting any maintained plan index/README and filenames, then run a
    targeted text search across those locations using concrete identifiers from
    the task or codebase (affected file paths, key symbols/endpoints/contracts,
    service/module names, or ticket/initiative IDs). Avoid broad generic keywords
    (such as `error`, `config`, or `service`) that produce noisy matches.
  - **Timing:** Run the search with concrete identifiers already available. If
    codebase investigation is needed to identify the first usable search terms,
    run the search once those terms are available and before drafting a new plan
    or finalizing the refinement.
  - **How to read matches:** Check the status recorded in each matched plan,
    recognizing repository-specific and legacy labels such as `State` and
    `Plan status`. Read high-signal sections (`Context and goal`, `Scope`,
    `Decisions and execution notes`, `Unresolved blockers`) to uncover prior
    rationale, constraints, deferred follow-ups, or overlapping in-flight work.
  - **Historical context only:** Treat prior plans as historical context rather
    than proof of current implementation: always verify current behavior in the
    actual codebase, and never infer template or metadata schemas from sibling
    or legacy plans.
- **Repository rules and companion skills:** Read `AGENTS.md`, then discover,
  read, and apply any relevant language, framework, architectural, or
  engineering skills that govern the target codebase.

## 2. Handle unavailable requirements and incomplete evidence

Authoritative sources may be unavailable (for example, an MCP server is
disabled, a sibling repository is not checked out, a proposed solution lives in
another conversation, or two requirement sources contradict each other):

- **Never substitute silent assumptions for unavailable authoritative
  requirements.**
- **Distinguish blocking gaps from non-blocking uncertainties:**
  - *Blocking gap:* Missing or contradictory information that would force a
    material product, contract, or architectural decision.
  - *Non-blocking uncertainty:* A minor detail that can be safely bounded with
    an explicit assumption and stop condition.
- When a blocking gap exists, report the blocker and request clarification
  rather than presenting the plan as execution-ready. If a draft is written
  anyway, persist its non-executable status (`Blocked` / `Draft — blocked`) and
  the exact unresolved gaps inside the plan document itself so a fresh
  implementing agent cannot mistake it for an executable plan.

## 3. Inspect the real codebase

Ground every architectural claim in the actual repository:

- **Entry points and call graph:** Locate the exact routes, handlers, workers,
  or exported functions that own the behavior.
- **Contracts and schemas:** Inspect request/response shapes, persistence
  models, serialization rules, and caller expectations.
- **Error and failure boundaries:** Verify how inputs are validated and how
  errors are typed, logged, propagated, or retried.
- **Existing reusable implementations:** Before proposing any new helper, type,
  or abstraction, inspect existing types/interfaces, utilities, shared
  libraries, components, error-handling patterns, test fixtures, and similar
  implementations elsewhere in the repository.
- **Actual tooling and commands:** Read `package.json`, `pyproject.toml`,
  `Makefile`, or build scripts to record real test, lint, typecheck, and build
  commands. Never invent commands for tooling the project does not use.

## 4. Distinguish verified facts, proposed additions, and assumptions

Keep these three categories unambiguous in the plan:

- **Verified existing targets and facts:** Cite exact file paths, symbol names,
  and observed behavior confirmed in the repository.
- **Proposed additions:** Explicitly mark any new file, class, function, type,
  or endpoint that does not exist yet as a proposed addition following existing
  repository naming and layout conventions.
- **Assumptions:** Explicitly label any non-blocking unverified external fact
  and note what must hold true. Never present a guess as verified fact.

## 5. Define explicit stop and escalation conditions

Instruct the implementing agent to halt and report back instead of improvising
if:

- A verified file, symbol, or contract in `Current implementation` differs
  materially from the plan.
- Completing a step requires changing code, contracts, or
  environment/configuration settings listed under `Out of scope`.
- Codebase reality contradicts the approved solution or exposes a blocking
  upstream/downstream dependency.
