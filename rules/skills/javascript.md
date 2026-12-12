## JavaScript Rules

For tasks that write, modify, test, or review JavaScript (`.js`, `.jsx`, `.mjs`, `.cjs`) or JSDoc-typed JavaScript, and for ECMAScript runtime semantics used by TypeScript/TSX and other JavaScript-ecosystem specializations, load and apply `pragmatic-functional-programming` first as foundational guidance, then read and apply the `javascript` skill when it is accessible.

`pragmatic-functional-programming` has precedence for general engineering decisions; `javascript` is the canonical ECMAScript base for language semantics, runtime validation, ownership, and async lifecycles. Pair `javascript` with separate runtime, framework, or TypeScript skills (`.ts`, `.tsx`) for host APIs, UI conventions, or static type-system rules. Consult the skill's references for the behavior being changed, preserve observable contracts unless explicitly requested, and verify changes through deterministic tests and the project's existing checks.

If `pragmatic-functional-programming` is unavailable, do not apply `javascript`.
