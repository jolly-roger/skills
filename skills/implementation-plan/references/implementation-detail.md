# Implementation detail and sequencing

## Guiding principle

A fresh coding agent must be able to implement an execution-ready plan without
access to the conversation in which it was created and without making material
product or architectural decisions.

## Solution fidelity

Distinguish between two planning situations:

- **Approved or proposed solution provided:** Treat it as the implementation
  direction. Translate it into concrete, execution-ready steps without silently
  substituting an alternative design, widening scope, or adding unrequested
  architectural decisions. If investigation uncovers a material flaw or
  contradiction in the proposed solution, stop and report it for clarification.
- **Open-ended design request:** When asked to propose a solution, keep the
  design minimal, aligned with existing repository patterns, and explicit about
  trade-offs.

## Minimum execution-ready detail per step

For each step in `Implementation plan`, cover every applicable aspect (omit
aspects that genuinely do not apply rather than padding with boilerplate):

| Aspect | Expected Detail |
| --- | --- |
| **Target** | Repository, module, exact file path, class/function/symbol (marked verified vs. proposed new) |
| **Current behavior** | How the relevant code behaves today |
| **Required behavior** | Exact behavioral or contract change required |
| **Implementation approach** | Concrete mechanism and reused repository abstractions, types, or utilities |
| **Contracts** | Inputs, outputs, types, interfaces, schemas, and serialization rules (where applicable) |
| **Edge cases** | Relevant boundary, falsy, omitted, `null`, or malformed conditions (where applicable) |
| **Failure handling** | Expected error types, status codes, propagation, or recovery |
| **Preserved behavior** | Existing invariants and contracts that must not regress |
| **Dependencies** | Preceding steps or components required before this step |
| **Verification** | How this step's success is established via automated checks |

## Concrete targets without code-dumping

- Name exact files, symbols, signatures, and invariants.
- Ban vague instructions such as *"update the handler appropriately"*, *"handle
  edge cases"*, or *"refactor as needed"*.
- Do not paste full function bodies or boilerplate code blocks when signatures,
  invariants, reused abstractions, and verification cases already determine the
  implementation. Short type/interface or signature snippets are fine when they
  remove ambiguity.

## Prefer existing reusable implementations

Before proposing new helpers, types, error wrappers, or test utilities, prefer
existing repository abstractions and established patterns. Name the specific
existing utilities or patterns to reuse in the step.

## Apply companion skills

Read and apply all relevant language, framework, architectural, and engineering
skills before drafting steps so proposed types, error handling, async
lifecycles, module boundaries, and test style match the conventions the
implementing agent must follow.

## Flexible step sequencing

Order implementation steps according to **technical dependencies, compatibility
requirements, and risk**:

- Resolve blocking uncertainties and foundational contract changes early.
- Preserve backward compatibility when migrations require staged changes.
- Avoid introducing unnecessary intermediate broken states between steps.
