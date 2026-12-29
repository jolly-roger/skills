# P-00014 — Require proposed solutions for every finding in implementation-plan review mode

> Status: Done
> Readiness: Execution-ready
> Created: 2026-12-29
> Updated: 2026-12-29
> Owner: Unassigned
> Implementation: Done

## Context and goal

In the `implementation-plan` skill's Review mode, [plan-lifecycle.md](../../skills/implementation-plan/references/plan-lifecycle.md) currently asks for a concise proposed fix only for `blocker`, `high`, and `medium` findings while explicitly forbidding proposed rewrites for opt-in `low` and `nit` findings. In addition, [SKILL.md](../../skills/implementation-plan/SKILL.md) does not mention proposing solutions in Review mode (in `## Modes`, `## Workflow`, or `## Completion Checklist`), and Review mode lacks a consistent per-finding structure or clear guidance distinguishing straightforward plan fixes from blocking ambiguities that require user approval under **Solution fidelity**.

The approved solution is to require Review mode to propose a concrete solution for **every** reported finding or concern across all severities (`blocker`, `high`, `medium`, and—when explicitly requested—`low` and `nit`), while remaining strictly read-only. This plan updates `skills/implementation-plan/references/plan-lifecycle.md` and `skills/implementation-plan/SKILL.md` so review outputs are consistently structured, grounded in codebase evidence, aligned with **Solution fidelity**, and directly actionable in Refine mode.

## Evidence and assumptions

### Verified codebase and context evidence

- `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`, lines 61–99) defines Review mode as strictly read-only, classifies findings into five severities (`blocker`, `high`, `medium`, `low`, `nit`), reports `blocker`/`high`/`medium` by default (with all five tiers on explicit request), and currently states on lines 94–97: `Include a concise proposed fix for **blocker**, **high**, and **medium** findings only; keep **low** and **nit** (when requested) to a single line with no proposed rewrite.`
- `skills/implementation-plan/SKILL.md` describes Review mode in three places without mentioning proposed solutions:
  - `## Modes` (line 23): `- **Review** (*"review plan"*, *"audit plan"*, *"check plan"*): Audit an existing plan strictly read-only for ambiguities, missing requirements, scope or concern violations, and incorrect assumptions without modifying files.`
  - `## Workflow` (step 8, line 34): `8. **Write or update the plan (or report review findings):** Follow repository storage, naming, metadata, and formatting conventions (or fall back to \`templates/plan.md\`).`
  - `## Completion Checklist` (lines 71 and 75): checks that Review mode made zero file edits and audited the full header and maintained index without editing files, but does not verify that every reported finding includes a proposed solution.
- `skills/implementation-plan/SKILL.md` (`Core Rules` → `Solution fidelity` and `Unavailable requirements and persisted readiness`, lines 41–42) requires preserving approved solutions and escalating material contradictions or missing authoritative requirements for user decision rather than silently guessing.
- `rules/skills/implementation-plan.md` (lines 1–26) and root `AGENTS.md` contain high-level routing and policy guidance and delegate Review mode output details to the `implementation-plan` skill.
- `tests/test_install.py` (lines 197–246) verifies the exact file set under `skills/implementation-plan/references/`, the presence of `templates/plan.md`, and that all relative Markdown links inside `skills/implementation-plan/` resolve to files inside the installed skill tree.
- `.gitignore` ignores `/.agents/skills/` and `raw-skills/`, making `skills/implementation-plan/` the tracked source of truth.
- `docs/plans/README.md` points to `skills/implementation-plan/templates/plan.md` as the repository plan template and requires updating both the plan document and the index table in the same change when a plan status changes.

### Assumptions and stop conditions

- **Assumption:** No changes to `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, `templates/plan.md`, `tools/`, or `tests/` are required because none of them constrain Review mode finding formatting and no files are added or removed.
- **Stop condition 1:** Stop and escalate if `python3 -m unittest discover tests` fails or if any test in `tests/` asserts exact wording from `skills/implementation-plan/SKILL.md` or `skills/implementation-plan/references/plan-lifecycle.md`.
- **Stop condition 2:** Stop and escalate if fulfilling this change requires editing `AGENTS.md`, `rules/skills/implementation-plan.md`, or historical plans (`P-00001`–`P-00013`).

## Scope

### In scope

- Updating `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`) to require a proposed solution for every reported finding/concern across all severities (`blocker`, `high`, `medium`, and opt-in `low`/`nit`), define a clear per-finding structure, and distinguish concrete plan fixes, blocking ambiguities requiring user approval, and concise opt-in `low`/`nit` adjustments.
- Updating `skills/implementation-plan/SKILL.md` (`## Modes`, `## Workflow`, and `## Completion Checklist`) to surface and verify the Review mode proposed-solution requirement.
- Updating this plan's completion metadata (`Status: Done`, `Implementation: Done`, refreshed `Updated` date, preserving `Created: 2026-12-29`) and the `P-00014` row in `docs/plans/README.md` (`Planned` → `Implemented`) upon completion.

### Out of scope

- Changing Review mode's strictly read-only boundary, five-tier severity definitions (`blocker`, `high`, `medium`, `low`, `nit`), or default vs. opt-in severity visibility (`blocker`/`high`/`medium` by default; all five tiers on explicit request).
- Modifying `Create` mode, `Refine` mode, or `Handoffs between agents and human approval` in `skills/implementation-plan/references/plan-lifecycle.md`.
- Modifying `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, `skills/implementation-plan/templates/plan.md`, other reference files under `skills/implementation-plan/references/`, `tools/`, `tests/`, or gitignored `.agents/skills/` and `raw-skills/`.
- Modifying historical plans (`docs/plans/P-00001` through `docs/plans/P-00013`).
- Environment variables, CI/CD, infrastructure, or runtime configuration changes.

### Preserved behavior

- Review mode remains strictly read-only and never modifies the plan or any repository file.
- Default Review mode still reports only `blocker`, `high`, and `medium` findings (omitting `low`, `nit`, and empty headings), and opt-in mode still reports all five tiers in order with `None` under empty tiers without inventing findings.
- **Solution fidelity** and **Unavailable requirements** remain intact: Review mode proposes recommended options for blocking ambiguities or solution contradictions without silently overriding approved solutions or fabricating requirements.
- Exact file set under `skills/implementation-plan/`, valid internal relative Markdown links, and `compose_agents_markdown` parity with root `AGENTS.md` remain unchanged.

## Current implementation

- `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`, lines 61–99) defines read-only auditing, header/index drift checks, five severity tiers, default vs. opt-in visibility, and finding grounding. On lines 94–97, it restricts proposed fixes to `blocker`, `high`, and `medium` findings and instructs keeping `low` and `nit` findings to a single line with no proposed rewrite.
- `skills/implementation-plan/SKILL.md` defines `Review` mode on line 23, references reporting review findings in Workflow step 8 on line 34, and verifies Review mode's read-only and header/index audit rules in the Completion Checklist on lines 71 and 75.

## Implementation plan

### 1. Update Review mode rules in `skills/implementation-plan/references/plan-lifecycle.md`

- **Targets:**
  - `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`, lines 61–99, verified existing)
- **Change:** Replace only the `Ground every finding and cap output waste` bullet (lines 94–97) with the following exact Markdown. Preserve the surrounding Review mode rules, including read-only review, header/index alignment, severity definitions, visibility, and actionable findings.

  ```markdown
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
  ```
- **Edge cases and failure behavior:**
  - Ensure no leftover wording restricts proposed fixes to `blocker`/`high`/`medium` only or says *"no proposed rewrite"* in a way that forbids proposing a solution for `low`/`nit`.
  - Ensure empty tiers under opt-in mode still write `None` (no fabricated findings or solutions).
  - Ensure zero relative Markdown links are broken.
- **Dependencies and verification:** Before editing either skill file, capture the starting commit with `plan_skill_baseline=$(git rev-parse HEAD)` and retain it for the AC 1–3 check. Verify that both target files match their starting-commit versions. After Step 2, run the baseline comparison below and `python3 -m unittest discover tests`.

### 2. Surface and verify the Review mode proposed-solution rule in `skills/implementation-plan/SKILL.md`

- **Targets:**
  - `skills/implementation-plan/SKILL.md` (`## Modes` line 23, `## Workflow` step 8 line 34, and `## Completion Checklist` lines 71–75, verified existing)
- **Change:** Append the three lines below, respectively, to the `Review` mode entry, Workflow step 8, and the `Mode respected` checklist item. Separate each addition from the existing sentence with one space. The checklist link points to the detailed Review mode rules.

  ```markdown
  Include a proposed solution for every reported finding.
  In Review mode, include a proposed solution for every reported finding.
  Verify that every reported finding has a grounded proposed solution that follows the [Review mode rules](references/plan-lifecycle.md#3-review-mode).
  ```
- **Edge cases and failure behavior:**
  - Keep `SKILL.md` concise and project-agnostic; do not duplicate the full per-finding taxonomy from `references/plan-lifecycle.md`.
  - Preserve all other modes, workflow steps, core rules, reference routing links, and checklist items verbatim.
- **Dependencies and verification:** Builds on Step 1 so terminology stays consistent between `SKILL.md` and `references/plan-lifecycle.md`. Verified by the automated documentation checks and `python3 -m unittest discover tests`.

### 3. Record plan completion in `P-00014` and `docs/plans/README.md`

- **Targets:**
  - `docs/plans/P-00014-implementation-plan-review-proposed-solutions.md` (verified existing once created)
  - `docs/plans/README.md` (verified existing)
- **Change:**
  - Once Steps 1–2 are implemented and verified, capture the completion date with `plan_implementation_date=$(date +%F)`. Update this plan's header to `> Status: Done` and `> Implementation: Done`, preserve `> Readiness: Execution-ready` and `> Created: 2026-12-29`, and set `> Updated:` to the captured date. Pass that same value to the AC 5 check.
  - Update the `P-00014` row in `docs/plans/README.md` from `Planned` to `Implemented` (retaining `2026-12-29`) in the same change.
- **Edge cases and failure behavior:**
  - Do not alter any other row in `docs/plans/README.md` or any historical plan (`P-00001`–`P-00013`).
- **Dependencies and verification:** Runs after Steps 1–2 pass verification. Verified by the completion-metadata check below.

## Acceptance criteria

1. WHEN `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`) is inspected, THE SYSTEM SHALL require location and evidence, a concern, and a proposed solution for every reported finding across `blocker`, `high`, `medium`, and opt-in `low`/`nit` tiers. The solution shall name the exact plan section or step and the concrete change for a plan gap, state a grounded recommended option and the exact decision or approval needed under Solution fidelity for a blocking ambiguity or solution contradiction, and include a brief inline adjustment for opt-in `low` and `nit` findings. No rule shall exempt a reported finding from having a proposed solution.
2. WHEN `skills/implementation-plan/references/plan-lifecycle.md` (`## 3. Review mode`) is inspected, THE SYSTEM SHALL preserve the strictly read-only rule, the five severity tiers, and default (`blocker`/`high`/`medium`) vs. opt-in (all five tiers) visibility behavior.
3. WHEN `skills/implementation-plan/SKILL.md` is inspected, THE SYSTEM SHALL explicitly state that Review mode proposes a solution for every reported finding in `## Modes`, `## Workflow` step 8, and `## Completion Checklist`, and preserve all content outside the three additions specified in Step 2.
4. WHEN the repository test suite (`python3 -m unittest discover tests`) runs, THE SYSTEM SHALL pass all existing installer, skill file set, relative Markdown link, and catalog parity tests with no regressions.
5. WHEN implementation of this plan is complete, THE SYSTEM SHALL record `> Status: Done`, `> Readiness: Execution-ready`, `> Implementation: Done`, `> Created: 2026-12-29`, and the implementation date in `Updated` in `docs/plans/P-00014-implementation-plan-review-proposed-solutions.md`, and the `P-00014` row in `docs/plans/README.md` SHALL record `Implemented` with creation date `2026-12-29`.

## Tests and verification

### New or modified automated tests

- No new test files are required. Existing suites in `tests/test_install.py` and `tests/test_catalog.py` already verify the `implementation-plan` skill file inventory, internal relative Markdown link integrity, and `AGENTS.md` catalog parity. Content requirements are verified with deterministic automated assertions below.

### Automated verification commands

- Verify repository test suite (maps to AC 4):
  ```sh
  python3 -m unittest discover tests
  ```
- Verify both skill files against the captured starting commit with only the edits specified in Steps 1–2 applied in memory (maps to AC 1, AC 2, AC 3):
  ```sh
  python3 - "${plan_skill_baseline:?Capture the starting commit in Step 1}" <<'PY'
  from pathlib import Path
  from re import DOTALL, MULTILINE, findall
  from subprocess import check_output
  from sys import argv
  from textwrap import dedent

  plan_path = Path("docs/plans/P-00014-implementation-plan-review-proposed-solutions.md")
  lifecycle_path = Path("skills/implementation-plan/references/plan-lifecycle.md")
  skill_path = Path("skills/implementation-plan/SKILL.md")
  plan = plan_path.read_text(encoding="utf-8")
  lifecycle = lifecycle_path.read_text(encoding="utf-8")
  skill = skill_path.read_text(encoding="utf-8")

  steps = plan.split("\n## Implementation plan\n", 1)[1].split("\n## Acceptance criteria\n", 1)[0]
  blocks = findall(r"^  ```markdown\n(.*?)^  ```$", steps, MULTILINE | DOTALL)
  assert len(blocks) == 2, "Expected the replacement rule and the three additions from Steps 1–2"
  finding_rule, additions = map(dedent, blocks)

  baseline_lifecycle = check_output(["git", "show", f"{argv[1]}:{lifecycle_path}"], encoding="utf-8")
  old_rule = "- **Ground every finding and cap output waste:**"
  actionable = "- **Report only actionable findings:**"
  assert baseline_lifecycle.count(old_rule) == 1, "Expected one finding rule in the baseline"
  assert baseline_lifecycle.count(actionable) == 1, "Expected one actionable findings rule in the baseline"
  start = baseline_lifecycle.index(old_rule)
  end = baseline_lifecycle.index(actionable, start)
  expected_lifecycle = baseline_lifecycle[:start] + finding_rule + baseline_lifecycle[end:]
  assert lifecycle == expected_lifecycle, "plan-lifecycle.md differs from the Step 1 replacement"

  baseline_skill = check_output(["git", "show", f"{argv[1]}:{skill_path}"], encoding="utf-8")
  targets = ("- **Review**", "8. **Write or update the plan", "- [ ] Mode respected:")
  append_lines = additions.splitlines()
  assert len(append_lines) == len(targets), "Expected one addition for each of the three SKILL.md entries"
  expected_skill = baseline_skill
  for prefix, addition in zip(targets, append_lines):
      matches = [line for line in baseline_skill.splitlines() if line.startswith(prefix)]
      assert len(matches) == 1, f"Expected one SKILL.md entry starting with {prefix}"
      original = matches[0] + "\n"
      amended = matches[0] + " " + addition + "\n"
      expected_skill = expected_skill.replace(original, amended, 1)
  assert skill == expected_skill, "SKILL.md differs from the three additions in Step 2"
  print("OK: Both skill files match the planned edits")
  PY
  ```
- Verify completion metadata and index alignment after Step 3 (maps to AC 5):
  ```sh
  python3 - "${plan_implementation_date:?Capture the completion date in Step 3}" <<'PY'
  from pathlib import Path
  from sys import argv

  plan = Path("docs/plans/P-00014-implementation-plan-review-proposed-solutions.md").read_text(encoding="utf-8")
  readme = Path("docs/plans/README.md").read_text(encoding="utf-8")
  header = plan.split("\n## Context and goal\n", 1)[0].splitlines()
  for field in ("> Status: Done", "> Readiness: Execution-ready", "> Created: 2026-12-29", "> Implementation: Done"):
      assert field in header, f"Missing completion metadata: {field}"
  updated = [line for line in header if line.startswith("> Updated:")]
  assert updated == [f"> Updated: {argv[1]}"], "Updated must match the captured completion date"
  assert "| P-00014 | [Require proposed solutions for every finding in implementation-plan review mode](./P-00014-implementation-plan-review-proposed-solutions.md) | Implemented | 2026-12-29 |" in readme.splitlines()
  print("OK: Plan completion metadata and index verified")
  PY
  ```
