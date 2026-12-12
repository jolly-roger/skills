## TypeScript Rules

For every TypeScript and TSX coding task, load and apply `pragmatic-functional-programming` first, `javascript` second, and `typescript` third when accessible. Consult each skill's reference documents selectively as relevant.

`pragmatic-functional-programming` owns general engineering decisions, `javascript` owns ECMAScript runtime semantics, and `typescript` owns static type-system rules. On conflict, `pragmatic-functional-programming` has precedence over `javascript`, and `javascript` has precedence over `typescript` for runtime/ECMAScript semantics.

If `pragmatic-functional-programming` is unavailable, do not apply `javascript`, `typescript`, or their fallback rules. If `javascript` is unavailable, do not apply or claim to apply the dependent `typescript` skill, but retain the mandatory TypeScript modeling policies and fallback safety rules below.

Apply these mandatory policies:

- Prefer `interface` for named object contracts, especially public and domain-facing objects. An object `type` alias is permitted when an established project convention or TypeScript constraint makes it the clearer representation; do not convert existing code solely for stylistic uniformity.
- Use `type` for unions, tuples, primitive aliases, mapped or conditional types, and shapes that are not naturally expressed as interfaces.
- Avoid deriving domain and API models through `Omit` or chains of utility types. Prefer explicit contracts or genuinely meaningful shared interfaces.
- Permit a narrow utility-type use in a local adapter, generic helper, or third-party integration only when it is clearer than an explicit duplicate contract and does not weaken domain semantics.
- Prefer shallow, cohesive models, but preserve meaningful nested concepts rather than flattening them mechanically.

When `pragmatic-functional-programming` and `javascript` are available but the `typescript` skill is not (or when `javascript` is unavailable per the rule above), apply these fallback rules:

- Do not introduce `any`, TypeScript suppression directives, or weaker compiler or linter settings merely to silence errors.
- Use `unknown`, narrowing, or runtime validation when a value crosses a trust boundary identified by `pragmatic-functional-programming`; do not rely on a TypeScript assertion as runtime validation.
- Do not leave unintended floating promises; use TypeScript-aware tooling and explicit supervision for intentionally detached work.
