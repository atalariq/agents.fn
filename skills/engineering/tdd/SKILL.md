---
name: tdd
description: Develops behavior test-first with a red-green-refactor loop. Use for "use TDD," "write the failing test first," or a regression fix that needs a test proving the original bug.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# TDD

1. **Red.** Pick one observable behavior and write the smallest test that
   reaches it through a supported entry point. Use the cheapest test layer
   that still exercises the real defect. Assert the result or side effect
   callers rely on. Keep the logic under test and its relevant collaborators
   real; use test doubles only at boundaries where they cannot hide the bug.
   Run the test before changing production code. Capture the failing
   assertion and why it matches the missing behavior. A broken setup,
   import error, or timeout is not red. If you cannot get a meaningful
   failure, report the blocker instead of claiming test-first evidence.
2. **Green.** Make the smallest production change that satisfies the same
   test. Rerun that test and its nearest existing suite. Keep the expectation
   intact; if it was wrong, correct it and demonstrate red again on the
   unchanged implementation.
3. **Refactor.** Simplify only where the change benefits. Preserve behavior and
   rerun the same checks. Repeat from red for the next distinct behavior.

Report the test path, the red command and observed failure, and the commands
and observed results from the final green run.

## Gotchas

- A test that fails because of a missing import, broken setup, or timeout is not
  red; fix the harness and get a failure that matches the missing behavior.
- Do not weaken the expectation to make the test pass; if the expectation was
  wrong, correct it and show red again on the unchanged implementation.
- Tests written after the code can still be useful, but they do not prove the
  test-first claim.
