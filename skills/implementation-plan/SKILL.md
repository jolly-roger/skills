---
name: implementation-plan
description: >
  Create, refine, or review detailed, execution-ready implementation plans for
  coding agents and engineers. Trigger when asked to create, write, or file a
  plan, refine or update an existing plan, or review or audit a plan for gaps
  and scope violations (including shorthand prompts such as "create plan",
  "refine plan", or "review plan"). Enforces a planning-only boundary,
  local-template discovery, companion-skill alignment, solution fidelity,
  requirements and codebase investigation, concern-based scope boundaries,
  automated-only verification, simple behavior-focused tests, and
  pre-finalization self-audits.
---

# Implementation Planning

## Modes

Determine which mode applies before acting (see [references/plan-lifecycle.md](references/plan-lifecycle.md)):

- **Create** (*"create plan"*, *"file plan"*, *"write plan"*, *"draft plan"*): Investigate requirements, project context, and codebase, then author a complete, self-contained plan.
- **Refine** (*"refine plan"*, *"update plan"*, *"revise plan"*): Update an existing plan surgically based on new evidence, review findings, or approved decisions while preserving valid requirements, decisions, metadata, and links.
- **Review** (*"review plan"*, *"audit plan"*, *"check plan"*): Audit an existing plan strictly read-only for ambiguities, missing requirements, scope or concern violations, and incorrect assumptions without modifying files. Request and report only `blocker`, `high`, and `medium` findings by default (never `low` or `nit` unless directly specified); begin with a top-level `## Verdict:` (`DECISION_REQUIRED`, `REFINEMENT_REQUIRED`, or `READY`), assign tier-prefixed IDs (`B1`/`H1`/`M1`, opt-in `L1`/`N1`) and `[REFINE]`/`[NEEDS_APPROVAL]` tags, and always include a clearly separated `Proposed solution:` for every reported finding (including opt-in `low`/`nit`) in the initial response.

## Workflow

1. **Discover project conventions and load companion skills:** Read `AGENTS.md`, check for a local plan template and authoring guide (for example, under `docs/plans/` or another repository-defined documentation path), and discover, read, and apply relevant language, framework, architectural, and engineering skills before drafting implementation steps.
2. **Collect requirements and project context:** Read the referenced ticket (if any), comments, proposed or approved solution, relevant architectural decisions, documentation, and relevant plans or initiatives already identified in the task or its references. Separately, actively search existing plans, decisions, and initiatives in Create mode and in Refine mode when the triggers in [references/plan-lifecycle.md](references/plan-lifecycle.md#2-refine-mode) apply, provided that at least one conventional or repository-defined planning location exists. Use available identifiers (see [references/discovery-and-evidence.md](references/discovery-and-evidence.md) for timing when the first usable search terms come from codebase investigation) and link materially relevant plans under the effective schema.
3. **Investigate the codebase:** Inspect target entry points, contracts, error paths, existing reusable abstractions/utilities, and actual test/lint/build configuration.
4. **Validate the solution and surface gaps:** Check the proposed solution against codebase reality. Distinguish blocking information gaps from non-blocking uncertainties; report material contradictions or unavailable authoritative requirements instead of silently guessing.
5. **Define strict concern boundaries:** Establish `In scope`, `Out of scope`, architectural ownership, preserved behavior, and stop conditions.
6. **Author detailed implementation steps:** Sequence steps by technical dependencies, compatibility, and risk. Specify concrete verified and proposed targets, contracts, invariants, and failure behavior.
7. **Define acceptance and verification:** Write observable acceptance criteria and map each to appropriate automated verification checks (simple, behavior-focused tests plus real repository verification commands).
8. **Write or update the plan (or report review findings):** Follow repository storage, naming, metadata, and formatting conventions (or fall back to `templates/plan.md`). In Review mode, enforce the strict `low`/`nit` opt-in gate, lead with `## Verdict:`, tag every finding with a tier ID and `[REFINE]`/`[NEEDS_APPROVAL]`, and render a clearly separated `Proposed solution:` for every reported finding (including opt-in `low`/`nit`) in the initial response.
9. **Run the completion checklist:** Audit completeness, factual grounding, scope discipline, persisted readiness, and verification rules before returning the result.

## Core Rules

- **Planning-only boundary:** Creating, refining, or reviewing a plan does not authorize implementation. Do not modify application source code, tests, dependencies, infrastructure, or configuration. Only create or update the requested planning documents and associated indexes when required by project conventions.
- **Template vs. engineering precedence:** Determine the **effective schema** in every mode and in the completion checklist: an explicit repository-owned plan template or authoring guide governs document structure, section names, metadata, formatting, and any explicit omissions it defines (for example, a repository-authorized `State` key is valid under that repository's schema). Use `templates/plan.md` for aspects the repository leaves unspecified. Sibling and legacy plans are never schema sources. This skill governs the required planning information and engineering rigor. When a local template organizes required information differently, populate its corresponding sections rather than adding duplicate headings.
- **Solution fidelity:** When an approved or proposed solution is supplied, treat it as the implementation direction. Do not silently replace it with an alternative design, expand its scope, or introduce unrequested architectural decisions. If investigation reveals a material problem with the solution, report it and request clarification before finalizing.
- **Unavailable requirements and persisted readiness:** Do not silently substitute assumptions for unavailable authoritative requirements. When missing or contradictory information requires a material product or architectural decision, report the blocker and request clarification rather than presenting the plan as execution-ready. When a plan contains unresolved blockers, clearly record its non-executable status and outstanding information gaps inside the plan document itself; execution-readiness requirements must be satisfied before the plan is considered ready for implementation.
- **Apply companion skills:** Discover, read, and apply relevant language, framework, architectural, and engineering skills before drafting steps so the plan never contradicts conventions the implementing agent must follow.
- **Self-contained execution readiness:** A fresh coding agent must be able to implement an execution-ready plan without access to the conversation in which it was created and without making material product or architectural decisions.
- **Concern-based boundary discipline:** Define scope by architectural ownership and separation of concerns, not merely file paths. Do not move responsibilities across layers, modules, or services unless explicitly required. Treat environment variables, infrastructure, CI/CD, and runtime configuration changes as **out of scope by default** unless explicitly required by the solution.
- **Evidence over guesses:** Verify existing file paths, symbols, contracts, and commands in the codebase. Explicitly label new files or symbols as proposed additions, and label non-blocking unverified facts as assumptions with stop conditions.
- **Prefer reuse over invention:** Inspect existing repository types, helpers, shared libraries, error patterns, and test fixtures before proposing new abstractions.
- **Concrete targets, no code-dumping:** Name exact targets, contracts, and failure behavior in every step. Ban vague instructions (*"handle edge cases"*, *"update as needed"*), and avoid pasting full implementation code when signatures, invariants, and tests already determine the behavior.
- **Zero manual steps:** Every implementation and verification step must be executable by a coding agent or automated check. Do not include manual QA, manual UI clicks, or manual staging steps unless explicitly requested.
- **Simple, self-contained, behavior-focused tests:** New and modified tests must be straightforward, deterministic, and free of clever tricks or external dependencies. Assert observable behavior, contracts, and failure handling—never visual layout, CSS/styling, or brittle structural snapshots.
- **Anti-bloat discipline:** Include all required planning information; omit conditional sections when genuinely irrelevant rather than leaving empty or padded headings.

## Reference Routing

| Planning Need | Reference File |
| --- | --- |
| Requirements/context gathering, unavailable sources, codebase & reuse discovery, stop conditions | [references/discovery-and-evidence.md](references/discovery-and-evidence.md) |
| Architectural ownership, concern boundaries, default env/config exclusions, preserved behavior | [references/scope-and-boundaries.md](references/scope-and-boundaries.md) |
| Solution fidelity, execution-ready step detail, reuse, contracts, flexible sequencing | [references/implementation-detail.md](references/implementation-detail.md) |
| Observable criteria (EARS / Given-When-Then), tests vs. automated verification, layout rules | [references/acceptance-and-verification.md](references/acceptance-and-verification.md) |
| Local-template precedence, ticketless/single-app titles, required vs. conditional sections | [references/template-and-sections.md](references/template-and-sections.md) |
| Create vs. Refine vs. Review workflows, `blocker`/`high`/`medium`/`low`/`nit` severities, approval-gated handoffs | [references/plan-lifecycle.md](references/plan-lifecycle.md) |
| Cross-service coordination, deployment order, compatibility windows, rollback | [references/rollout-and-coordination.md](references/rollout-and-coordination.md) |

## Fallback Template

Use [templates/plan.md](templates/plan.md) when the repository does not provide its own canonical plan template.

## Completion Checklist

- [ ] Mode respected: planning-only boundary upheld (no source, test, dependency, or config edits); Review mode made zero file edits. Verify Review mode followed [Review mode rules](references/plan-lifecycle.md#3-review-mode): `low` and `nit` were neither requested nor shown unless directly specified, `## Verdict:` follows the required precedence, and every reported finding across all displayed severities (including opt-in `low`/`nit`) has a tier ID, `[REFINE]`/`[NEEDS_APPROVAL]` tag, and grounded, clearly separated `Proposed solution:` in the initial response.
- [ ] Local template, authoring guide, terminology, and applicable companion skills were read and applied.
- [ ] Approved/proposed solution was preserved faithfully (or material contradictions were flagged instead of silently redesigned).
- [ ] Existing files, symbols, contracts, reusable patterns, and verification commands were verified in the codebase; new files/symbols are explicitly marked as proposed. Targeted related-plan search ran and materially relevant plans were linked under the effective schema in Create mode and in Refine mode when the lifecycle triggers apply, provided that at least one conventional or repository-defined planning location exists (mark the search check as inapplicable if no planning location exists).
- [ ] Effective schema applied to the full header in Create and only to added or changed metadata in Refine (field names, order, allowed values, lifecycle combinations, `Created` preserved, `Updated` refreshed where applicable); maintained indexes or README summaries updated in the same change using repository labels when applicable. In Review, check the full header and maintained index and report findings without editing files.
- [ ] Readiness status is persisted in the plan document itself according to the effective schema: either the plan is **execution-ready** with zero unresolved blocking gaps, explicitly marked as **Blocked / Draft** with all outstanding blockers and unsatisfied readiness conditions listed inside the document, or **Archived** (archived plans remain ineligible for implementation and retain unresolved blockers, including when the fallback omits `Readiness`).
- [ ] `Scope` defines concern ownership, preserved behavior, and explicit `Out of scope` exclusions (including env/config/infra unless explicitly required).
- [ ] For execution-ready plans: every step is self-contained enough for a fresh agent to implement without conversation history, and every requirement in `Context and goal` and `Acceptance criteria` maps to at least one implementation step and one appropriate automated verification check (for drafts, any unsatisfied items are explicitly listed under unresolved blockers).
- [ ] Zero manual steps appear anywhere in the plan (unless explicitly requested).
- [ ] New/modified tests are simple, deterministic, free of external dependencies, and assert behavior rather than layout.
- [ ] Zero placeholders (`TODO`, `TBD`, `YYYY-MM-DD`, `<placeholder>`) remain in the final document.
