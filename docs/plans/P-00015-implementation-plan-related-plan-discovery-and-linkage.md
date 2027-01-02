# P-00015 — Add targeted related-plan search and selective linkage to implementation-plan skill

> Status: Done
> Readiness: Execution-ready
> Created: 2027-01-02
> Updated: 2027-01-02
> Owner: Unassigned
> Implementation: Done
> Related plans:
> - [P-00012](./P-00012-implementation-plan-template-enforcement.md) — defines the header metadata contract, `Related plans:` supplementary field, and local-template precedence
> - [P-00014](./P-00014-implementation-plan-review-proposed-solutions.md) — establishes the Review-mode requirement to propose a solution for every reported finding, which this plan preserves

## Context and goal

The `implementation-plan` skill currently instructs agents to inspect *"related plans (`plans/`), and coordinating initiatives (`initiatives/`)"* during discovery, and lists `Related plans:` as an optional supplementary metadata field, without specifying **how** to search existing plans, **when** to re-run that search during Refine mode, or **when** discovered plans should be linked. In practice, an agent can miss prior architectural decisions, constraints, deferred follow-ups, or overlapping in-flight plans whose filenames or titles do not obviously match—especially when Refine mode introduces new scope, targets, contracts, or significant clarifications.

The approved solution is to update `skills/implementation-plan/` so that:

1. **Create mode** always performs a targeted search across existing `plans/`, `decisions/`, `initiatives/`, or repository-defined planning paths (when present) using concrete identifiers (affected file paths, key symbols/endpoints/contracts, service/module names, or ticket/initiative IDs), inspects high-signal sections and plan `Status`, and treats prior plans as historical context rather than codebase ground truth.
2. **Refine mode** re-runs that targeted search whenever a refinement introduces new scope, targets, contracts, dependencies, or significant product/architectural clarifications (skipping it for minor wording, status-only, or purely local fixes), while preserving valid existing links, adding newly relevant links, and reconciling links made obsolete by the refinement.
3. **Selective linkage** records materially relevant plans under `Related plans:` (using nested `> - <path or link> — <brief relationship>` bullets, or the local template's equivalent) and cites relied-upon decisions or constraints in `Evidence and assumptions` or `Dependencies`, while omitting incidental search matches.

## Evidence and assumptions

### Verified codebase and context evidence

- `skills/implementation-plan/references/discovery-and-evidence.md` (`## 1. Collect requirements and project context first`, lines 12–14) currently states: `- **Project context:** Inspect relevant documentation, architectural decision records (\`decisions/\`), related plans (\`plans/\`), and coordinating initiatives (\`initiatives/\`).` It does not specify searching plan bodies by concrete identifiers, reading high-signal sections, checking `Status`, or treating prior plans as historical context rather than ground truth.
- `skills/implementation-plan/references/template-and-sections.md` (`### Optional / supplementary metadata fields`, lines 51–66) lists `- \`Related plans:\` (with nested \`> - ...\` bullets)` as an optional field placed below the standard header block when needed, without stating selective-linkage criteria or cross-referencing `Evidence and assumptions` / `Dependencies`.
- `skills/implementation-plan/references/template-and-sections.md` (`## Precedence between local templates and engineering rules`, lines 3–25) establishes that explicit repository-owned templates govern metadata, structure, and explicit omissions. Sibling and legacy plans are never schema sources. P-00012 uses the legacy `Plan status` field in its header.
- `skills/implementation-plan/references/plan-lifecycle.md` (`## 1. Create mode`, line 13) requires full requirements, context, and codebase discovery before writing, and (`## 2. Refine mode`, lines 28–59) preserves existing valid links and reconciles contradictions, but neither mode specifies targeted related-plan search or selective linkage updates on meaningful clarifications.
- `skills/implementation-plan/SKILL.md` (`## Workflow` step 2, line 28) says *"Read the referenced ticket (if any), comments, proposed or approved solution, relevant architectural decisions, documentation, and related plans or initiatives"*, and `## Completion Checklist` (line 74) checks codebase verification without mentioning related-plan discovery or linkage.
- `skills/implementation-plan/references/rollout-and-coordination.md` (`## Cross-service work`, lines 5–11) already requires linking the coordinating initiative and related service plans in metadata or `Dependencies` for cross-service changes.
- `skills/implementation-plan/templates/plan.md` (lines 1–11) keeps the fallback header minimal and delegates optional/supplementary metadata fields to `../references/template-and-sections.md#header-metadata-contract`.
- `rules/skills/implementation-plan.md` (lines 1–26) and root `AGENTS.md` contain high-level routing and policy guidance and delegate discovery/linkage details to the `implementation-plan` skill.
- `tests/test_install.py` (lines 197–246) verifies the exact file inventory under `skills/implementation-plan/references/`, the presence of `templates/plan.md`, and that all relative Markdown links inside `skills/implementation-plan/` resolve to files inside the installed skill tree. `python3 -m unittest discover tests` passes all 109 existing tests.
- `.gitignore` ignores `/.agents/skills/` and `raw-skills/`, making `skills/implementation-plan/` the tracked source of truth.
- `docs/plans/README.md` points to `skills/implementation-plan/templates/plan.md` as the repository plan template and requires updating both the plan document and the index table in the same change when a plan status changes.

### Assumptions and stop conditions

- **Assumption:** No changes to `skills/implementation-plan/templates/plan.md`, `skills/implementation-plan/references/rollout-and-coordination.md`, `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, `tools/`, or `tests/` are required because none of them contradict these rules and no files are added or removed.
- **Stop condition 1:** Stop and escalate if `python3 -m unittest discover tests` fails or if any test in `tests/` asserts exact wording from the four target Markdown files in `skills/implementation-plan/`.
- **Stop condition 2:** Stop and escalate if fulfilling this change requires modifying `AGENTS.md`, `rules/skills/implementation-plan.md`, `templates/plan.md`, or historical plans (`P-00001`–`P-00014`).

## Scope

### In scope

- Updating `skills/implementation-plan/references/discovery-and-evidence.md` (`## 1. Collect requirements and project context first`) to define targeted related-plan search over `plans/`, `decisions/`, and `initiatives/`, high-signal reading, status awareness, and context-vs-ground-truth rules.
- Updating `skills/implementation-plan/references/template-and-sections.md` (`### Optional / supplementary metadata fields`) to define selective linkage criteria for `Related plans:`, brief relationship descriptions, citation in `Evidence and assumptions` / `Dependencies`, and local-template precedence.
- Updating `skills/implementation-plan/references/plan-lifecycle.md` (`## 1. Create mode` and `## 2. Refine mode`) to require targeted related-plan search and selective linkage in Create mode and on meaningful clarifications in Refine mode.
- Updating `skills/implementation-plan/SKILL.md` (`## Workflow` step 2 and `## Completion Checklist`) to surface and verify related-plan discovery and selective linkage.
- Updating this plan's completion metadata (`Status: Done`, `Implementation: Done`, refreshed `Updated` date, preserving `Created: 2027-01-02`) and the `P-00015` row in `docs/plans/README.md` (`Planned` → `Implemented`) upon completion.

### Out of scope

- Modifying `skills/implementation-plan/templates/plan.md` (optional fields remain delegated to `references/template-and-sections.md`).
- Modifying `Review` mode or `Handoffs between agents and human approval` in `skills/implementation-plan/references/plan-lifecycle.md`.
- Modifying `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, other reference files under `skills/implementation-plan/references/`, `tools/`, `tests/`, or gitignored `.agents/skills/` and `raw-skills/`.
- Modifying historical plans (`docs/plans/P-00001` through `docs/plans/P-00014`).
- Environment variables, CI/CD, infrastructure, or runtime configuration changes.

### Preserved behavior

- Explicit repository-owned plan templates and authoring guides retain precedence over `templates/plan.md` for metadata, section structure, and explicit omissions. Sibling and legacy plans remain non-schema sources.
- `templates/plan.md` stays minimal with no empty optional metadata fields or headings.
- Refine mode continues to avoid unnecessary repo-wide searches on minor wording, status-only, or purely local fixes, and continues to preserve valid requirements, decisions, metadata, `Created` dates, and related links.
- Review mode remains strictly read-only with its existing severity tiers and proposed-solution rules untouched.
- Exact file inventory under `skills/implementation-plan/`, internal relative Markdown link integrity, and `AGENTS.md` catalog parity remain unchanged.

## Current implementation

- `skills/implementation-plan/references/discovery-and-evidence.md` (lines 12–14) mentions inspecting `decisions/`, `plans/`, and `initiatives/` without specifying search strategy, body inspection, status checks, or context-vs-ground-truth handling.
- `skills/implementation-plan/references/template-and-sections.md` (lines 51–66) lists `Related plans:` (with nested `> - ...` bullets) as an optional supplementary field without specifying when to add or omit links.
- `skills/implementation-plan/references/plan-lifecycle.md` (lines 13, 28–59) requires general discovery in Create mode and preserving valid links in Refine mode, without specifying targeted related-plan search or re-running it on meaningful refinements.
- `skills/implementation-plan/SKILL.md` (lines 28, 74) mentions reading related plans in Workflow step 2 and verifies codebase facts in the Completion Checklist without referencing active search or selective linkage.

## Implementation plan

### 1. Define targeted related-plan search in `skills/implementation-plan/references/discovery-and-evidence.md`

- **Targets:**
  - `skills/implementation-plan/references/discovery-and-evidence.md` (`## 1. Collect requirements and project context first`, lines 12–14, verified existing)
- **Change:** Expand the `Project context` bullet (or add concise nested sub-bullets directly under it) to require:
  - Apply this search in Create mode and when a refinement meets the search triggers in [the lifecycle guidance](../../skills/implementation-plan/references/plan-lifecycle.md#2-refine-mode). In `discovery-and-evidence.md`, use `plan-lifecycle.md#2-refine-mode` as the relative link target.
  - Include existing `plans/`, `decisions/`, and `initiatives/` directories and any existing repository-defined planning paths. Inspect any maintained plan index/README and filenames first, then run a **targeted text search** across the relevant locations using concrete identifiers from the task or codebase (affected file paths, key symbols/endpoints/contracts, service/module names, or ticket/initiative IDs). Avoid broad generic keywords (such as `error`, `config`, or `service`) that produce noisy matches.
  - Run the search with concrete identifiers already available. If codebase investigation is needed to identify the first usable search terms, run the search once those terms are available and before drafting a new plan or finalizing the refinement. Keep requirements discovery in its existing order.
  - For matched plans, check the status recorded in the document, recognizing repository-specific and legacy labels such as `State` and `Plan status`. Read high-signal sections (`Context and goal`, `Scope`, `Decisions and execution notes`, `Unresolved blockers`) to uncover prior rationale, constraints, deferred follow-ups, or overlapping in-flight work.
  - Treat prior plans as historical context rather than proof of current implementation: always verify current behavior against the actual codebase, and never infer template or metadata schemas from sibling or legacy plans.
- **Edge cases and failure behavior:**
  - When the lifecycle rules call for targeted search, skip that search if none of the listed locations exists. A repository-defined planning path is sufficient even if the conventional directories are absent. Omit placeholder links when there are no materially relevant plans to cite.
  - Keep guidance concise and project-agnostic (no repository-specific paths hardcoded as mandatory).
  - Preserve Sections 2–5 verbatim.
- **Dependencies and verification:** Before editing the skill files, capture the verified starting commit with `plan_skill_base=$(git rev-parse HEAD)` for the preserved-section comparison below. Verified after Step 4 by the automated content assertions and `python3 -m unittest discover tests`.

### 2. Define selective linkage rules in `skills/implementation-plan/references/template-and-sections.md`

- **Targets:**
  - `skills/implementation-plan/references/template-and-sections.md` (`### Optional / supplementary metadata fields`, lines 51–66, verified existing)
- **Change:** Directly below the optional/supplementary metadata bullet list, add a concise selective-linkage rule covering:
  - Populate `Related plans:` using nested `> - <path or link> — <brief relationship>` bullets (or the local template's equivalent field/section when an explicit repository-owned template defines one) whenever discovery finds plans that **materially affect** the current plan—specifically: a shared initiative, contract, dependency, or rollout order; an architectural decision, constraint, or "why" the plan relies on; or a prerequisite, follow-up, overlapping in-flight plan, or superseded plan.
  - Honor an explicit omission of related-plan metadata or a related-plan section in the effective schema. Use the fallback `Related plans:` field when the repository leaves the convention unspecified.
  - Omit incidental search matches that merely mention the same file or keyword without materially affecting the plan.
  - When the plan relies on a specific decision or constraint from a related plan, cite it in `Evidence and assumptions` (or `Dependencies` when it imposes an ordering or contract dependency), using the corresponding section under the effective schema. Apply this citation rule even when the schema explicitly omits a related-plan field or section.
- **Edge cases and failure behavior:**
  - Keep the existing optional-fields bullet list intact (do not convert it to a table, preserving P-00012's contract).
  - Keep scope caveats out of metadata (consistent with `references/scope-and-boundaries.md`).
  - Ensure all relative Markdown links remain valid inside `skills/implementation-plan/`.
- **Dependencies and verification:** Aligns with Step 1 terminology. Verified after Step 4 by the automated content assertions and `python3 -m unittest discover tests`.

### 3. Add Create and Refine mode search/linkage rules in `skills/implementation-plan/references/plan-lifecycle.md`

- **Targets:**
  - `skills/implementation-plan/references/plan-lifecycle.md` (`## 1. Create mode`, line 13, and `## 2. Refine mode`, lines 28–59, verified existing)
- **Change:**
  - In **Create mode** (line 13): Extend the discovery bullet to state that discovery includes running a targeted search across existing `plans/`, `decisions/`, `initiatives/`, or repository-defined planning paths (when present) for related context and linking materially relevant plans under the effective schema.
  - In **Refine mode**: Add a concise bullet (after `Preserve valid content` or `Edit surgically`) for **Re-check related plans on meaningful clarifications**:
    - Re-run the targeted search across existing `plans/`, `decisions/`, `initiatives/`, or repository-defined planning paths whenever a refinement introduces new scope, targets, contracts, dependencies, or significant product or architectural clarifications. Skip minor wording, status-only, and purely local fixes when none of those triggers apply.
    - Under the effective schema, preserve valid existing links, add newly discovered materially relevant plans, and update or remove an existing link only if the refinement makes it obsolete or changes the relationship. Cite specific relied-upon decisions or constraints in `Evidence and assumptions` or `Dependencies` (or their effective-schema equivalents), including when the schema omits related-plan metadata.
- **Edge cases and failure behavior:**
  - Do not weaken Refine mode's surgical-edit discipline or metadata-preservation rules (`Created` preserved, untouched metadata left alone).
  - Leave `## 3. Review mode` and `## Handoffs between agents and human approval` untouched.
- **Dependencies and verification:** Builds on Steps 1–2 so Create and Refine modes reference the same search and selective-linkage concepts. Verified after Step 4 by the automated content assertions and `python3 -m unittest discover tests`.

### 4. Surface and verify related-plan search and linkage in `skills/implementation-plan/SKILL.md`

- **Targets:**
  - `skills/implementation-plan/SKILL.md` (`## Workflow` step 2, line 28, and `## Completion Checklist`, line 74, verified existing)
- **Change:**
  - In **Workflow step 2** (line 28): Retain the general instruction to read relevant plans and initiatives already identified in the task or its references. This instruction also applies in Review and in refinements that do not trigger a search. Separately, require actively searching for existing plans, architectural decisions, and initiatives in Create mode and in Refine mode when the lifecycle triggers apply and at least one conventional or repository-defined planning location exists. Use available identifiers and refer to `references/discovery-and-evidence.md` for timing when the first usable search terms come from codebase investigation. Link to `references/plan-lifecycle.md` for the triggers and instruct linking materially relevant plans under the effective schema.
  - In **Completion Checklist** (line 74): Extend the codebase-verification bullet to verify that targeted search ran and materially relevant plans were linked under the effective schema in Create mode and in Refine mode when the lifecycle triggers apply, provided that at least one conventional or repository-defined planning location exists. Mark the search check as inapplicable when no planning location exists.
- **Edge cases and failure behavior:**
  - Keep `SKILL.md` concise and high-level; do not duplicate the full search or linkage criteria from `references/discovery-and-evidence.md` or `references/template-and-sections.md`.
  - Preserve all other workflow steps, core rules, reference routing links, and checklist items verbatim.
- **Dependencies and verification:** Builds on Steps 1–3. Verified by the automated content assertions and `python3 -m unittest discover tests`.

### 5. Record plan completion in `P-00015` and `docs/plans/README.md`

- **Targets:**
  - `docs/plans/P-00015-implementation-plan-related-plan-discovery-and-linkage.md` (verified existing once created)
  - `docs/plans/README.md` (verified existing)
- **Change:**
  - Once Steps 1–4 are implemented and verified, capture the completion date with `plan_implementation_date=$(date +%F)`. Update this plan's header to `> Status: Done` and `> Implementation: Done`, preserve `> Readiness: Execution-ready`, `> Created: 2027-01-02`, and `> Related plans:`, and set `> Updated:` to the captured date.
  - Update the `P-00015` row in `docs/plans/README.md` from `Planned` to `Implemented` (retaining `2027-01-02`) in the same change.
- **Edge cases and failure behavior:**
  - Do not alter any other row in `docs/plans/README.md` or any historical plan (`P-00001`–`P-00014`).
- **Dependencies and verification:** Runs after Steps 1–4 pass verification. Verified by the completion-metadata check below.

## Acceptance criteria

1. WHEN `skills/implementation-plan/references/discovery-and-evidence.md` (`## 1. Collect requirements and project context first`) is inspected, THE SYSTEM SHALL limit the search to Create and refinements covered by the lifecycle triggers. It SHALL instruct checking plan indexes and filenames and running a targeted text search over existing `plans/`, `decisions/`, and `initiatives/` directories and any existing repository-defined planning paths using concrete identifiers while avoiding broad generic terms. When the first usable search terms require codebase investigation, it SHALL instruct running the search once those terms are available and before drafting a new plan or finalizing the refinement. When the lifecycle calls for the search, it SHALL skip that search if none of the applicable locations exists. It SHALL instruct reading high-signal sections and the status recorded in the matched document, including local and legacy status labels, treating prior plans as historical context, verifying current behavior in the codebase, and preserving the effective schema.
2. WHEN `skills/implementation-plan/references/template-and-sections.md` (`### Optional / supplementary metadata fields`) is inspected, THE SYSTEM SHALL define selective linkage for materially relevant plans under the effective schema, use nested `> - <path or link> — <brief relationship>` bullets for the fallback `Related plans:` field, honor explicit local omissions, and exclude incidental matches. It SHALL require citing specific relied-upon decisions or constraints in `Evidence and assumptions` or `Dependencies` or their equivalents, including when the schema omits related-plan metadata.
3. WHEN `skills/implementation-plan/references/plan-lifecycle.md` is inspected, THE SYSTEM SHALL require targeted search and selective linkage in Create mode. It SHALL require rerunning the search in Refine mode for new scope, targets, contracts, dependencies, or significant product or architectural clarifications, and skip minor wording, status-only, and purely local fixes when none of those triggers apply. It SHALL preserve valid links, add newly relevant links, update or remove obsolete links under the effective schema, and require citing specific relied-upon decisions or constraints in `Evidence and assumptions` or `Dependencies` (or their effective-schema equivalents). Review mode and the handoff guidance SHALL match their pre-edit versions.
4. WHEN `skills/implementation-plan/SKILL.md` is inspected, `## Workflow` step 2 SHALL retain the instruction to read relevant plans and initiatives already identified in the task or its references, including during Review and refinements that do not trigger a search. It SHALL separately require actively searching existing plans, decisions, and initiatives in Create and when the Refine lifecycle triggers apply, provided that at least one conventional or repository-defined planning location exists. It SHALL preserve Step 1's search timing. The relevant `## Completion Checklist` item SHALL verify the search under the same conditions and selective linkage under the effective schema. The search check SHALL be inapplicable if no planning location exists. A repository-defined planning location alone SHALL satisfy the location condition.
5. WHEN the repository test suite (`python3 -m unittest discover tests`) runs, THE SYSTEM SHALL pass all existing installer, skill file inventory, internal relative Markdown link, and `AGENTS.md` catalog parity tests with no regressions.
6. WHEN implementation of this plan is complete, THE SYSTEM SHALL record `> Status: Done`, `> Readiness: Execution-ready`, `> Implementation: Done`, `> Created: 2027-01-02`, and the implementation date in `Updated` in `docs/plans/P-00015-implementation-plan-related-plan-discovery-and-linkage.md`, and the `P-00015` row in `docs/plans/README.md` SHALL record `Implemented` with creation date `2027-01-02`.

## Tests and verification

### New or modified automated tests

- No new test files are required. Existing suites in `tests/test_install.py` and `tests/test_catalog.py` already verify the `implementation-plan` skill file inventory, internal relative Markdown link integrity, and `AGENTS.md` catalog parity. Content requirements are verified with deterministic automated assertions below.

### Automated verification commands

- Verify repository test suite (maps to AC 5):
  ```sh
  python3 -m unittest discover tests
  ```
- Verify targeted search, selective linkage, Create/Refine lifecycle rules, and SKILL.md alignment (maps to AC 1, AC 2, AC 3, AC 4):
  ```sh
  python3 - "${plan_skill_base:?Capture the starting commit in Step 1}" <<'PY'
  import re
  from pathlib import Path
  from subprocess import check_output
  from sys import argv

  root = Path("skills/implementation-plan")
  discovery = (root / "references/discovery-and-evidence.md").read_text(encoding="utf-8")
  template_ref = (root / "references/template-and-sections.md").read_text(encoding="utf-8")
  lifecycle = (root / "references/plan-lifecycle.md").read_text(encoding="utf-8")
  skill = (root / "SKILL.md").read_text(encoding="utf-8")

  def normalize(text):
      return " ".join(text.replace("`", "").replace("*", "").casefold().split())

  def require(section, text, *checks):
      normalized = normalize(text)
      for check in checks:
          options = (check,) if isinstance(check, str) else check
          assert any(opt.casefold() in normalized for opt in options), (
              f"{section} is missing guidance matching any of {options!r}"
          )

  def require_clause(description, text, *patterns):
      clauses = re.split(r"[.!?](?:\s|$)", normalize(text))
      assert any(all(re.search(pattern, clause) for pattern in patterns) for clause in clauses), (
          f"Missing {description}"
      )

  # AC 1: discovery-and-evidence.md
  project_context = discovery.split("- **Project context:**", 1)[1].split("\n- ", 1)[0]
  require("Project context", project_context,
          "create", ("refine", "refinement"), "plan-lifecycle.md#2-refine-mode", "index", "filenames",
          "targeted", "plans/", "decisions/", "initiatives/",
          ("when present", "when the workspace contains", "existing"),
          ("repository-defined planning path", "repository-defined documentation path"),
          "concrete identifiers", "generic", "status", "state", "plan status",
          "context and goal", "scope", "decisions and execution notes", "unresolved blockers",
          "historical context", "verify", "sibling or legacy plans")
  require_clause("the no-location exception for targeted search", project_context,
                 r"\bskip\b.*\bsearch\b",
                 r"\b(?:none of .*(?:locations|paths) exist|no .*(?:locations|paths) exist|neither .* nor .* exist)")
  project_context_items = re.split(r"\n[ \t]+- ", project_context)
  first_identifier_case = re.compile(r"(?=.*\bcodebase\b)(?=.*\bfirst\b.*\b(?:search terms|identifiers)\b)")
  timing_guidance = next((item for item in project_context_items if first_identifier_case.match(normalize(item))), "")
  require_clause("using the first usable identifiers from codebase investigation", timing_guidance,
                 r"\bfirst\b.*\b(?:search terms|identifiers)\b", r"\bcodebase\b", r"\bsearch\b")
  require_clause("completing that search before drafting or finalizing", timing_guidance,
                 r"\bsearch\b", r"\bbefore\b.*\bdraft\w*\b.*\bfinaliz\w*\b")
  original_discovery = check_output(
      ["git", "show", f"{argv[1]}:{root / 'references/discovery-and-evidence.md'}"], encoding="utf-8"
  )
  section_2 = "\n## 2. "
  assert discovery.split(section_2, 1)[1] == original_discovery.split(section_2, 1)[1], (
      "discovery-and-evidence.md Sections 2-5 must match the starting version"
  )

  # AC 2: template-and-sections.md
  opt_section = template_ref.split("### Optional / supplementary metadata fields", 1)[1].split("## Fallback title", 1)[0]
  require("Optional metadata", opt_section,
          "related plans:", "> -", "brief relationship", "materially", "incidental",
          ("explicit omission", "explicitly omits"), "fallback")
  citation_patterns = (
      r"\b(?:cite|document|record|reference)\b",
      r"\b(?:relied[- ]upon|rel(?:y|ies) on)\b",
      r"\bdecisions? or constraints?\b",
      r"\bevidence and assumptions\b",
      r"\bdependencies\b",
  )
  require_clause("a citation requirement in optional metadata guidance", opt_section, *citation_patterns)

  # AC 3: plan-lifecycle.md
  create_s = lifecycle.split("## 1. Create mode", 1)[1].split("## 2. Refine mode", 1)[0]
  refine_s = lifecycle.split("## 2. Refine mode", 1)[1].split("## 3. Review mode", 1)[0]
  require("Create discovery", create_s.split("- Complete full requirements", 1)[1].split("\n- ", 1)[0],
          "targeted", "plans/", "decisions/", "initiatives/",
          ("when present", "when the workspace contains"),
          "link", "materially relevant", "effective schema")
  refine_rule = refine_s.split("- **Re-check related plans on meaningful clarifications", 1)[1].split("\n- ", 1)[0]
  require("Refine search and linkage", refine_rule,
          ("re-run", "rerun"), "targeted", "plans/", "decisions/", "initiatives/",
          "scope", "targets", "contracts", "dependencies", "clarifications",
          "preserve", "add", "materially relevant", ("update or remove", "remove"),
          "obsolete", "effective schema")
  require_clause("a conditional Refine exception", refine_rule,
                 r"\bskip\b", r"\bminor wording\b", r"\bstatus-only\b", r"\blocal fixes\b",
                 r"\b(?:(?:when|if) (?:none of \w+ (?:search )?triggers apply|no (?:search )?triggers? appl(?:y|ies))"
                 r"|unless (?:a|any) (?:search )?trigger applies)\b")
  require_clause("a citation requirement in Refine guidance", refine_rule, *citation_patterns)
  original = check_output(
      ["git", "show", f"{argv[1]}:{root / 'references/plan-lifecycle.md'}"], encoding="utf-8"
  )
  review_heading = "\n## 3. Review mode\n"
  assert lifecycle.split(review_heading, 1)[1] == original.split(review_heading, 1)[1], (
      "Review mode and handoff guidance must match the starting version"
  )

  # AC 4: SKILL.md
  workflow_s = skill.split("## Workflow", 1)[1].split("## Core Rules", 1)[0]
  workflow_step = workflow_s.split("\n2. ", 1)[1].split("\n3. ", 1)[0]
  checklist_s = skill.split("## Completion Checklist", 1)[1]
  checklist_item = checklist_s.split("- [ ] Existing files, symbols,", 1)[1].split("\n- [ ] ", 1)[0]
  require_clause("general reading guidance for already-identified plans and initiatives", workflow_step,
                 r"\bread\b", r"\brelevant\b", r"\bplans\b", r"\binitiatives\b",
                 r"\b(?:already identified|already referenced|explicitly linked|explicitly referenced)\b",
                 r"^(?!.*\b(?:create|refine|review|triggers)\b)")
  require("Workflow step 2", workflow_step,
          "search", "plans", "decisions", "initiatives", "create", "refine",
          "triggers", "plan-lifecycle.md", "link", "materially relevant", "effective schema",
          "discovery-and-evidence.md", "codebase", ("search terms", "identifiers"))
  require("Codebase verification checklist item", checklist_item,
          ("discovery", "searched", "search ran"), "create", "refine", "triggers",
          "materially relevant", "linked", "effective schema")
  for label, text in (("Workflow step 2", workflow_step), ("Completion Checklist", checklist_item)):
      require_clause(f"the search location condition in {label}", text,
                     r"\b(?:when|if|provided)\b", r"\bsearch\w*\b",
                     r"\bcreate\b", r"\brefine\b", r"\btriggers\b",
                     r"\b(?:at least one|any|a) conventional or repository-defined\b",
                     r"\b(?:locations?|paths?) exist")
  require_clause("the checklist exception when no planning location exists", checklist_item,
                 r"\b(?:inapplicable|not applicable|skip)\b",
                 r"\b(?:no planning (?:locations?|paths?) exist|none of .* (?:locations|paths) exist)")

  print("OK: All implementation-plan skill updates verified")
  PY
  ```
- Verify completion metadata and index alignment after Step 5 (maps to AC 6):
  ```sh
  python3 - "${plan_implementation_date:?Capture the completion date in Step 5}" <<'PY'
  from pathlib import Path
  from sys import argv

  plan = Path("docs/plans/P-00015-implementation-plan-related-plan-discovery-and-linkage.md").read_text(encoding="utf-8")
  readme = Path("docs/plans/README.md").read_text(encoding="utf-8")
  header = plan.split("\n## Context and goal\n", 1)[0].splitlines()
  for field in ("> Status: Done", "> Readiness: Execution-ready", "> Created: 2027-01-02", "> Implementation: Done"):
      assert field in header, f"Missing completion metadata: {field}"
  updated = [line for line in header if line.startswith("> Updated:")]
  assert updated == [f"> Updated: {argv[1]}"], "Updated must match the captured completion date"
  assert "| P-00015 | [Add targeted related-plan search and selective linkage to implementation-plan skill](./P-00015-implementation-plan-related-plan-discovery-and-linkage.md) | Implemented | 2027-01-02 |" in readme.splitlines()
  print("OK: Plan completion metadata and index verified")
  PY
  ```
