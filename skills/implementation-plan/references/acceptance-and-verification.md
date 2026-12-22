# Acceptance criteria and verification

## Observable, testable acceptance criteria

Write every acceptance criterion in **EARS** (*"WHEN [trigger/condition], THE
SYSTEM SHALL [observable outcome]"*) or **Given / When / Then** form:

- Assert observable product, API, state, or system behavior—never restate
  internal implementation details (*"add private helper X"*).
- Cover happy paths, relevant boundary/falsy inputs (`0`, `false`, `""`, `null`,
  omitted fields — where applicable), and failure/compatibility behavior.
- Map every acceptance criterion to at least one appropriate automated
  verification check.

## Automated tests vs. other automated verification

Prefer automated behavioral tests for behavioral requirements, and use other
deterministic automated checks where they are the more appropriate mechanism:

| Requirement Type | Appropriate Automated Verification |
| --- | --- |
| Behavioral logic, API responses, error handling | Unit or focused integration test |
| Type or interface contract compatibility | Type checking |
| Schema or config validity | Schema validation |
| Deprecated dependency or dead code removal | Dependency inspection or static analysis |
| Reversible database migration | Automated migration check |

## Testing restrictions

Distinguish clearly between **new/modified tests** and **existing verification
suites**:

- **New or modified tests:** Must be simple, readable, deterministic, and
  self-contained by default, using the repository's existing test runner and
  assertion library. Do **not** introduce external dependencies, live network
  calls, external services, new test libraries, clever mocking tricks, brittle
  monkey-patching, or private-method testing.
- **Existing verification suites:** May run existing project test suites using
  the repository's established infrastructure when verifying regression safety.

## Behavior over layout (UI and rendering code)

Tests must assert observable user behavior, state transitions, data contracts,
and error feedback—never visual layout, styling, or brittle DOM snapshots:

| Test Assertion | Allowed |
| --- | --- |
| Clicking a button triggers the expected action or state change | Yes |
| A validation or API error message is rendered for invalid input | Yes |
| A permission or state condition disables an action | Yes |
| Zero-valued or empty data renders with the expected formatted text | Yes |
| An element has a specific CSS class or inline style | No |
| An element has exact pixel width, height, or positioning | No |
| A full DOM or visual layout snapshot matches a prior version | No |

## Zero manual steps

- Every verification step must be automated and executable by a coding agent.
- Do **not** include manual QA checklists, manual browser clicks, or manual
  staging verification unless the user explicitly asks for them.

## Real, executable verification commands

Replace generic bullets (*"add unit tests"*, *"run linter"*) with exact commands
verified from the repository's actual configuration (`package.json`,
`pyproject.toml`, `Makefile`, etc.):

- Exact focused test command for new/modified test files.
- Exact lint, format, typecheck, schema, and build commands used by the
  repository.
