# General implementation

Load this for any change, whatever the language. It holds the rules that hold
everywhere, so a new stack reference only needs what is specific to it.

## Slicing work

- Keep each slice independently revertible. Reverting it must not require
  reverting unrelated work.
- Leave the entry points working at the end of every slice, so a partial rollout
  stays usable.
- Keep a behaviour change with the wiring and tests it needs. An intermediate
  state that cannot run is not a slice, it is a broken branch.
- Separate mechanical moves from behaviour changes when they can land and revert
  independently.
- Run the declared build, test, lint and type checks after each slice, not only
  after the last one. A failure found three slices later is three slices of
  guessing.
- Stop on a new failure before starting the next slice, so it stays attributable.

## Unfinished behaviour

- Put unfinished behaviour behind a flag that defaults off. Merging the code must
  not expose it.
- Put the flag at the entry point, before any new side effect, not at the last
  visible branch.
- Keep the old behaviour intact with the flag off, including for callers that do
  not set it. Check both states; a working new path does not prove the old one
  still works.
- Remove the flag once the new path is the default and the old one is gone. A
  permanent flag is a second codebase.

## Migrations

- Pair every migration with a rollback before landing it. A code revert does not
  restore changed state.
- State the rollback order for code and state, so neither version runs against an
  incompatible format.
- Keep old readers and writers compatible while both versions may run.
- Separate destructive cleanup from the switch, so the rollback window stays open.
- Rehearse forward and rollback on disposable state before touching live state.

## Between adjacent steps

- Name the interface each adjacent pair must agree on: command, event, function,
  schema, or artifact.
- State what the first step emits and what the next accepts, including required
  fields, defaults and versions.
- Specify the success and failure signals the next step branches on.
- Verify the handoff through the real producer and consumer, so a fixture cannot
  hide a mismatch.

## Proof the change is active

- Probe the real entry point with a case the old version cannot pass.
- For a fix, use an input that produces the old failure and assert the corrected
  result.
- For a new path, assert its observable result, not the presence of a flag, file,
  or log line.
- Run the probe against the intended runtime, so a stale process or cached
  artifact cannot supply false confidence.
- Record the invocation and the observed result, so the proof can be repeated.

## Local workflows

- Preserve the usual setup, run and test commands unless changing them is part of
  the task.
- Keep new services, credentials and generated state opt-in where possible.
- Use disposable local state for checks that mutate data, so the maintainer's
  working environment survives.
- Do not require CI, deployment or privileged access for feedback that can run
  locally.

## Deletion before abstraction

- Delete dead paths and redundant wrappers before adding a shared layer.
- Prefer the direct implementation for one caller. Do not generalise for a
  hypothetical second one.
- Reuse a boundary only when the callers need the same behaviour, not merely
  similar syntax.
- Keep unrelated deletions out of the change, so the intended behaviour stays
  easy to review.

## When the plan and the code disagree

- Check the plan's paths, entry points, interfaces and checks against the current
  code before editing.
- Treat the code as evidence of current behaviour, not as authority to change the
  intended one.
- Correct a stale detail and record why, if scope, behaviour and proof are
  unchanged.
- Stop and ask when the mismatch changes the public contract, the acceptance
  criteria, or the write scope.

## Dependency provenance

Before adding, upgrading, installing, or recommending a dependency as part of
the change, start at the intended upstream project's official repository or
documentation. Follow its published package name, namespace, and installation
route to the registry, not the other way around. Check any available publisher
verification against that identity. Pin only after confirming provenance; a
pin does not authenticate an artifact. If the official source does not name
the package or the artifact disagrees with it, stop that slice and report the
mismatch. Do not install a lookalike or substitute another dependency silently.

## Checks

Run the project's documented commands, from the directory they expect. Names
alone do not make them runnable: a `make` target or a package script exists only
when the project declares it.

If a check is undeclared or blocked, record it as not run with the reason. Do not
count it as passing.
