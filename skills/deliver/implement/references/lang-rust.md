# Rust

Rust is a product stack here, not only a tool. These are the places `rustc`,
`cargo fmt` and `clippy` stay quiet.

## Ownership

- Treat repeated borrow-checker fights as a signal about the data model. Ask who
  owns the value, when it can change, and whether two owners are really needed.
- Prefer one owner and short borrows. Two records that must refer to each other
  are usually a stable ID, not two tied lifetimes.
- Clone to end a fight when the copy is bounded, off a hot path, and gives the
  consumer the independent value it needs. Say which ownership question you
  avoided. Revisit if profiling makes the cost matter.
- Take `&str` over `&String` when you only read text, and `String` when the callee
  keeps or consumes the owned value.

## Returned borrows

- Return a borrow when the result is genuinely a view into the input and avoiding
  the copy matters, or when it must not outlive its backing data.
- Return an owned value if callers store it, move it, or keep using it while
  mutating the source. Do not make callers carry a lifetime to save a small
  allocation.
- When the result could come from several inputs, tie its lifetime only to the
  one that actually backs it.

## Failure

- `expect` is for an invariant. State what guarantees success:
  `expect("the built-in default port is a valid u16")`, not `expect("parse
  failed")`.
- Return an error for malformed input, missing configuration, and anything that
  can fail in production. Those are not broken invariants.
- `thiserror` for library errors a caller must match or recover from. Preserve
  the source error when wrapping.
- `anyhow` in binaries where failures are reported rather than matched. Add
  context at the boundary naming the operation and its target.

## Unsafe and lint exceptions

- A `// SAFETY:` comment immediately above every `unsafe` block, naming the
  preconditions it relies on and what establishes them here. Without it the block
  is unreviewable.
- Keep each block small enough that its safety argument covers every operation
  inside. The comment is not a substitute for the argument.
- Keep `#[allow]` at the narrowest scope, with the reason on the same line. Say
  why the lint is wrong here, not what it says.

## Shape

- Iterator over index loop when visiting elements; `enumerate` when the position
  matters, `zip` to pair. Keep the index loop when the index is part of the
  algorithm, such as a grid coordinate.
- Derive traits for behaviour the type promises, not because its fields happen to
  support them. A `Default` with no meaningful default, or an `Ord` that does not
  match the product's ordering, is a trap.
- `Copy` and serialisation derives on a public type are commitments.
- Do not derive `Debug` on a type whose output would expose secrets. Redact.

## Tests

- Unit tests in a `#[cfg(test)]` module next to the code when they exercise
  private behaviour.
- Public API and end-to-end CLI tests in `tests/`, exercised as a consumer would.
- Doc tests for public usage examples worth keeping executable. Keep a regression
  test at the narrowest level that reproduces the failure.

## Checks

`cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo test`. The project's own
CI order wins over this list.

## Deeper source

[leonardomso/rust-skills](https://github.com/leonardomso/rust-skills) holds 268
rules across 26 categories under MIT, with examples type-checked in CI. Read it,
do not vendor it: it is maintained upstream.
