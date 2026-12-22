---
name: diagnose
description: >-
  Diagnoses an observed failure by reproducing and isolating its cause.
  Use for "debug this failure," "why is this failing?" or an intermittent
  test, build, or service error whose cause is unknown.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# Diagnose

1. **Reproduce.** Use the normal entry point in an authorized local or test
   environment. If the reproducer needs a maintainer-only action, give the maintainer
   the exact input and ask for its output. Record the revision or working
   state, environment, exact command or input,
   expected result, and observed result. Find the smallest case that still
   fails for the same reason. For intermittent failures, record frequency
   and conditions; a passing retry does not establish a fix.
2. **Classify.** An expected negative test passes only when the intended
   input is rejected for the intended reason. Check invocation and setup
   before blaming implementation; verify environment and dependency failures
   before calling them infrastructure. Label missing maintainer-only access as a
   blocker. If the class is uncertain, name the observation that would
   distinguish it.
3. **Isolate.** Compare with a known-good case and change one variable at a
   time. State one falsifiable hypothesis and its predicted result before
   each check. Read existing traces first; add one temporary check only where
   evidence is missing. Record the result, remove the check, and keep or
   discard the hypothesis before testing another. Follow the repository's
   diagnostic budget and stop repeating a check without new evidence.
4. **Confirm.** Tie the failure to a specific condition with a check that
   distinguishes it from the remaining alternatives. Remove temporary
   instrumentation and leave production changes to separately authorized
   implementation. Suggest `tdd` if the reproducer can become a regression test.

Report the failure class, exact reproducer, and the observed result that
isolates the cause. If it remains unknown, name the next discriminating check
and who can run it.

## Gotchas

- A passing retry after an intermittent failure is not a fix; record the
  frequency and conditions before closing the diagnosis.
- An import error, missing binary, or timeout is a setup failure, not a red
  test or proof of the bug.
- Do not leave temporary instrumentation in the tree; remove it before handing
  the cause to implementation.
