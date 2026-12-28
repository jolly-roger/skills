# P-00013 — Rename Plan status to Status in implementation-plan template

> Status: Done
> Readiness: Execution-ready
> Created: 2026-12-28
> Updated: 2026-12-28
> Owner: Unassigned
> Implementation: Done

## Context and goal

In `skills/implementation-plan/templates/plan.md`, the standard header block uses `Plan status` for the plan's lifecycle state while every other plan-level field in the same block omits the `Plan` prefix (`Readiness`, `Created`, `Updated`, `Owner`). Because the document itself is already a plan and implementation progress is tracked separately under `Implementation`, the `Plan` prefix on `Plan status` is redundant and inconsistent with the rest of the header.

The goal of this plan is to rename the fallback header metadata key from `Plan status` to `Status` across the `implementation-plan` skill (`templates/plan.md`, `references/template-and-sections.md`, and `SKILL.md`), update stale repository-override examples that previously cited `Status` as a non-fallback key, and preserve all existing allowed enum values, field order, lifecycle invariants, and catalog/installation behavior.

## Evidence and assumptions

### Verified codebase and context evidence

- `skills/implementation-plan/templates/plan.md` (lines 3–9) defines the 7-field fallback header block in order: `Plan status`, `Readiness`, `Created`, `Updated`, `Owner`, `Primary service`, `Implementation`. Line 3 defines `> Plan status: Planned` with allowed values `Planned`, `In progress`, `Blocked`, `In review`, `Done`, `Archived`, and line 4 includes `<!-- Omit when \`Plan status\` is \`Archived\` -->`.
- `skills/implementation-plan/references/template-and-sections.md` defines:
  - `Precedence between local templates and engineering rules` (lines 12–13): currently uses `a repository-authorized \`Status\` key` as an example of a repository-overridden key that differs from the fallback schema.
  - `Header metadata contract` (lines 35–36): lists `| \`Plan status\` |` as the first row and references `when \`Plan status\` is \`Archived\`` in the `Readiness` row.
  - `Fallback lifecycle invariants` (line 49): states `- Other \`Plan status\` and \`Implementation\` combinations are left unspecified.`
- `skills/implementation-plan/SKILL.md` (`Core Rules` → `Template vs. engineering precedence`, line 40) currently uses `(for example, a repository-authorized \`Status\` key is valid under that repository's schema)` as the repository-override example.
- `skills/implementation-plan/references/plan-lifecycle.md` and `rules/skills/implementation-plan.md` (and root `AGENTS.md`) refer generically to "status field" / "status changes". The lifecycle reference already directs agents to preserve the existing status and index entry and report a conflict if a requested transition would require legacy migration.
- `tests/test_install.py` (lines 197–246) verifies the exact contents of the installed `references/` directory and the presence of `templates/plan.md`. It checks that relative Markdown link destinations resolve to files inside the installed skill tree, skipping heading fragments.
- `tests/test_catalog.py` verifies `compose_agents_markdown(...)` byte-for-byte parity with root `AGENTS.md`.
- `docs/plans/README.md` tracks repository plans and requires updating both the plan document and the index table in the same change when a plan status changes.
- `.gitignore` ignores `/.agents/skills/`, so `skills/implementation-plan/` is the tracked source of truth.

### Assumptions and stop conditions

- **Assumption:** No changes to `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, `tools/`, or `tests/` are required because none of them reference the `Plan status` key name and no files are added or removed.
- **Stop condition 1:** Stop and escalate if `python3 -m unittest discover tests` fails or if any file under `rules/`, `tools/`, or `tests/` is found to assert `Plan status`.
- **Stop condition 2:** Stop and escalate if the rename requires edits to `AGENTS.md`, existing plans other than P-00013, or files under `raw-skills/`.

## Scope

### In scope

- Renaming the fallback header key from `Plan status` to `Status` (and updating references to that key) in `skills/implementation-plan/templates/plan.md` and `skills/implementation-plan/references/template-and-sections.md`.
- Using a repository-authorized `State` key as the override example in `skills/implementation-plan/SKILL.md` and `skills/implementation-plan/references/template-and-sections.md`.
- Updating this plan's own header (`Status: Done`, `Implementation: Done`, refreshed `Updated` date, preserving `Created: 2026-12-28`) and `docs/plans/README.md` (`P-00013` → `Implemented`) upon implementation completion.

### Out of scope

- Migrating existing plan headers, editing historical plans (`docs/plans/P-00001` through `docs/plans/P-00012`), or editing archived source files under `raw-skills/`. The only existing plan header edit is the P-00013 completion update in Step 3.
- Changing allowed lifecycle enum values (`Planned`, `In progress`, `Blocked`, `In review`, `Done`, `Archived`), field order, default values, date rules, or lifecycle invariants.
- Modifying `rules/skills/implementation-plan.md`, `AGENTS.md`, `rules/catalog.json`, `tools/`, or `tests/`.
- Running rollout or update commands against external workspaces or updating `.agents/skills/` (gitignored local installation).
- Environment, CI/CD, infrastructure, or runtime configuration changes.

### Preserved behavior

- All 7 standard fallback header fields keep their exact order, with only the first field renamed (`Status`, `Readiness`, `Created`, `Updated`, `Owner`, `Primary service`, `Implementation`).
- All enum values and defaults (`Status: Planned`, `Readiness: Execution-ready`, `Implementation: Not started`) and lifecycle invariants (including omitting `Readiness` when `Status` is `Archived`) remain unchanged.
- Template precedence rules (explicit repository-owned template/authoring guide overrides fallback; sibling and legacy plans are never schema sources) remain intact.
- Existing plans retain their recorded status fields and index entries. Future refinements use the existing conflict handling in `references/plan-lifecycle.md` when a status transition requires a legacy header change.
- Exact file set under `skills/implementation-plan/`, valid internal relative Markdown links, and byte-for-byte parity between `compose_agents_markdown` and root `AGENTS.md` are preserved.

## Current implementation

- `skills/implementation-plan/templates/plan.md` declares `> Plan status: Planned` on line 3 and `<!-- Omit when \`Plan status\` is \`Archived\` -->` on line 4.
- `skills/implementation-plan/references/template-and-sections.md` documents `Plan status` in the `Header metadata contract` table (line 35), references `Plan status` in the `Readiness` guidance (line 36) and `Fallback lifecycle invariants` (line 49), and uses `Status` as the example of a repository-authorized non-fallback key (lines 12–13).
- `skills/implementation-plan/SKILL.md` uses `Status` as the example of a repository-authorized non-fallback key in `Core Rules` → `Template vs. engineering precedence` (line 40).

## Implementation plan

### 1. Rename `Plan status` to `Status` in the fallback template and contract reference

- **Targets:**
  - `skills/implementation-plan/templates/plan.md` (verified existing)
  - `skills/implementation-plan/references/template-and-sections.md` (verified existing)
- **Change:**
  - In `skills/implementation-plan/templates/plan.md`:
    - Replace `> Plan status: Planned` with `> Status: Planned` while preserving the inline `` <!-- Allowed: `Planned`, `In progress`, `Blocked`, `In review`, `Done`, `Archived` --> `` comment.
    - In the `Readiness` line comment, replace `` <!-- Omit when `Plan status` is `Archived` --> `` with `` <!-- Omit when `Status` is `Archived` --> ``.
  - In `skills/implementation-plan/references/template-and-sections.md`:
    - In `Header metadata contract`, rename the first table row key from `` `Plan status` `` to `` `Status` `` without changing its allowed values or guidance.
    - In the `Readiness` row guidance, replace `` when `Plan status` is `Archived` `` with `` when `Status` is `Archived` ``.
    - In `Fallback lifecycle invariants`, replace `` Other `Plan status` and `Implementation` combinations are left unspecified. `` with `` Other `Status` and `Implementation` combinations are left unspecified. ``.
- **Edge cases and failure behavior:**
  - Ensure zero occurrences of `Plan status` remain anywhere under `skills/implementation-plan/`.
  - Keep the exact field order, default values, inline `Allowed:` comment format, and relative Markdown link to `../references/template-and-sections.md#header-metadata-contract` intact.
- **Dependencies and verification:** Capture the pre-edit revision using the baseline command below before changing any of the three skill files. Verify the result with the skill comparison and repository test suite.

### 2. Update the repository-override examples in `SKILL.md` and `template-and-sections.md`

- **Targets:**
  - `skills/implementation-plan/SKILL.md` (`Core Rules` → `Template vs. engineering precedence`, verified existing)
  - `skills/implementation-plan/references/template-and-sections.md` (`Precedence between local templates and engineering rules`, verified existing)
- **Change:**
  - In both files, replace the example of a repository-authorized `Status` key with an example of a repository-authorized `State` key.
- **Edge cases and failure behavior:**
  - Keep all wording strictly project-agnostic and preserve the rest of the precedence rules verbatim.
- **Dependencies and verification:** Builds on Step 1. Verified by the automated documentation check and `python3 -m unittest discover tests`.

### 3. Record plan completion in `P-00013` and `docs/plans/README.md`

- **Targets:**
  - `docs/plans/P-00013-rename-plan-status-to-status.md` (verified existing)
  - `docs/plans/README.md` (verified existing)
- **Change:**
  - Once Steps 1–2 are implemented and verified, capture the implementation date with `plan_implementation_date=$(date +%F)`. Update this plan's header to `> Status: Done` and `> Implementation: Done`, keep `> Readiness: Execution-ready` and `> Created: 2026-12-28`, and set `> Updated:` to the captured date. Use that same date for the completion check.
  - Update the `P-00013` row in `docs/plans/README.md` from `Planned` to `Implemented` (retaining its `2026-12-28` creation date) in the same change.
- **Edge cases and failure behavior:**
  - Do not modify any other row in `docs/plans/README.md` or any historical plan (`P-00001`–`P-00012`).
- **Dependencies and verification:** Runs after Steps 1–2 pass verification. Verified by the completion-metadata check below.

## Acceptance criteria

1. WHEN `skills/implementation-plan/templates/plan.md` is inspected, THE SYSTEM SHALL define the 7 standard header fields in order `Status`, `Readiness`, `Created`, `Updated`, `Owner`, `Primary service`, `Implementation`, with `> Status: Planned`, the original 6 allowed status enum values, and `` <!-- Omit when `Status` is `Archived` --> `` on the `Readiness` line.
2. WHEN `skills/implementation-plan/references/template-and-sections.md` is inspected, THE SYSTEM SHALL define `Status` as the first field in `Header metadata contract` with the original 6 allowed enum values, reference `Status` in the `Readiness` archival rule and `Fallback lifecycle invariants`, and contain zero remaining references to `Plan status`.
3. WHEN `skills/implementation-plan/SKILL.md` and `skills/implementation-plan/references/template-and-sections.md` are inspected, THE SYSTEM SHALL use a repository-authorized `State` key as the override example in both files, remove the prior repository-authorized `Status` key example, and contain zero occurrences of `Plan status` under `skills/implementation-plan/`.
4. WHEN the repository test suite (`python3 -m unittest discover tests`) runs, THE SYSTEM SHALL pass all existing catalog parity, installer, and internal relative link checks with no regressions.
5. WHEN implementation of this plan is complete, THE SYSTEM SHALL record `> Status: Done`, `> Readiness: Execution-ready`, `> Implementation: Done`, `> Created: 2026-12-28`, and the implementation date in `Updated` in `docs/plans/P-00013-rename-plan-status-to-status.md`. The `P-00013` index entry SHALL record `Implemented` and retain its creation date.

## Tests and verification

### New or modified automated tests

- None required. The existing suite covers installer behavior, relative link file destinations, and `AGENTS.md` catalog parity. The comparison below verifies the exact template link and its heading fragment.

### Automated verification commands

Run the existing repository test suite (verifies criterion 4):

```sh
python3 -m unittest discover tests
```

Before Steps 1–2, capture the baseline from the repository root. Proceed only if the command succeeds. If the target files already differ from `HEAD`, check for overlapping work before editing. Keep the captured revision for the post-edit comparison.

```sh
git diff --quiet HEAD -- skills/implementation-plan/templates/plan.md \
    skills/implementation-plan/references/template-and-sections.md \
    skills/implementation-plan/SKILL.md && plan_baseline=$(git rev-parse HEAD)
```

After Steps 1–2, verify criteria 1–3 by comparing the target files against the captured revision with exactly the substitutions specified in the plan. This comparison also verifies the preserved defaults, lifecycle rules, and link fragment.

```sh
python3 - "$plan_baseline" <<'PY'
import subprocess
import sys
from pathlib import Path

baseline = sys.argv[1]
skill = Path("skills/implementation-plan")
rename = (b"Plan status", b"Status")
override = (b"repository-authorized `Status`", b"repository-authorized `State`")
substitutions = {
    "templates/plan.md": (rename,),
    "references/template-and-sections.md": (rename, override),
    "SKILL.md": (override,),
}

for filename, replacements in substitutions.items():
    path = skill / filename
    expected = subprocess.check_output(["git", "show", f"{baseline}:{path.as_posix()}"])
    for old, new in replacements:
        if old not in expected:
            raise SystemExit(f"Expected pre-edit text missing in {path}: {old.decode()}")
        expected = expected.replace(old, new)
    if path.read_bytes() != expected:
        raise SystemExit(f"Unexpected content in {path}; compare with the captured revision.")

for path in skill.rglob("*"):
    if path.is_file() and b"plan status" in path.read_bytes().lower():
        raise SystemExit(f"Old status key remains in {path}")
print("All skill documentation checks passed.")
PY
```

After Step 3, verify criterion 5 from the repository root:

```sh
python3 - "$plan_implementation_date" <<'PY'
import sys
from datetime import date
from pathlib import Path

implementation_date = date.fromisoformat(sys.argv[1]).isoformat()
plan = Path("docs/plans/P-00013-rename-plan-status-to-status.md")
header = plan.read_text(encoding="utf-8").split("\n## ", 1)[0].splitlines()
index = (plan.parent / "README.md").read_text(encoding="utf-8")
expected = {
    "Status": "Done",
    "Readiness": "Execution-ready",
    "Created": "2026-12-28",
    "Updated": implementation_date,
    "Implementation": "Done",
}
for field, value in expected.items():
    prefix = f"> {field}:"
    if [line for line in header if line.startswith(prefix)] != [f"{prefix} {value}"]:
        raise SystemExit(f"Expected exactly one {field} field with value {value}")
rows = [line for line in index.splitlines() if line.startswith("| P-00013 |")]
if any(line.startswith("> Plan status:") for line in header):
    raise SystemExit("P-00013 still contains legacy 'Plan status' header line")
if len(rows) != 1 or f"(./{plan.name}) | Implemented | 2026-12-28 |" not in rows[0]:
    raise SystemExit("P-00013 index entry does not match the completed plan")
print("P-00013 completion checks passed.")
PY
```
