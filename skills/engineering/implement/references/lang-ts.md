# TypeScript on Bun

TypeScript on Bun is a product stack here. The type checker covers shape; these
are the rules it cannot.

## Types at boundaries

- `unknown` over `any` for untrusted or untyped values, narrowed at the boundary
  before it reaches product code.
- Narrow with `typeof`, `instanceof`, or a shape check that verifies what the
  caller relies on. A property existing does not establish its type.
- Never cast to make a type error go away. Fix the value, fix the declaration, or
  prove the missing fact with a runtime check.
- Discriminated unions for states that carry different data. Required data lives
  on its own variant, not as optional fields everywhere.
- Let consumers handle variants explicitly, so adding a state exposes every place
  that needs a decision.

## Promises

- No floating promises. Await them, return them to an owning caller, or give
  deliberately detached work an explicit failure handler.
- `void` is not a rejection handler. Detached work still needs an owner.
- `Promise.all` for independent operations that should start together. Sequential
  when one needs the other's result, or when write order and rate limits require
  it.
- `Promise.all` does not cancel the others on rejection. Do not rely on it to stop
  dependent writes.

## Errors

- A caught value is `unknown`. Narrow with `instanceof Error` before reading
  `message` or `stack`, and handle a non-`Error` throw too.
- Never an empty `catch`. Recover explicitly, report where it can be acted on, or
  rethrow.
- Catch only where you can make a useful decision, and preserve the original
  cause when adding context.

## Modules and inputs

- ESM only: `import` and `export`, never `require` or `module.exports`.
- Named exports for product modules, so the exported name is the one callers see.
- Do not reassign parameters or mutate objects and arrays passed in. Return a new
  value, or copy locally.
- When copying to mutate, copy the branch you change. A shallow copy still mutates
  data owned by the caller.

## Bun specifics

- `Bun.file` returns a lazy file handle; await the read when you need the
  contents.
- `bun --watch` restarts on source change, so a separate watcher is not needed for
  that workflow.
- Bun runs TypeScript, watch mode and a test runner without extra wrappers in
  `node_modules`. Project dependencies and the type checker still need to be
  installed.

## Tests

- Use the runner the project already has. Do not add a second one to reach Bun's
  test API.
- For a Bun project with no runner yet, `bun test` is the default.

## Checks

`tsc --noEmit` for types, because Bun executes TypeScript without checking it.
Then `bun test`, then the project's lint. The package script wins over the root
script when both define the check.
