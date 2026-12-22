# Agent Skills

Reusable workflows discovered by Codex and Antigravity when installed into a workspace's `.agents/skills/` directory.

## Available Skills

- [`pragmatic-functional-programming`](./pragmatic-functional-programming/SKILL.md) — guides code design, refactoring, and review around pure calculations, explicit effects, and immutable boundaries. Includes supplemental reference guides:
  - [Foundations and decision examples](./pragmatic-functional-programming/references/foundations.md)
  - [Architecture and boundaries](./pragmatic-functional-programming/references/architecture.md)
  - [Composition and state](./pragmatic-functional-programming/references/composition-and-state.md)
  - [Errors and testing](./pragmatic-functional-programming/references/errors-and-testing.md)
- [`javascript`](./javascript/SKILL.md) — provides canonical ECMAScript language semantics, runtime boundary validation, object/collection ownership, error chains, async lifecycles, and ES module guidance, building on `pragmatic-functional-programming` as Tier 1 foundation and serving as Tier 2 base for JavaScript-derived specializations. Includes supplemental reference guides:
  - [Values and runtime validation](./javascript/references/values-and-validation.md)
  - [Objects and collections](./javascript/references/objects-and-collections.md)
  - [Functions and errors](./javascript/references/functions-and-errors.md)
  - [Async and lifecycle](./javascript/references/async-and-lifecycle.md)
  - [ES modules and host boundaries](./javascript/references/modules-and-boundaries.md)
  - [Verification and contracts](./javascript/references/verification-and-contracts.md)
- [`typescript`](./typescript/SKILL.md) — specializes type modeling, safety, runtime boundaries, async execution, and tooling for TypeScript and TSX, requiring `pragmatic-functional-programming` and `javascript` as upstream foundations. Includes supplemental reference guides:
  - [Type design](./typescript/references/type-design.md)
  - [Type safety and narrowing](./typescript/references/type-safety.md)
  - [Functions, signatures, and flow](./typescript/references/functions.md)
  - [Domain models and runtime boundaries](./typescript/references/data-modeling.md)
  - [Async, concurrency, and cancellation](./typescript/references/async.md)
  - [Modules and dependency boundaries](./typescript/references/modules.md)
  - [Tooling, tests, and verification](./typescript/references/tooling.md)
- [`merge-master`](./merge-master/SKILL.md) — pulls the latest base branch and merges it into the current work branch without resolving conflicts automatically.
- [`review`](./review/SKILL.md) — performs context-aware code reviews covering changes, surrounding call sites, and touched components, returning triage info and ready-to-post comments.
- [`review-diff`](./review-diff/SKILL.md) — performs targeted diff reviews against the base branch, returning triage info and ready-to-post comments.
- [`implementation-plan`](./implementation-plan/SKILL.md) — creates, refines, and reviews execution-ready implementation plans with strict scope boundaries and automated verification. Includes supplemental reference guides and a fallback template:
  - [Acceptance criteria and verification](./implementation-plan/references/acceptance-and-verification.md)
  - [Discovery and evidence](./implementation-plan/references/discovery-and-evidence.md)
  - [Implementation detail and sequencing](./implementation-plan/references/implementation-detail.md)
  - [Plan lifecycle (Create, Refine, Review)](./implementation-plan/references/plan-lifecycle.md)
  - [Rollout and cross-service coordination](./implementation-plan/references/rollout-and-coordination.md)
  - [Scope and boundaries](./implementation-plan/references/scope-and-boundaries.md)
  - [Template and sections](./implementation-plan/references/template-and-sections.md)
  - [Fallback plan template](./implementation-plan/templates/plan.md)

## Adding a Skill

1. Create a directory at `skills/<skill-name>/`.
2. Add a `SKILL.md` file with standard YAML frontmatter (`name`, `description`) and markdown instructions. Supplemental guidance may be placed in a `references/` subdirectory.
3. List the new skill in this file and in the root [`README.md`](../README.md).
