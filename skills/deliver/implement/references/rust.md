# Rust

Load this when the change touches Rust. The compiler catches what it can; these
are the places it stays quiet and the reviewer does not.

## Ownership is the design

- A fight with the borrow checker usually means the data model is wrong, not that
  the code needs `clone()`. When you reach for `clone()` to end a fight, say which
  ownership question you avoided.
- Take `&str` and `&[T]` as parameters, not `&String` and `&Vec<T>`. Callers with
  either can pass them.
- Return owned values. A lifetime parameter on a return type is a promise about
  the caller's data; only make it when it buys something.

## Failure

- `unwrap()` and `expect()` are for a condition that is a bug if it happens.
  Everywhere else returns `Result`. In a library, define an error enum with
  `thiserror`; in a binary, `anyhow` is fine and the message is for the operator.
- `expect("...")` states the invariant that makes the call safe. `unwrap()` in
  production code has no defence, and a reviewer cannot tell a deliberate one
  from a shortcut.
- `?` at the boundary, not a manual `match` that re-wraps.

## Unsafe

- Every `unsafe` block has a `// SAFETY:` comment naming the invariant and who
  guarantees it. Without that comment the block is unreviewable.
- Keep `unsafe` at the smallest scope. A safe wrapper around one unsafe operation
  is a contract; a safe function full of unsafe blocks is a contract nobody
  checked.
- If the invariant is a type-level property, proving it is Lean's job, not a
  comment's. See `google/anneal` if the code is that critical.

## Suppression

- `#[allow(...)]` carries a reason on the same line or the line above. A bare
  allow is a bug that was silenced.
- `clippy -D warnings` in CI. A lint that is allowed project-wide is a lint that
  will never catch anything again.

## Shape

- Iterators over index loops. `for i in 0..v.len()` is a panic waiting for a
  refactor.
- `impl Trait` in argument position over a generic parameter when there is one
  caller-facing bound.
- `#[derive(Debug)]` on anything public. `Clone` only when cloning is meaningful,
  not to satisfy a test.
- Modules over one giant `lib.rs`. Tests live in the same file under
  `#[cfg(test)] mod tests`.

## Checks

`cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo test`. Run the same
three the project already uses in CI, in that order, and report the exit codes.

## Deeper source

This file is the subset an agent gets wrong without being told. For breadth,
[leonardomso/rust-skills](https://github.com/leonardomso/rust-skills) holds 268
rules across 26 categories under MIT, and its examples are type-checked in CI.
Read it, do not vendor it: it is maintained upstream, and duplicating it here
would double the work of every Rust release.

Its structure is worth copying if this file ever grows. `SKILL.md` is a
one-line-per-rule index, each rule lives in its own file named by category
prefix, and the reviewer pulls only the prefixes the code touches. Progressive
disclosure, done at rule granularity.
