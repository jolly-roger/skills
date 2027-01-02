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
- **Default vs. opt-in visibility:**
  - **Default:** Report only **blocker**, **high**, and **medium** findings,
    omitting **low**, **nit**, and empty headings. If none exist, explicitly
    state that no material misalignments or implementation-readiness issues
    remain.
  - **Opt-in (on explicit request):** When the user asks for `low`, `nit`, or
    `all severities`, include all five headings (`blocker`, `high`, `medium`,
    `low`, `nit`) in order, writing `None` under any empty tier without
    inventing findings.
- **Ground every finding with a required structure:** Every reported finding
  must include all three elements.
  - **Location & evidence:** Cite the exact plan section and verified codebase
    evidence, or identify the effective-schema or index mismatch.
  - **Concern:** Explain what is wrong, missing, ambiguous, or out of scope
    and why it matters.
  - **Proposed solution:** Give a concise, actionable resolution that can be
    applied in Refine mode. Keep the review read-only.
    - For a concrete plan or technical gap, name the exact plan section or
      step to update and the concrete change to make.
    - For a blocking ambiguity or solution contradiction, recommend an option
      grounded in existing codebase patterns. Under **Solution fidelity**,
      state the exact decision or approval needed before refinement. Include
      brief alternatives when the trade-offs are material.
    - For opt-in `low` and `nit` findings, keep each entry to one or two lines
      and include a brief inline proposed adjustment.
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
