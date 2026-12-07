---
name: verify
description: Verifies acceptance with the repository gate and targeted runtime evidence. Use for “verify this change,” “prove it works,” or when handing off QA for an implementation.
---

# Verify

1. Record the revision or working diff, target environment, and acceptance
   criteria. Find the authoritative gate in the repository instructions,
   manifests, or CI. Run it in the documented order without substituting a
   narrower check. If no gate exists, say so and check each criterion directly.
   Keep source and configuration read-only unless fixes were authorized; leave
   activation and deployment to the owner.
2. Run targeted runtime checks for behavior the gate does not exercise. Use
   the normal entry point against a safe local fixture or test environment.
   For each criterion, state what you expect to observe before running the
   check. Report environment-specific gaps: evaluation, build, and a live
   smoke test are distinct results. For a report or translation, check the
   rendered or exported artifact against the requested criteria.
3. Treat an expected negative test as a pass only when it rejects the intended
   input for the specified reason. Classify other failures as invocation or
   fixture, implementation, infrastructure, or owner-only. Correct understood
   invocation errors and run independent checks that remain useful.

For each criterion, report the exact command and exit code or manual procedure,
plus relevant output, observation, or artifact. List skipped or blocked checks
with the reason and the criterion left unverified. Claim a pass only for the
behavior observed.
