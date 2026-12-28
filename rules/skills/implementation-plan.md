## Implementation Planning

For tasks that create, file, refine, update, or review plans (including
implementation plans) for features, fixes, migrations, or cross-service work,
read and apply the `implementation-plan` skill when available.

Determine the effective schema before creating, refining, or reviewing a plan:
an explicit repository-owned plan template or authoring guide (for example,
under `docs/plans/` or the repository's documentation directory) governs the
fields and conventions it covers, including explicit omissions; use
`templates/plan.md` for aspects the repository leaves unspecified. Sibling and
legacy plans are never schema sources. Apply this precedence in every mode and
in the completion checklist, and read and apply any other relevant language,
framework, or engineering skills.

When creating a plan, applying status changes, or performing an authorized
removal, update any maintained repository plan index or README summary
(relevant entries and any maintained summary counts) in the same change using
the documented repository labels.

Creating, refining, or reviewing a plan is a planning-only activity:
investigate the codebase and project context without modifying application
code, tests, dependencies, or configuration. Enforce strict concern-based
boundaries, preserve approved solutions, exclude environment/configuration
changes unless explicitly required, and keep all verification steps automated,
simple, and behavior-focused.
