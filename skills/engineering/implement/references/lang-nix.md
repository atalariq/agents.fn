# Nix

Load this when the change touches a flake, a derivation, or a module. Nix fails
late and loudly, which is better than silent, but the failure often names the
wrong file.

## Pinning

- Every input has a lock entry. A `flake.nix` change without a
  `flake.lock` change either changes nothing or is unpinned; check which.
- A version string is not a pin. The hash is. If you bump `version`, bump the
  hash in the same commit.
- Do not add an input to reach one package. Check nixpkgs first.

## Derivations

- `callPackage` inputs, not `pkgs.foo` inside the function body. The argument
  set is the interface, and it is what makes the recipe testable with an
  override.
- `meta.mainProgram` when the binary name differs from `pname`, and `meta`
  always. A derivation without `meta` is invisible to search and to policy.
- `dontBuild` and `dontStrip` on a prebuilt binary; `autoPatchelfHook` only when
  the binary is dynamically linked. Check with `file` before assuming.
- A `src` that is a tarball with a single file at its root needs
  `sourceRoot = "."`. The default guess looks for a directory and fails.

## Modules

- `lib.mkIf` over list conditionals, and `lib.mkDefault` over overriding a value
  outright. `mkForce` is a last resort that hides a conflict someone will
  rediscover later.
- `rec` only where a value genuinely refers to a sibling. Everywhere else,
  `let` keeps the evaluation order visible.
- Options get a `description` and a `type`. An option with no type accepts
  anything and documents nothing.

## Evaluation versus build

- `nix flake check --no-build` evaluates and does not build. It proves the
  attribute set is well formed, not that anything compiles.
- A package that only evaluates has not been tested. Say which of the two you
  ran; they are different evidence.
- Do not read large files at evaluation time. `builtins.readFile` on a big
  artifact makes every `nix` command slow.

## Checks

`nix fmt -- --check`, `nix flake check --no-build`, then a real `nix build` of
the one output you touched. Three different proofs; report which ones ran.
