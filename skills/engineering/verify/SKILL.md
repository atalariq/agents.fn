---
name: verify
description: Verifies acceptance with the repository checks and targeted runtime evidence. Use for "verify this change", "prove it works", or when handing off QA for an implementation.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# Verify

1. **Record the state.** Name the revision or working diff, the target
   environment, and the acceptance criteria. Find the authoritative checks in
   the repository instructions, manifests, or CI. Run them in the documented
   order without substituting a narrower check. If no check exists, say so and
   test each criterion directly.
2. **Use the real entry point.** Run the behavior the user will use, not only a
   unit test or a config evaluation. For each criterion, state what you expect
   to see before running it. A green check that does not exercise the changed
   path is not proof. For a UI or CLI change, also exercise one existing user
   flow through the same changed component or command path when one exists.
   State what must stay unchanged before trying it, then record what actually
   happened. If the flow exists but cannot run, report the gap.
3. **Classify failures.** An expected negative test passes only when it rejects
   the intended input for the specified reason. Other failures are invocation,
   setup, implementation, infrastructure, or maintainer-only. Fix understood
   invocation errors and rerun. Do not hide a blocked check.
4. **Report.** For each criterion, give the exact command and exit code or
   manual procedure, plus relevant output or observation, tied to the
   revision or working diff checked. List skipped or blocked checks with
   the reason and the criterion left unverified. Claim a pass only for the
   behavior observed, and only while that evidence still matches the
   candidate: a code change affecting a criterion makes its earlier pass
   stale for the current candidate, so rerun the affected check before
   calling the work done or ready. A draft PR is a review surface, not a
   completion claim, and needs no prior pass to open.

Keep source and configuration read-only unless fixes were authorized. Leave
activation and deployment to the maintainer.

## Gotchas

- A config evaluation is not a build, and a build is not a running system. Three
  kinds of evidence; say which one you have.
- A check that cannot fail is not proof. If it passes on an empty file and on
  the real one, it says nothing about the change.
- When proving a new artifact is actually active, probe behaviour the old
  artifact cannot produce. A check both versions pass proves the check runs, not
  that the change landed.
