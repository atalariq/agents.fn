# JavaScript and TypeScript

Load this when the change touches JS or TS. The type checker covers shape; these
are the rules it cannot.

## Types

- `strict` on, and no new `any`. `unknown` plus a narrowing check is the honest
  version; `any` turns the checker off for everything downstream of it.
- Do not cast to end a type error. A cast says "trust me", and the next reader
  cannot tell whether you checked.
- Discriminated unions over optional fields. `{ kind: "ok", value }` and
  `{ kind: "error", error }` make the impossible state unrepresentable.
- `readonly` on data that should not be mutated, and `as const` on literal sets.

## Async

- No floating promises. Every call is awaited, returned, or explicitly voided
  with a comment saying why. `no-floating-promises` finds these; turn it on.
- `catch (error)` then narrow: `error instanceof Error ? error.message :
  String(error)`. A caught value is `unknown`, not an `Error`.
- Never `catch {}`. An empty catch turns a failure into missing data three
  layers away.
- Parallel work uses `Promise.all`; sequential work does not, and the difference
  should be visible.

## Shape

- `const` by default, `let` when reassigned, never `var`.
- ESM `import`, matching whatever the project already uses. Do not mix module
  systems in one tree.
- Optional chaining for a possibly-missing object, not for hiding a structural
  bug. `a?.b?.c?.d` usually means the type is wrong.
- Named exports over default exports. A default export can be renamed by every
  importer.
- No mutation of function parameters or props. If a function must change its
  input, take a copy and say so.

## Tests

- Use the runner the project already has. Adding a second one is a migration,
  not an implementation detail.
- Test behaviour through the public entry point, not the internal helper. A test
  that mocks the thing you changed proves the mock works.

## Checks

The project's own scripts: type check, lint, test. In a workspace, run the
package's script, not the root's, unless the root is what CI runs.
