# P-00016 — Tighten implementation-plan Review mode contract with strict opt-in severities, verdicts, routing tags, and separate proposed solutions

> Status: Done
> Readiness: Execution-ready
> Created: 2027-01-02
> Updated: 2027-01-02
> Owner: Unassigned
> Implementation: Done
> Related plans:
> - [P-00014](./P-00014-implementation-plan-review-proposed-solutions.md) — direct predecessor that introduced the three-part finding structure and proposed-solution rule in Review mode; this plan tightens its opt-in severity gate, removes its `low`/`nit` inline-compression exception, and adds verdicts, tier IDs, and routing tags.

## Context and goal

Despite the Review mode updates in [P-00014](./P-00014-implementation-plan-review-proposed-solutions.md), three recurring failures remain when agents (especially Codex) audit implementation plans:

1. `low` and `nit` concerns are sometimes requested or displayed even when the user did not ask for them, because [SKILL.md](../../skills/implementation-plan/SKILL.md) omits the default severity visibility gate and [plan-lifecycle.md](../../skills/implementation-plan/references/plan-lifecycle.md) only instructs omitting them from output rather than prohibiting soliciting, generating, or displaying them unless directly specified.
2. Agents omit proposed solutions in the initial review response—requiring a separate `"propose solutions"` follow-up prompt—because neither file requires a mandatory, visually separate `Proposed solution:` sub-bullet in the initial response or provides a concrete output template.
3. Solutions for opt-in `low` and `nit` findings are dropped or merged into the concern because [plan-lifecycle.md](../../skills/implementation-plan/references/plan-lifecycle.md) currently carves out an inline-compression exception (*"keep each entry to one or two lines and include a brief inline proposed adjustment"*).

In addition, Review mode lacks a deterministic top-level termination verdict and unambiguous finding identifiers/routing tags for downstream Refine mode handoffs.

The approved solution updates [skills/implementation-plan/references/plan-lifecycle.md](../../skills/implementation-plan/references/plan-lifecycle.md) and [skills/implementation-plan/SKILL.md](../../skills/implementation-plan/SKILL.md) to enforce:

- A strict opt-in gate so `low` and `nit` concerns are evaluated, requested (including from delegated LLMs/subagents), and displayed **only** when directly specified by the user—and whenever requested, proposed solutions for them are also requested and displayed.
- A mandatory top-level termination verdict (`## Verdict: DECISION_REQUIRED`, `## Verdict: REFINEMENT_REQUIRED`, or `## Verdict: READY`) with deterministic precedence and explicit zero-finding `READY` output.
- A uniform per-finding structure across all displayed severities using tier-prefixed IDs (`B1`/`H1`/`M1` and opt-in `L1`/`N1`), binary routing tags (`[REFINE]` vs. `[NEEDS_APPROVAL]`), and three parallel sub-bullets (`Location & evidence`, `Concern`, `Proposed solution`) so solutions are always shown clearly and separately in the initial review response.

## Evidence and assumptions

### Verified codebase and context evidence

- `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`, lines 76–126) defines strictly read-only auditing, header/index alignment checks, five severity tiers (`blocker`, `high`, `medium`, `low`, `nit`), default vs. opt-in visibility (lines 100–108), and a three-part finding structure (lines 109–124). Lines 105–108 currently show all five headings whenever `low` or `nit` is requested, and lines 123–124 exempt opt-in `low`/`nit` findings from the full structure by asking for *"one or two lines and ... a brief inline proposed adjustment"*.
- `skills/implementation-plan/SKILL.md` references Review mode in `## Modes` (line 23), `## Workflow` step 8 (line 34), `## Reference Routing` (line 62), and `## Completion Checklist` (lines 71 and 75). None of those entries state the default `low`/`nit` exclusion rule, the top-level verdict, the tier IDs/routing tags, or the requirement that `Proposed solution:` appear clearly and separately in the initial review response.
- [P-00014](./P-00014-implementation-plan-review-proposed-solutions.md) established the prior Review mode proposed-solution rule and verified that `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, `templates/plan.md`, `tools/`, and `tests/` do not assert exact wording inside `SKILL.md` or `plan-lifecycle.md`.
- [D-00008](../decisions/D-00008-review-skill-inline-comment-output.md) governs code-review output in `skills/review/` and `skills/review-diff/` and explicitly prohibits severity or category prefixes inside ready-to-paste PR comments; Review mode verdicts and routing tags are therefore scoped strictly to `skills/implementation-plan/` and excluded from code-review skills.
- `tests/test_install.py` (lines 197–246) verifies the exact file inventory under `skills/implementation-plan/references/`, the presence of `templates/plan.md`, and that all relative Markdown links inside `skills/implementation-plan/` resolve within the installed skill tree. The full suite (`python3 -m unittest discover tests`) currently passes all 109 tests.
- `.gitignore` ignores `/.agents/skills/` and `raw-skills/`, making `skills/implementation-plan/` the tracked source of truth.
- `docs/plans/README.md` designates `skills/implementation-plan/templates/plan.md` as the repository plan template and requires updating both the plan document and the index table in the same change when a plan status changes.

### Assumptions and stop conditions

- **Assumption:** No changes to `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, `skills/implementation-plan/templates/plan.md`, `skills/review/`, `skills/review-diff/`, `tools/`, or `tests/` are required because none of them constrain `implementation-plan` Review mode formatting and no files are added or removed.
- **Stop condition 1:** Stop and escalate if `python3 -m unittest discover tests` fails or if a test in that existing repository suite asserts exact wording from `skills/implementation-plan/SKILL.md` or `skills/implementation-plan/references/plan-lifecycle.md`.
- **Stop condition 2:** Stop and escalate if fulfilling this change requires modifying `skills/review/`, `skills/review-diff/`, `AGENTS.md`, `rules/skills/implementation-plan.md`, or historical plans (`P-00001`–`P-00015`).

## Scope

### In scope

- Updating `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`) to enforce:
  - strict opt-in solicitation and display of `low` and `nit` findings (only the explicitly requested tier(s), with proposed solutions always requested and displayed alongside them),
  - a mandatory top-level termination verdict (`DECISION_REQUIRED`, `REFINEMENT_REQUIRED`, or `READY`) with deterministic precedence and explicit zero-finding `READY` output,
  - tier-prefixed finding IDs (`B1`/`H1`/`M1` and opt-in `L1`/`N1`), binary routing tags (`[REFINE]` vs. `[NEEDS_APPROVAL]`), and a uniform three-sub-bullet layout with a mandatory, separate `Proposed solution:` in the initial review response across all displayed severities (removing the `low`/`nit` inline-compression exception),
  - a concise canonical Markdown example of the Review mode output format.
- Updating `skills/implementation-plan/SKILL.md` (`## Modes`, `## Workflow` step 8, and `## Completion Checklist`) to surface and verify the default severity gate, top-level verdict, tier IDs, routing tags, and mandatory separate `Proposed solution:` requirement in the initial response.
- Updating this plan's completion metadata (`Status: Done`, `Implementation: Done`, refreshed `Updated` date, preserving `Created: 2027-01-02`) and the `P-00016` row in `docs/plans/README.md` (`Planned` → `Implemented`) upon completion.

### Out of scope

- Modifying `Create` mode, `Refine` mode, or `Handoffs between agents and human approval` in `skills/implementation-plan/references/plan-lifecycle.md`.
- Adopting Conventional Comments syntax (`label (decorations): subject`) or code-vs-plan tags (`EXECUTION_BUG` / `PLAN_FLAW`).
- Modifying `skills/review/SKILL.md`, `skills/review-diff/SKILL.md`, `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, `skills/implementation-plan/templates/plan.md`, other reference files under `skills/implementation-plan/references/`, `tools/`, `tests/`, or gitignored `.agents/skills/` and `raw-skills/`.
- Manual or live LLM/Codex smoke tests (excluded by the repository's automated-only verification policy).
- Modifying historical plans (`docs/plans/P-00001` through `docs/plans/P-00015`).
- Environment variables, CI/CD, infrastructure, or runtime configuration changes.

### Preserved behavior

- Review mode remains strictly read-only and never edits the plan or any repository file.
- Header metadata and maintained index alignment audits remain required in Review mode.
- The five severity definitions (`blocker`, `high`, `medium`, `low`, `nit`) and the prohibition against inventing filler findings remain unchanged.
- **Solution fidelity** and **Unavailable requirements** remain intact: Review mode tags blocking ambiguities or solution contradictions as `[NEEDS_APPROVAL]` and proposes a grounded recommendation with the exact decision needed rather than silently redesigning approved solutions.
- Exact file set under `skills/implementation-plan/`, valid internal relative Markdown links, and `compose_agents_markdown` parity with root `AGENTS.md` remain unchanged.

## Current implementation

- `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`, lines 76–126) defines read-only auditing, header/index alignment checks, five severity tiers, default vs. opt-in visibility (lines 100–108), and a three-part finding structure (lines 109–124) with an inline-compression exception for `low`/`nit` (lines 123–124). It does not define a top-level verdict, tier-prefixed finding IDs, `[REFINE]`/`[NEEDS_APPROVAL]` routing tags, a prohibition on prompting LLMs/subagents for unrequested `low`/`nit` concerns, or a canonical output example.
- `skills/implementation-plan/SKILL.md` mentions Review mode in `## Modes` (line 23), `## Workflow` step 8 (line 34), and `## Completion Checklist` (line 71), stating only that Review mode includes a proposed solution for every reported finding without surfacing the default `low`/`nit` exclusion, verdict, routing tags, tier IDs, or mandatory separate initial-response solution format.

## Implementation plan

### 1. Update Review mode contract in `skills/implementation-plan/references/plan-lifecycle.md`

- **Targets:**
  - `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`, lines 100–124, verified existing)
- **Change:** Replace the `Default vs. opt-in visibility` and `Ground every finding with a required structure` bullets (lines 100–124) with the exact Markdown below while preserving the surrounding Review mode rules (`Strictly read-only`, `Audit header metadata and index alignment`, `Classify findings into five severities with explicit action gates`, and `Report only actionable findings`):

  ````markdown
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
  ````
- **Edge cases and failure behavior:**
  - Ensure no leftover wording permits inline-compressed `low`/`nit` entries or forces both `low` and `nit` headings when only one was requested.
  - Ensure `Create` mode, `Refine` mode, and `Handoffs between agents and human approval` remain byte-for-byte identical to the baseline commit.
  - Ensure no relative Markdown links are added or broken.
- **Dependencies and verification:** Before editing either skill file, capture the baseline commit with `plan_skill_baseline=$(git rev-parse HEAD)`. Verified after Step 2 by the automated diff/invariant check and `python3 -m unittest discover tests`.

### 2. Surface the Review mode contract in `skills/implementation-plan/SKILL.md`

- **Targets:**
  - `skills/implementation-plan/SKILL.md` (`## Modes` line 23, `## Workflow` step 8 line 34, and `## Completion Checklist` line 71, verified existing)
- **Change:** Update only those three Review mode entries as follows (preserving every other line in `SKILL.md` verbatim):
  - Replace line 23 (`- **Review** ...`) with:
    ```markdown
    - **Review** (*"review plan"*, *"audit plan"*, *"check plan"*): Audit an existing plan strictly read-only for ambiguities, missing requirements, scope or concern violations, and incorrect assumptions without modifying files. Request and report only `blocker`, `high`, and `medium` findings by default (never `low` or `nit` unless directly specified); begin with a top-level `## Verdict:` (`DECISION_REQUIRED`, `REFINEMENT_REQUIRED`, or `READY`), assign tier-prefixed IDs (`B1`/`H1`/`M1`, opt-in `L1`/`N1`) and `[REFINE]`/`[NEEDS_APPROVAL]` tags, and always include a clearly separated `Proposed solution:` for every reported finding (including opt-in `low`/`nit`) in the initial response.
    ```
  - Replace line 34 (`8. **Write or update the plan ...`) with:
    ```markdown
    8. **Write or update the plan (or report review findings):** Follow repository storage, naming, metadata, and formatting conventions (or fall back to `templates/plan.md`). In Review mode, enforce the strict `low`/`nit` opt-in gate, lead with `## Verdict:`, tag every finding with a tier ID and `[REFINE]`/`[NEEDS_APPROVAL]`, and render a clearly separated `Proposed solution:` for every reported finding (including opt-in `low`/`nit`) in the initial response.
    ```
  - Replace line 71 (`- [ ] Mode respected: ...`) with:
    ```markdown
    - [ ] Mode respected: planning-only boundary upheld (no source, test, dependency, or config edits); Review mode made zero file edits. Verify Review mode followed [Review mode rules](references/plan-lifecycle.md#3-review-mode): `low` and `nit` were neither requested nor shown unless directly specified, `## Verdict:` follows the required precedence, and every reported finding across all displayed severities (including opt-in `low`/`nit`) has a tier ID, `[REFINE]`/`[NEEDS_APPROVAL]` tag, and grounded, clearly separated `Proposed solution:` in the initial response.
    ```
- **Edge cases and failure behavior:**
  - Keep `SKILL.md` concise and project-agnostic; do not duplicate the full example block or precedence prose from `references/plan-lifecycle.md`.
  - Preserve the existing relative link `[Review mode rules](references/plan-lifecycle.md#3-review-mode)`.
- **Dependencies and verification:** Builds on Step 1 so verdict names, tier IDs, and routing tags match exactly between `SKILL.md` and `references/plan-lifecycle.md`. Verified by the automated verification script and `python3 -m unittest discover tests`.

### 3. Record plan completion in `P-00016` and `docs/plans/README.md`

- **Targets:**
  - `docs/plans/P-00016-implementation-plan-review-contract-and-verdicts.md` (verified existing once created)
  - `docs/plans/README.md` (verified existing)
- **Change:**
  - After Steps 1–2 pass verification, capture `plan_implementation_date=$(date +%F)`. Update this plan's header to `> Status: Done` and `> Implementation: Done`, preserve `> Readiness: Execution-ready` and `> Created: 2027-01-02`, and set `> Updated:` to the captured date.
  - Update the `P-00016` row in `docs/plans/README.md` from `Planned` to `Implemented` (retaining `2027-01-02`) in the same change.
- **Edge cases and failure behavior:**
  - Do not alter any other row in `docs/plans/README.md` or any historical plan (`P-00001`–`P-00015`).
- **Dependencies and verification:** Runs after Steps 1–2 pass verification. Verified by the completion-metadata check below.

## Acceptance criteria

1. WHEN `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`) is inspected, THE SYSTEM SHALL prohibit requesting (including from delegated LLMs/subagents), generating, displaying, or mentioning `low` or `nit` findings unless directly specified by the user; SHALL include only the explicitly requested opt-in tier(s) alongside `blocker`, `high`, and `medium`; and SHALL require requesting and displaying a clearly separated `Proposed solution:` for every reported `low` and `nit` finding whenever those tiers are requested, with no inline-compression exception.
2. WHEN `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`) is inspected, THE SYSTEM SHALL require a top-level `## Verdict:` (`DECISION_REQUIRED`, `REFINEMENT_REQUIRED`, or `READY`) with deterministic precedence (`DECISION_REQUIRED` over `REFINEMENT_REQUIRED` over `READY`), explicit zero-finding `READY` output without empty default headings, tier-prefixed IDs (`B1`/`H1`/`M1` and opt-in `L1`/`N1`), `[REFINE]`/`[NEEDS_APPROVAL]` routing tags, three parallel sub-bullets (`Location & evidence`, `Concern`, `Proposed solution`) in the initial review response, and a canonical Markdown example, while preserving `Create` mode, `Refine` mode, and `Handoffs between agents and human approval` unchanged.
3. WHEN `skills/implementation-plan/SKILL.md` is inspected, THE SYSTEM SHALL surface the strict `low`/`nit` opt-in gate, top-level `## Verdict:`, tier-prefixed IDs, `[REFINE]`/`[NEEDS_APPROVAL]` tags, and mandatory clearly separated `Proposed solution:` in the initial review response in all three entries specified in Step 2. The `## Modes` entry SHALL list all verdict names and tier ID examples. `## Workflow` step 8 and `## Completion Checklist` SHALL reinforce the same contract using the shorthand specified in Step 2. All other lines SHALL remain unchanged.
4. WHEN the repository test suite (`python3 -m unittest discover tests`) runs, THE SYSTEM SHALL pass all existing installer, skill file set, relative Markdown link, and catalog parity tests with no regressions.
5. WHEN implementation of this plan is complete, THE SYSTEM SHALL record `> Status: Done`, `> Readiness: Execution-ready`, `> Implementation: Done`, `> Created: 2027-01-02`, and the implementation date in `Updated` in `docs/plans/P-00016-implementation-plan-review-contract-and-verdicts.md`, and the `P-00016` row in `docs/plans/README.md` SHALL record `Implemented` with creation date `2027-01-02`.

## Tests and verification

### New or modified automated tests

- No new test files are required. Existing suites in `tests/test_install.py` and `tests/test_catalog.py` already verify the `implementation-plan` skill file inventory, internal relative Markdown link integrity, and `AGENTS.md` catalog parity. Content and parity requirements are verified with deterministic automated assertions below.

### Automated verification commands

- Verify repository test suite (maps to AC 4):
  ```sh
  python3 -m unittest discover tests
  ```
- Verify that both skill files match the Markdown specified in Steps 1–2, using this plan as the source for the expected replacements and the captured commit as the source for all surrounding content (maps to AC 1, AC 2, AC 3):
  ```sh
  python3 - "${plan_skill_baseline:?Capture the starting commit in Step 1}" <<'PY'
  import re
  from pathlib import Path
  from subprocess import check_output
  from sys import argv
  from textwrap import dedent

  plan_path = Path("docs/plans/P-00016-implementation-plan-review-contract-and-verdicts.md")
  lifecycle_path = Path("skills/implementation-plan/references/plan-lifecycle.md")
  skill_path = Path("skills/implementation-plan/SKILL.md")
  plan = plan_path.read_text(encoding="utf-8")
  steps = re.split(r"^### [123]\. .+$", plan, maxsplit=3, flags=re.MULTILINE)
  _, lifecycle_step, skill_step, _ = steps
  markdown_block = re.compile(r"^( +)(`{3,4})markdown\n(?P<body>.*?)^\1\2$", re.MULTILINE | re.DOTALL)
  (lifecycle_block,) = markdown_block.finditer(lifecycle_step)
  skill_blocks = list(markdown_block.finditer(skill_step))
  assert len(skill_blocks) == 3, "Step 2 must specify three replacement lines"

  baseline_lifecycle = check_output(["git", "show", f"{argv[1]}:{lifecycle_path}"])
  baseline_skill = check_output(["git", "show", f"{argv[1]}:{skill_path}"])

  # Preserve the baseline outside the two Review mode bullets being replaced.
  before, old_review_rules = baseline_lifecycle.split(b"- **Default vs. opt-in visibility:**", 1)
  _, after = old_review_rules.split(b"- **Report only actionable findings:**", 1)
  expected_lifecycle = (
      before + dedent(lifecycle_block["body"]).encode("utf-8")
      + b"- **Report only actionable findings:**" + after
  )
  assert lifecycle_path.read_bytes() == expected_lifecycle, (
      "plan-lifecycle.md must match Step 1 with all surrounding content unchanged"
  )

  # Replace only the three named entries in the baseline SKILL.md.
  expected_lines = baseline_skill.splitlines(keepends=True)
  prefixes = (b"- **Review**", b"8. **Write or update the plan", b"- [ ] Mode respected:")
  for prefix, block in zip(prefixes, skill_blocks):
      (index,) = [index for index, line in enumerate(expected_lines) if line.startswith(prefix)]
      replacement = dedent(block["body"]).encode("utf-8")
      assert replacement.startswith(prefix) and len(replacement.splitlines()) == 1
      expected_lines[index] = replacement
  assert skill_path.read_bytes() == b"".join(expected_lines), (
      "SKILL.md must match Step 2 with all other lines unchanged"
  )

  print("OK: Review mode contract verified across plan-lifecycle.md and SKILL.md")
  PY
  ```
- Verify completion metadata and index alignment after Step 3 (maps to AC 5):
  ```sh
  python3 - "${plan_implementation_date:?Capture the completion date in Step 3}" <<'PY'
  from pathlib import Path
  from sys import argv

  plan = Path("docs/plans/P-00016-implementation-plan-review-contract-and-verdicts.md").read_text(encoding="utf-8")
  readme = Path("docs/plans/README.md").read_text(encoding="utf-8")
  header = plan.split("\n## Context and goal\n", 1)[0].splitlines()
  for field in ("> Status: Done", "> Readiness: Execution-ready", "> Created: 2027-01-02", "> Implementation: Done"):
      assert field in header, f"Missing completion metadata: {field}"
  updated = [line for line in header if line.startswith("> Updated:")]
  assert updated == [f"> Updated: {argv[1]}"], "Updated must match the captured completion date"
  assert "| P-00016 | [Tighten implementation-plan Review mode contract with strict opt-in severities, verdicts, routing tags, and separate proposed solutions](./P-00016-implementation-plan-review-contract-and-verdicts.md) | Implemented | 2027-01-02 |" in readme.splitlines()
  print("OK: Plan completion metadata and index verified")
  PY
  ```
