---
name: diagnose
description: >-
  Diagnoses an observed failure by reproducing and isolating its cause.
  Use for “debug this failure,” “why is this failing?” or an intermittent
  test, build, or service error whose cause is unknown.
---

# Diagnose

1. **Reproduce.** Use the normal entry point in an authorized local or test
   environment. If the reproducer needs an owner-only action, give the owner
   the exact input and ask for its output. Record the revision or working
   state, environment, exact command or input,
   expected result, and observed result. Find the smallest case that still
   fails for the same reason. For intermittent failures, record frequency
   and conditions; a passing retry does not establish a fix.
2. **Classify.** An expected negative test passes only when the intended
   input is rejected for the intended reason. Check invocation and fixtures
   before blaming implementation; verify environment and dependency failures
   before calling them infrastructure. Label missing owner-only access as a
   blocker. If the class is uncertain, name the observation that would
   distinguish it.
3. **Isolate.** Compare with a known-good case and change one variable at a
   time. State one falsifiable hypothesis and its predicted result before
   each probe. Read existing traces first; add one temporary probe only where
   evidence is missing. Record the result, remove the probe, and keep or
   discard the hypothesis before testing another. Follow the repository's
   diagnostic budget and stop repeating a probe without new evidence.
4. **Confirm.** Tie the failure to a specific condition with a probe that
   distinguishes it from the remaining alternatives. Remove temporary
   instrumentation and leave production changes to separately authorized
   implementation. Suggest `tdd` if the reproducer can become a regression test.

Report the failure class, exact reproducer, and the observed result that
isolates the cause. If it remains unknown, name the next discriminating check
and who can run it.
