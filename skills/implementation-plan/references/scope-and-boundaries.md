# Scope and boundaries

## Define boundaries by architectural concern, not just file lists

An implementer can stay inside listed files and still break architecture by
placing logic in the wrong layer or service. Define scope around responsibility
and separation of concerns:

- **In scope:** State the exact concerns, behaviors, contracts, and automated
  verification owned by this plan and required by the proposed solution.
- **Out of scope:** Explicitly name adjacent code paths, responsibilities
  belonging to other layers or services, related follow-up work, and refactoring
  temptations the implementer must **not** touch.
- **Preserved behavior:** Explicitly list existing contracts, side effects, and
  error semantics that must remain unchanged.

Do not move responsibilities between layers, modules, or services unless the
proposed solution explicitly requires it.

## Default exclusions

Unless the prompt or proposed solution explicitly requires them, treat all of
the following as **out of scope by default** and list them under `Out of scope`:

- Environment variable additions, renames, or default value changes.
- Infrastructure, deployment manifests, container/orchestration config, or CI/CD
  pipeline changes.
- Runtime configuration files and feature-flag plumbing.
- Unrelated cleanup, formatting sweeps, or opportunistic refactors in untouched
  files.

## Make ownership and failure boundaries explicit

In `Current implementation` and `Implementation plan`, never leave relevant
boundaries implicit:

- **Input/output contracts (where applicable):** Specify behavior for valid,
  falsy (`0`, `false`, `""`), omitted, `null`, and malformed inputs when those
  cases are relevant to the change.
- **Mutation ownership (where applicable):** State whether inputs are mutated or
  copied, and which layer owns persistence or external side effects.
- **Failure boundary:** State the exact error type, status code, propagation
  path, or state-preservation rule when validation or a downstream call fails.

## Keep scope out of metadata

Never place scope caveats, excluded services, or design notes in the metadata
header. Keep metadata compact and place all boundary definitions in `## Scope`
(or the local template's equivalent section).
