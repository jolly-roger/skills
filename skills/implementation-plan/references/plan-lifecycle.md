# Plan lifecycle (Create, Refine, Review)

Implementation plans are durable project context documents shared across
planning, review, and fresh-session implementation passes. Handle each lifecycle
mode distinctly.

## 1. Create mode

Triggered by requests such as *"create plan"*, *"file plan"*, *"write plan"*, or
*"draft plan"* when authoring a new plan from a ticket, proposed solution, or
design request:

- Complete full requirements, context, and codebase discovery before writing,
  including a targeted search across existing `plans/`, `decisions/`, and
  `initiatives/` directories (or repository-defined planning paths when
  present) for related context and linking materially relevant plans under the
  effective schema.
- Produce a complete, self-contained plan following the effective schema
  (explicit repository-owned template or authoring guide where defined, with
  `templates/plan.md` for unspecified aspects).
- Validate the full header against the effective schema, including field names,
  order, allowed values, lifecycle combinations, and dates.
- Record readiness using the effective schema. Use the repository's status field
  when it already conveys readiness. Reserve the `Execution-ready` and
  `Draft — blocked (do not implement)` labels for the fallback readiness field
  unless the repository itself defines them. If the effective schema explicitly
  omits a readiness field and provides no equivalent, record whether the plan
  can proceed in the document body.
- Update any maintained plan index or README summary in the same change using
  repository labels when required by repository conventions.

## 2. Refine mode

Triggered by requests such as *"refine plan"*, *"update plan"*, or *"revise
plan"* when updating an existing plan based on review feedback, newly discovered
codebase evidence, or approved design changes:

- **Preserve valid content:** Keep existing valid requirements, approved
  decisions, plan identity, metadata, creation date, and related links intact.
- **Re-check related plans on meaningful clarifications:** Re-run the targeted
  search across existing `plans/`, `decisions/`, `initiatives/`, or
  repository-defined planning paths whenever a refinement introduces new scope,
  targets, contracts, dependencies, or significant product or architectural
  clarifications. Skip minor wording, status-only, and purely local fixes when
  none of those triggers apply. Under the effective schema, preserve valid
  existing links, add newly discovered materially relevant plans, and update or
  remove an existing link only if the refinement makes it obsolete or changes
  the relationship. Cite specific relied-upon decisions or constraints in
  `Evidence and assumptions` or `Dependencies` (or their effective-schema
  equivalents), including when the schema omits related-plan metadata.
- **Edit surgically:** Update only the affected implementation steps, scope
  boundaries, assumptions, acceptance criteria, and verification checks.
- **Reconcile contradictions:** Remove or replace obsolete instructions so the
  plan never contains conflicting directions.
- **Update metadata honestly and scope schema checks:** Apply the effective
  schema only to metadata added or changed by the requested edit, including
  fields needed for a valid status transition. Preserve untouched metadata.
  Preserve `Created` and refresh `Updated` on meaningful content or status
  edits where the effective schema requires it (missing historical creation
  dates stay unfilled). Use the same readiness convention as in Create. Do not
  fabricate dates or silently delete unaffected sections.
- **Handle status changes and blocker-driven transitions:** Reassess status and
  readiness when blockers are introduced or resolved, even during a content-only
  edit. Restore readiness only when no blockers remain. For an explicit status
  request or a blocker-driven transition (including during a content-only edit
  on a legacy plan, which may also refresh `Updated` where required under the
  same no-migration rule), update the status field recognized by the effective
  schema and synchronize the maintained index or summary in the same change
  when the status changes, using repository labels. Adding a field required by
  the transition is in scope when it preserves existing metadata and does not
  create a competing status. If the transition requires legacy migration,
  report the conflict, explicitly state whether the plan can proceed, and leave
  both the status and index entry untouched; continue independent requested
  edits.

## 3. Review mode

Triggered by requests such as *"review plan"*, *"audit plan"*, or *"check plan"*
when evaluating an existing plan for readiness or correctness:

- **Strictly read-only:** Do not modify the plan file or any repository file.
- **Audit header metadata and index alignment:** Audit the entire header against
  the effective schema and compare it with any maintained index or README
  summary using repository labels. Report existing drift, including date or
  lifecycle inconsistencies, without editing files.
- **Classify findings into five severities with explicit action gates:**
  - **blocker:** The plan cannot be safely or correctly implemented as written
    (broken contracts, missing core requirements, contradicted codebase facts,
    scope/concern violations, or manual steps). Must be resolved before
    implementation.
  - **high:** A substantive omission or ambiguity likely to cause rework or
    bugs (for example, an unspecified failure path or unmapped acceptance
    criterion). Should be resolved before implementation.
  - **medium:** A moderate gap or inconsistency worth clarifying if
    straightforward, without blocking safe implementation.
  - **low:** A minor clarity or maintainability improvement; never triggers a
    refinement loop on its own.
  - **nit:** Optional wording or polish; never triggers a refinement loop on
    its own.
- **Strict default vs. opt-in visibility (prompting and output):**
  - **Default:** Evaluate, request (including when prompting any delegated LLM
    or subagent), and display only **blocker**, **high**, and **medium**
    findings. Do not solicit, generate, display, or mention **low** or **nit**
    findings, and omit empty severity headings.
  - **Opt-in (only when directly specified):** Include **low** and/or **nit**
    only for the tier(s) explicitly requested by the user (`low`, `nit`, or
    both / `all severities`), in severity order (`blocker`, `high`, `medium`,
    followed by only the requested opt-in tier(s)), writing `None` under any
    empty included tier without inventing findings.
  - **Coupled solution requirement for opt-in tiers:** Whenever `low` and/or
    `nit` concerns are requested (including in any delegated LLM or subagent
    prompt), explicitly request and display a clearly separated proposed
    solution for every reported `low` or `nit` finding as well.
- **Termination gate (mandatory top-level verdict):** Begin every Review mode
  response with `## Verdict: <VERDICT>` using the following strict precedence:
  1. `DECISION_REQUIRED` — at least one **blocker** or **high** finding is
     tagged `[NEEDS_APPROVAL]` (wins even when `[REFINE]` blockers or highs
     also exist).
  2. `REFINEMENT_REQUIRED` — at least one **blocker** or **high** finding
     exists, and none of them are tagged `[NEEDS_APPROVAL]`.
  3. `READY` — zero **blocker** and zero **high** findings (only `medium`,
     opt-in `low`/`nit`, or none). When `## Verdict: READY` has zero default
     findings (`blocker`/`high`/`medium`), print `## Verdict: READY` followed
     by *"No material misalignments or implementation-readiness issues
     remain."* (in default mode, omit all empty severity headings; in opt-in
     mode, follow it with the included severity headings in order, writing
     `None` under any empty tier).
- **Ground every finding with a uniform, strictly separated structure:** Every
  reported finding across all displayed severities (`blocker`, `high`,
  `medium`, and opt-in `low`/`nit`) must include a unique tier-prefixed ID
  (`B1`, `B2`, ...; `H1`, `H2`, ...; `M1`, `M2`, ...; and opt-in `L1`, `L2`,
  ...; `N1`, `N2`, ...), a routing tag (`[REFINE]` or `[NEEDS_APPROVAL]`), and
  all three parallel sub-bullets in the **initial review response**:
  - **Routing tag:**
    - `[REFINE]` — concrete plan or technical gap that can be applied directly
      in Refine mode.
    - `[NEEDS_APPROVAL]` — blocking ambiguity or solution contradiction that
      requires user decision or approval under **Solution fidelity** before
      refinement. If implementation cannot proceed until the user decides,
      classify the finding as **blocker** or **high** using the existing
      severity definitions.
  - **Location & evidence:** Cite the exact plan section and verified codebase
    evidence, or identify the effective-schema or index mismatch.
  - **Concern:** Explain what is wrong, missing, ambiguous, or out of scope
    and why it matters.
  - **Proposed solution:** Mandatory, clearly separated, actionable resolution
    included in the initial review response—never omitted, never merged into
    `Concern`, and never deferred to a follow-up prompt (such as *"propose
    solutions"*). Keep the review read-only.
    - For `[REFINE]`, name the exact plan section or step to update and the
      concrete change to make.
    - For `[NEEDS_APPROVAL]`, recommend an option grounded in existing
      codebase patterns, state the exact decision or approval needed under
      **Solution fidelity** before refinement, and include brief alternatives
      when trade-offs are material.
    - For opt-in `low` and `nit` findings, keep wording concise while still
      using the exact same tier ID, routing tag, and separate
      `- **Proposed solution:**` sub-bullet.
- **Canonical Review mode output format:**

  ```markdown
  ## Verdict: DECISION_REQUIRED

  ### blocker
  - **B1 `[NEEDS_APPROVAL]`**
    - **Location & evidence:** `Implementation plan -> Step 2` requires removing the public CSV export endpoint, while `Acceptance criteria -> AC 2` requires existing clients to keep exporting CSV. `src/exports.ts:27` still serves that endpoint.
    - **Concern:** Removing the endpoint breaks the explicit compatibility requirement. Keeping it prevents Step 2 from meeting its stated goal. The plan gives no approved precedence or migration window.
    - **Proposed solution:** Keep the existing endpoint during the client migration, following the compatibility requirement. Confirm whether Step 2 should defer removal until migration is complete or AC 2 should explicitly permit an immediate breaking change.

  ### medium
  - **M1 `[REFINE]`**
    - **Location & evidence:** `Tests and verification` (`package.json` defines `test:unit`, not `test`).
    - **Concern:** The verification command references a non-existent script.
    - **Proposed solution:** Replace `npm run test` with `npm run test:unit` in `Tests and verification`.
  ```
- **Report only actionable findings:** Do not invent issues to make a review
  appear thorough.

## Handoffs between agents and human approval

When a plan is handed to a fresh implementing agent or encounters discrepancies
mid-flight:

- Record key trade-offs, plan-revision reasons, and non-obvious repository
  quirks in a concise `Decisions and execution notes` section so subsequent
  agents do not repeat resolved debates or dead ends.
- When implementation uncovers a material flaw in the plan, report the
  discrepancy and stop the affected work. Refine the plan after the required
  change has been approved, then resume implementation against the updated plan.
  Do not treat discovered inconsistencies as authorization to change approved
  requirements or architectural decisions.
