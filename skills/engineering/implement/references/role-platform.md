# Role: platform

The build and developer experience other work depends on. The product service,
the pipeline and the threat model live in their own role files.

## Scope

- Build for your only platform user: you, six months from now, who has forgotten
  everything. A workflow that needs your memory is not self-service.
- Own the build and local developer experience that other work depends on. Do not
  absorb product behaviour or CI orchestration just because they use your tools.

## Golden path

- Make the golden path the default, not one option in a menu. Future you should
  not compare workflows before getting anything done.
- One documented way to start a project, one way to run it, one way to test it.
  Two recipes for one job drift apart, and the older one is the one you find.
- Put those entry points where you would look on a fresh checkout, not where they
  survive only in shell history.
- Allow an explicit escape hatch. State what it gives up and how to return, or an
  exception becomes an undocumented second standard.

## Interfaces

- Name what other work relies on: commands, inputs, defaults, exit statuses and
  build outputs. Callers should not have to guess which details are stable.
- An incompatible change to any of those is a breaking change, even when you own
  every caller. A renamed command strands an old checkout as surely as a removed
  API.
- Give callers a migration path before removing old behaviour. Keep the old entry
  point briefly or move every caller together; a half-migrated build works only
  on your machine.
- Check contracts through a real consumer. A command can exit zero while
  producing an artifact no caller can use.

## Self-service

- Ordinary setup, execution and testing must not need a request queue. Future you
  is not available to act as your own help desk.
- Keep prerequisites discoverable before work starts. An implicit credential, tool
  version or service turns a fresh checkout into guesswork.
- Failures name the missing prerequisite or bad input and the next action. A long
  error log is not an answer.
- Routine recovery is safe to repeat. Fixing local build state should not require
  deleting unrelated work or preserving a lucky cache.

## Reproducibility

- Specify what must reproduce: the toolchain, the resolved dependencies, the build
  or the test result. Do not promise identical artifacts unless something depends
  on byte equality.
- Declare and pin the inputs that change those results. Prove the workflow once
  without warm caches or machine-local fixes, so hidden state cannot pass for
  reproducibility.
- Pay for stronger guarantees where drift costs more than upkeep. Budget for pin
  updates, tooling maintenance and cold-start time; do not freeze the environment
  by accident or add machinery you will not maintain.

## Time to first success

- Measure from a fresh checkout to the first working run and a passing test.
  Include prerequisites, downloads and retries, so setup friction stays in the
  number.
- Record where you waited or had to guess. Fix the largest delay before polishing
  a step that already works.
- Ignore adoption counts. You are the only user; choosing your own default says
  nothing about how fast it gets you working.

## Checks

- Follow only the documented entry points in a clean environment. Needing an
  undocumented step means the golden path is not ready.
- Exercise the escape hatch and return to the default. If the default then fails,
  the escape hatch left hidden state behind.
- Run a real consumer against any changed interface, and verify the migration path
  before calling it done.
- Record the time to a working run and a passing test, and say whether the cache
  was warm.
