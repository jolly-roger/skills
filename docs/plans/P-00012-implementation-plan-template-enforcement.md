# P-00012 — Implementation Plan Template and Lifecycle Enforcement

> Plan status: Done
> Readiness: Execution-ready
> Created: 2026-12-28
> Updated: 2026-12-28
> Owner: Unassigned
> Implementation: Done

## Context and goal

In downstream workspaces using the `implementation-plan` skill, newly created and updated plans have drifted away from `skills/implementation-plan/templates/plan.md`. Three gaps in the current skill and rule wording allow this drift:

1. **Template precedence ambiguity:** Current rules tell agents to check for a repository-local convention and otherwise fall back to `templates/plan.md`. When a repository has no explicit local template file, agents sometimes infer a "local convention" by copying header shapes from older or sibling plan files (such as legacy `Status:`, `Repository:`, or `Ticket:` keys) instead of using `templates/plan.md`.
2. **Incomplete lifecycle metadata contract:** `templates/plan.md` only documents creation-time values (`Planned` / `Blocked`, `Execution-ready` / `Draft — blocked (do not implement)`, `Not started`). When updating plans through `In progress`, `In review`, `Done`, or `Archived`, agents improvise invalid values (such as `Readiness: Completed`) or embed extra data inside enum fields (such as branch names inside `Implementation:`).
3. **Missing checks during Refine, Review, and finalization:** `plan-lifecycle.md` does not explicitly require checking metadata added or changed during `Refine`, reporting existing drift during `Review`, or updating maintained indexes when a plan status changes. `SKILL.md` also lacks a header-compliance item in its `Completion Checklist`.

The goal of this plan is to close all three gaps inside `agent-toolkit` while keeping the skill and rule fragments strictly project-agnostic.

## Evidence and assumptions

### Verified codebase and context evidence

- `rules/skills/implementation-plan.md` defines the `## Implementation Planning` managed rule fragment installed into target workspaces' `AGENTS.md`.
- The `## Implementation Planning` section of `AGENTS.md` mirrors `rules/skills/implementation-plan.md` verbatim. `tests/test_catalog.py` (`test_load_repository_catalog_and_parity_with_root_agents_md`) compares the full `compose_agents_markdown(...)` output with the decoded text of root `AGENTS.md`.
- `skills/implementation-plan/SKILL.md` defines `Core Rules` (`Template vs. engineering precedence`, lines 33–48) and `Completion Checklist` (lines 69–80).
- `skills/implementation-plan/templates/plan.md` (lines 1–10) defines the fallback plan header with HTML comments covering only `Planned`/`Blocked`, `Execution-ready`/`Draft — blocked (do not implement)`, and `Not started`.
- `skills/implementation-plan/references/template-and-sections.md` (lines 1–57) defines local-template precedence and required/conditional sections, without specifying a full-lifecycle header metadata contract or forbidding copying sibling/legacy plan headers.
- `skills/implementation-plan/references/plan-lifecycle.md` defines `Create`, `Refine`, and `Review`. It mentions index updates only in `Create` and has no explicit schema check for metadata changed during `Refine` or audited during `Review`.
- `tests/test_install.py` (lines 197–246) verifies the exact file set under `skills/implementation-plan/references/` and `skills/implementation-plan/templates/plan.md`, and checks that every relative Markdown link inside `skills/implementation-plan/` resolves to a file within the installed skill tree.
- `docs/plans/README.md` requires using `skills/implementation-plan/templates/plan.md` for new plans and updating both the plan document and `docs/plans/README.md` when plan status changes.

### Assumptions and stop conditions

- **Assumption:** No changes to `rules/catalog.json`, Python tooling under `tools/`, or test files under `tests/` are required because no files are being added to or removed from `skills/implementation-plan/` and `rules/catalog.json` already references `rules/skills/implementation-plan.md`.
- **Stop condition 1:** Stop and escalate if `compose_agents_markdown` output differs from root `AGENTS.md` on any section other than `## Implementation Planning`.
- **Stop condition 2:** Stop and escalate if any test in `python3 -m unittest discover tests` fails due to unexpected constraints on skill content or rule formatting.

## Scope

### In scope

- Clarifying template precedence in `rules/skills/implementation-plan.md`, `AGENTS.md`, `skills/implementation-plan/SKILL.md`, and `skills/implementation-plan/references/template-and-sections.md` so only an explicit repository-owned template or authoring guide overrides `templates/plan.md`, and agents never copy header shapes from older or sibling plans.
- Defining the canonical full-lifecycle header metadata contract (exact field order, allowed enum values, date handling, and optional supplementary fields) in `skills/implementation-plan/references/template-and-sections.md` and reflecting the lifecycle values in `skills/implementation-plan/templates/plan.md`.
- Updating `plan-lifecycle.md` and the `SKILL.md` completion checklist to apply the effective schema to new headers and fields added or changed by a requested edit, report drift in read-only reviews, and keep maintained plan indexes current.
- Updating `docs/plans/P-00012-implementation-plan-template-enforcement.md` and `docs/plans/README.md` status upon implementation completion.

### Out of scope

- Adding any validator script (e.g., under `skills/implementation-plan/scripts/` or `tools/`).
- Modifying any Python code under `tools/` or adding/modifying files under `tests/`.
- Running rollout or update commands against external workspaces (e.g., `tools/cli.py update --workspace ...`), editing any external workspace's `AGENTS.md`, or normalizing plans in external repositories.
- Adding project-specific paths, repository names, or ticket IDs (such as `agent-context/`, `project-context/`, or service names) to any file in `skills/implementation-plan/` or `rules/skills/implementation-plan.md`.
- Migrating existing headers, including renaming untouched fields, relocating their values, backfilling dates, or reformatting historical plans (`P-00001`–`P-00011`).
- Environment, CI/CD, infrastructure, or runtime configuration changes.

### Preserved behavior

- All existing `implementation-plan` rules (planning-only boundary, solution fidelity, persisted blocked readiness, concern-based boundaries, default env/config/infra exclusion, zero manual steps, and simple behavior-focused automated tests) remain intact without weakening.
- The fallback template keeps its new-plan defaults of `Planned`, `Execution-ready`, and `Not started`.
- Refine continues to reassess plan status and readiness when blockers are introduced or resolved, including during a content-only edit.
- Exact byte-for-byte parity between `compose_agents_markdown` for the full catalog and root `AGENTS.md` is preserved.
- The exact set of files under `skills/implementation-plan/references/` and `skills/implementation-plan/templates/` and all internal relative Markdown links remain valid.

## Current implementation

- `rules/skills/implementation-plan.md` instructs agents to check the repository for a local plan template and authoring guide first, without specifying fallback precedence when no explicit local template exists or requiring plan index/README updates on status changes.
- `skills/implementation-plan/SKILL.md` delegates document structure to repository-specific templates or `templates/plan.md`, and its `Completion Checklist` verifies placeholders and readiness persistence but does not audit header field names, order, enum values, date preservation, or index/README updates.
- `skills/implementation-plan/templates/plan.md` lists the 7 standard header keys (`Plan status`, `Readiness`, `Created`, `Updated`, `Owner`, `Primary service`, `Implementation`) with creation-only comments.
- `skills/implementation-plan/references/template-and-sections.md` documents local-template precedence and required/conditional sections, but does not define allowed lifecycle enum values or placement rules for optional metadata fields.
- `skills/implementation-plan/references/plan-lifecycle.md` tells `Refine` to preserve valid metadata and refresh `Updated` for meaningful changes. It leaves schema checks for edited fields and read-only metadata and index audits unspecified.

## Implementation plan

### 1. Clarify template precedence and forbid copying sibling or legacy plans

- **Targets:**
  - `rules/skills/implementation-plan.md` (verified existing)
  - `AGENTS.md` (`## Implementation Planning` section, verified existing)
  - `skills/implementation-plan/SKILL.md` (`Core Rules` → `Template vs. engineering precedence`, verified existing)
  - `skills/implementation-plan/references/template-and-sections.md` (`Precedence between local templates and engineering rules`, verified existing)
- **Change:**
  - Define the **effective schema** consistently across all four targets. An explicit repository-owned template or authoring guide governs the fields and conventions it covers, including explicit omissions. Use `templates/plan.md` for aspects the repository leaves unspecified. Sibling and legacy plans are never schema sources. Apply this precedence in every mode and in the completion checklist. A repository-authorized `Status` key is valid under that repository's schema.
  - In the managed rule, require maintaining any repository plan index or README summary for creating a plan, status changes, or an authorized removal. Use the documented repository labels and update the relevant entries and any maintained summary counts in the same change. For example, this plan's `Done` maps to `Implemented` in its index.
  - Copy the exact updated `## Implementation Planning` section into root `AGENTS.md` so full-catalog composition parity holds byte-for-byte.
- **Edge cases and failure behavior:**
  - Keep all wording strictly project-agnostic (no references to workspace-specific directories or ticket prefixes).
  - Do not alter any other section of `AGENTS.md`.
- **Dependencies and verification:** None preceding. Run the documentation check and catalog parity suite below.

### 2. Define the fallback header and lifecycle rules

- **Targets:**
  - `skills/implementation-plan/references/template-and-sections.md` (verified existing)
  - `skills/implementation-plan/templates/plan.md` (verified existing)
- **Change:**
  - Add a **Header metadata contract** section to `skills/implementation-plan/references/template-and-sections.md` for the fallback schema. Document the standard fields as a Markdown table with one row per field in the order below. For enum fields, put only the comma-separated, backtick-quoted allowed values in the cell immediately after the field name. Put explanations and examples outside that cell.
    - **Standard header block (exact field names and order):**
      1. `Plan status`: `Planned` | `In progress` | `Blocked` | `In review` | `Done` | `Archived`
      2. `Readiness`: `Execution-ready` | `Draft — blocked (do not implement)` — indicates whether the plan can be acted on. Omit this field when `Plan status` is `Archived`.
      3. `Created`: ISO 8601 calendar date (e.g., `2026-12-28`) — set once at creation and never overwritten on subsequent updates.
      4. `Updated`: ISO 8601 calendar date (e.g., `2026-12-28`) — refreshed on meaningful content or status edits.
      5. `Owner`: full name or `Unassigned`.
      6. `Primary service`: backtick-wrapped repository or module name — omit for single-app repositories or when not applicable.
      7. `Implementation`: `Not started` | `In progress` | `Done` | `Not applicable (no code changes required)` — records implementation progress. Use only the enum value and use supplementary fields for branch names, PR links, or prose in new or edited metadata.
    - **Optional / supplementary metadata fields:** Document as a bullet list (not a Markdown table) below the standard-fields table, stating that these fields are always placed *below* the standard block using canonical key names when needed: `Jira` (or `Ticket`), `Index`, `Branch`, `Base branch`, `MR` (or `PR`), `Verification`, `Implementation notes`, `Initiative`, `Note`, and `Related plans:` (with nested `> - ...` bullets).
  - Specify fallback lifecycle invariants. `Planned`, `In progress`, `In review`, and `Done` pair with `Execution-ready`. `Blocked` requires `Draft — blocked (do not implement)` and an `Unresolved blockers` section. `Done` requires `Implementation: Done` or `Implementation: Not applicable (no code changes required)`. Under the fallback, an archived plan omits `Readiness` and retains its recorded implementation progress and any unresolved blockers. An archived plan is ineligible for implementation, including when the repository represents archival using its own schema. Leave other implementation-progress combinations unspecified.
  - Keep the existing fallback defaults. On each enum field line, put the comma-separated, backtick-quoted allowed values, including the default, in the first inline HTML comment using the form `<!-- Allowed: … -->`. Put other guidance in a separate comment, including when to omit `Readiness`. Update the fallback template's `Unresolved blockers` instructions and corresponding conditional-section guidance in the reference to retain unresolved blockers for archived plans even when the fallback omits `Readiness`. Add a Markdown link to `../references/template-and-sections.md` inside an instructional comment on its own line below the header block. Put full date handling, lifecycle combinations, and supplementary-field rules in the linked reference.
- **Edge cases and failure behavior:**
  - Keep `templates/plan.md` clean and concise; preserve the rule that instructional comments are removed when instantiating a plan.
  - Keep all relative Markdown links inside `skills/implementation-plan/` valid and self-contained within the skill tree.
- **Dependencies and verification:** Builds on Step 1. Run the documentation and installed link checks below.

### 3. Enforce header compliance and index updates across Create, Refine, and Review

- **Targets:**
  - `skills/implementation-plan/references/plan-lifecycle.md` (verified existing)
  - `skills/implementation-plan/SKILL.md` (`Completion Checklist`, verified existing)
- **Change:**
  - In `skills/implementation-plan/references/plan-lifecycle.md`:
    - **Create mode:** Validate the full header against the effective schema, including field names, order, allowed values, lifecycle combinations, and dates. Record readiness using the effective schema. Use the repository's status field when it already conveys readiness. Reserve the `Execution-ready` and `Draft — blocked (do not implement)` labels for the fallback readiness field unless the repository itself defines them. If the effective schema explicitly omits a readiness field and provides no equivalent, record whether the plan can proceed in the document body. Update the maintained plan index or README summary when applicable.
    - **Refine mode:** Apply the effective schema only to metadata added or changed by the requested edit, including fields needed for a valid status transition. Preserve untouched metadata. Preserve `Created` and refresh `Updated` on meaningful edits where the effective schema requires it. Missing historical creation dates stay unfilled. Use the same readiness convention as in Create.
    - **Refine status transitions:** Reassess status and readiness when blockers are introduced or resolved, even during a content-only edit. Restore readiness only when no blockers remain. For an explicit status request or a blocker-driven transition, update the status field recognized by the effective schema and synchronize the maintained index or summary in the same change when the status changes, using repository labels. If the transition requires legacy migration, report the conflict, explicitly state whether the plan can proceed, and leave both the status and index entry untouched. Continue independent requested edits. Adding a field required by the transition is in scope when it preserves existing metadata and does not create a competing status.
    - **Review mode:** Audit the entire header against the effective schema and compare it with the maintained index using repository labels. Report existing drift, including date or lifecycle inconsistencies. Review is strictly read-only.
  - In `skills/implementation-plan/SKILL.md` (`Completion Checklist`), apply the checks to the full header in Create and only to added or changed metadata in Refine. Check dates and maintained indexes as applicable. Extend the existing readiness check to recognize archival under the effective schema. Archived plans remain ineligible for implementation and retain unresolved blockers, including when the fallback omits `Readiness`. In Review, check the full header and index and report findings without editing files.
- **Edge cases and failure behavior:**
  - Preserve `Review` mode's strictly read-only boundary (flag header/index drift as findings; never edit files in Review mode).
  - Keep existing checklist items and unrelated lifecycle rules. A content-only edit on a legacy plan may refresh `Updated` where required and can trigger a blocker-driven status transition under the same no-migration rule.
- **Dependencies and verification:** Depends on Step 2. Run the documentation check below.

### 4. Update plan tracking status upon completion

- **Targets:**
  - `docs/plans/P-00012-implementation-plan-template-enforcement.md` (this file)
  - `docs/plans/README.md` (verified existing)
- **Change:**
  - Once Steps 1–3 are implemented and verified, update this plan's header (`Plan status: Done`, `Implementation: Done`, refreshed `Updated` date, preserving `Created: 2026-12-28`) and update the `P-00012` row in `docs/plans/README.md` to `Implemented` (retaining its `2026-12-28` creation date) in the same change.
- **Dependencies and verification:** Depends on Steps 1–3 passing verification. Run the final tracking check below after updating both documents.

## Acceptance criteria

1. WHEN an agent determines the effective schema, THE SYSTEM SHALL apply explicit repository template or guide rules where defined, use the fallback for unspecified rules, and exclude sibling and legacy plans as schema sources. Verify with the precedence checks below.
2. WHEN an agent uses the fallback, THE SYSTEM SHALL provide the exact field order and enum declarations, preserve the existing new-plan defaults, and link to the reference for the complete lifecycle, date, and supplementary-field rules. The reference SHALL require draft readiness and persisted blockers for `Blocked`, omit `Readiness` for `Archived` while retaining blockers and implementation progress, and document the allowed completion values for `Done`. The fallback template SHALL preserve archived blockers, and the completion checklist SHALL treat archived plans as ineligible for implementation under the effective schema. Verify with the template, reference, and checklist checks below.
3. WHEN an agent creates, refines, or reviews a plan, THE SYSTEM SHALL use the effective schema for the full new header and readiness in `Create`, for metadata added or changed by the requested edit in `Refine`, and for a read-only audit of existing metadata and index alignment in `Review`. `Create` SHALL use a repository status field that already conveys readiness and use the fallback labels only for the fallback or when explicitly defined by the repository. WHEN a refinement introduces or resolves a blocker, `Refine` SHALL reassess status and readiness even without an explicit status request, and SHALL restore readiness only when no blockers remain. WHEN a transition requires legacy migration, `Refine` SHALL report the conflict and whether the plan can proceed, preserving the status and index entry. The managed rule SHALL require updating maintained indexes or summaries in the same change as creation, authorized removal, or completed status changes, using repository labels. Verify with the lifecycle and index guidance checks below.
4. WHEN `compose_agents_markdown` composes the full catalog, THE SYSTEM SHALL match root `AGENTS.md` byte-for-byte. Verify with the catalog test and the byte comparison below.
5. WHEN `tests/test_install.py` validates the installed `implementation-plan` skill tree, THE SYSTEM SHALL pass with all expected reference/template files present and all internal relative Markdown links resolving within the skill directory.
6. WHEN the revised skill and rule are shipped, THE SYSTEM SHALL contain project-agnostic instructions. Verify with the workspace-token check below, which checks the known workspace-specific names and ticket formats relevant to this change.
7. WHEN this work is completed, THE SYSTEM SHALL record `Done` in this plan and `Implemented` in its index entry while retaining the original creation date. Verify with the final tracking check below.

## Tests and verification

### New or modified automated tests

- No test or validator files are added. Run the existing suite for composition, packaging, and relative links. Run the inline documentation checks against the resulting Markdown to verify the new instructions directly.

### Automated verification commands

Run `python3 -m unittest discover tests` from the repository root for criteria 4–5. Run the following read-only command after Steps 1–3 for criteria 1–4 and 6. Use the checked phrases in the indicated guidance sections. Line wrapping is allowed.

```sh
python3 -B - <<'PY'
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path("tools").resolve()))
from common.agents_file import compose_agents_markdown
from common.catalog import load_catalog

skill = Path("skills/implementation-plan")
rule_path = Path("rules/skills/implementation-plan.md")
rule = rule_path.read_text(encoding="utf-8")
agents = Path("AGENTS.md").read_text(encoding="utf-8")
entry = (skill / "SKILL.md").read_text(encoding="utf-8")
reference = (skill / "references/template-and-sections.md").read_text(encoding="utf-8")
lifecycle = (skill / "references/plan-lifecycle.md").read_text(encoding="utf-8")
template = (skill / "templates/plan.md").read_text(encoding="utf-8")


def require(label, condition):
    if not condition:
        raise SystemExit(f"Documentation check failed: {label}")


def section(document, heading):
    _, found, content = document.partition(f"\n## {heading}\n")
    require(f"section {heading}", bool(found))
    return content.split("\n## ", 1)[0]


def guidance(label, document, *phrases):
    normalized = " ".join(document.replace("`", "").split()).casefold()
    for phrase in phrases:
        require(f"{label} must cover {phrase!r}", phrase.casefold() in normalized)


def declared_values(label, declaration):
    values = declaration.strip()
    require(f"{label} format", bool(re.fullmatch(r"`[^`]+`(?:,\s*`[^`]+`)*", values)))
    return set(re.findall(r"`([^`]+)`", values))


for label, document in (
    ("managed rule", rule),
    ("root Implementation Planning", section(agents, "Implementation Planning")),
    ("skill core rules", section(entry, "Core Rules")),
    ("template precedence reference", section(reference, "Precedence between local templates and engineering rules")),
):
    guidance(label, document, "explicit repository", "authoring guide", "templates/plan.md", "unspecified", "sibling and legacy plans are never schema sources")

require("managed section appears verbatim in root AGENTS.md", rule.rstrip() in agents)
root = Path.cwd()
catalog = load_catalog(root)
composed = compose_agents_markdown(catalog.skill_ids, catalog.rule_ids, catalog, root)
require("byte-for-byte full catalog parity", composed.encode("utf-8") == (root / "AGENTS.md").read_bytes())
guidance("managed index rule", rule, "creating a plan", "authorized removal", "status changes", "same change", "repository labels")

fields = ["Plan status", "Readiness", "Created", "Updated", "Owner", "Primary service", "Implementation"]
enums = {
    "Plan status": {"Planned", "In progress", "Blocked", "In review", "Done", "Archived"},
    "Readiness": {"Execution-ready", "Draft — blocked (do not implement)"},
    "Implementation": {"Not started", "In progress", "Done", "Not applicable (no code changes required)"},
}
defaults = {"Plan status": "Planned", "Readiness": "Execution-ready", "Implementation": "Not started"}
header = re.findall(r"^> ([^:\n]+): (.*)$", template.split("\n## ", 1)[0], re.M)
require("fallback template field order", [field for field, _ in header] == fields)
contract = section(reference, "Header metadata contract")
rows = re.findall(r"^\|\s*`([^`]+)`\s*\|(.*)$", contract, re.M)
require("reference field order", [field for field, _ in rows] == fields)
for field, allowed in enums.items():
    default, _, comments = dict(header)[field].partition("<!--")
    require(f"template default for {field}", default.strip() == defaults[field])
    declaration = re.fullmatch(r"\s*Allowed:\s*(.*?)\s*", comments.partition("-->")[0])
    require(f"template enum comment for {field}", declaration is not None and "-->" in comments)
    require(f"exact template enum for {field}", declared_values(f"template {field}", declaration[1]) == allowed)
    cell = dict(rows)[field].partition("|")[0]
    require(f"exact reference enum for {field}", declared_values(f"reference {field}", cell) == allowed)
require("template relative link to the full contract", bool(re.search(r"\]\(\.\./references/template-and-sections\.md(?:#[\w-]+)?\)", template)))
guidance("template archived exception", dict(header)["Readiness"], "omit", "Archived")
blockers_heading = re.search(r"^### Unresolved blockers\b", template, re.M)
require("template Unresolved blockers section", blockers_heading is not None)
blockers_section = re.split(r"^#{1,3} ", template[blockers_heading.end():], maxsplit=1, flags=re.M)[0]
guidance("template archived blockers", blockers_section, "retain unresolved blockers for archived plans")
guidance("reference conditional blockers", section(reference, "Required vs. conditional planning information"), "retain unresolved blockers for archived plans")
guidance("reference date and supplementary rules", contract, "Created", "set once", "Updated", "meaningful", "below the standard block")
guidance("reference lifecycle rules", contract,
         "Planned, In progress, In review, and Done pair with Execution-ready",
         "Blocked requires Draft — blocked (do not implement) and an Unresolved blockers section",
         "Done requires Implementation: Done or Implementation: Not applicable (no code changes required)",
         "omits Readiness", "retains its recorded implementation progress and any unresolved blockers",
         "an archived plan is ineligible for implementation")

guidance("Create", section(lifecycle, "1. Create mode"), "full header", "effective schema", "maintained plan index")
guidance("Create readiness convention", section(lifecycle, "1. Create mode"),
         "record readiness using the effective schema", "status field when it already conveys readiness",
         "for the fallback readiness field unless the repository itself defines them",
         "record whether the plan can proceed in the document body")
guidance("Refine", section(lifecycle, "2. Refine mode"), "effective schema", "only to metadata added or changed by the requested edit", "preserve untouched metadata", "preserve Created", "refresh Updated", "status changes")
guidance("Refine blocker-driven transitions", section(lifecycle, "2. Refine mode"),
         "use the same readiness convention as in Create", "reassess status and readiness when blockers are introduced or resolved",
         "even during a content-only edit", "restore readiness only when no blockers remain",
         "synchronize the maintained index or summary in the same change when the status changes")
guidance("Refine status migration boundary", section(lifecycle, "2. Refine mode"),
         "status field recognized by the effective schema", "if the transition requires legacy migration",
         "explicitly state whether the plan can proceed", "leave both the status and index entry untouched",
         "continue independent requested edits")
guidance("Review", section(lifecycle, "3. Review mode"), "effective schema", "entire header", "maintained index", "report existing drift", "strictly read-only")
guidance("completion checklist", section(entry, "Completion Checklist"), "full header in Create", "only to added or changed metadata in Refine", "report findings without editing", "maintained indexes")
guidance("completion checklist archive rule", section(entry, "Completion Checklist"),
         "archived plans remain ineligible for implementation and retain unresolved blockers", "when the fallback omits Readiness")

workspace_tokens = re.compile(r"\b(?:agent-toolkit|agent-context|project-context|P-\d{5}|[A-Z][A-Z0-9]+-\d+)\b")
for path in (rule_path, skill / "SKILL.md", skill / "templates/plan.md",
             skill / "references/template-and-sections.md", skill / "references/plan-lifecycle.md"):
    # The fallback reference already contains the generic ticket example PROJ-123.
    matches = set(workspace_tokens.findall(path.read_text(encoding="utf-8"))) - {"PROJ-123"}
    require(f"workspace-specific tokens in {path}: {sorted(matches)}", not matches)
PY
```

After Step 4, check criterion 7 from the repository root:

```sh
python3 - <<'PY'
from pathlib import Path

plan = Path("docs/plans/P-00012-implementation-plan-template-enforcement.md")
header = plan.read_text(encoding="utf-8").split("\n## ", 1)[0].splitlines()
index = (plan.parent / "README.md").read_text(encoding="utf-8")
expected = {"> Plan status: Done", "> Implementation: Done", "> Created: 2026-12-28"}
rows = [line for line in index.splitlines() if line.startswith("| P-00012 |")]
if not expected <= set(header):
    raise SystemExit("P-00012 completion metadata or creation date is incorrect")
if len(rows) != 1 or f"(./{plan.name}) | Implemented | 2026-12-28 |" not in rows[0]:
    raise SystemExit("P-00012 index entry does not match the completed plan")
PY
```
