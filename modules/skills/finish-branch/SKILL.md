---
name: finish-branch
description: >-
  Prepares a branch for integration with final checks and a rollback point.
  Explicit owner invocation only.
disable-model-invocation: true
---

# Finish a Branch

Run only on explicit owner invocation. Invocation authorizes preparation;
rewriting history requires separate explicit approval. Push, merge,
activation, and deploy are owner-only.

1. **Pin the candidate.** Record the repository, worktree, branch, original
   base, tip and tree IDs, and integration target and its tip. Inspect commits,
   tracked and untracked state, and current check evidence. Require a clean
   checkout of the candidate for final checks. Use
   `make-pr-easy-to-review` separately for commit sequencing or reviewer notes.
2. **Preview integration.** The expected integration tree is the candidate's
   tree if the target is already its ancestor. Otherwise compute it with a
   read-only merge preview. Stop on conflicts and report what needs a
   decision. Leave history alone by default. Before a rebase, require a clean worktree,
   one writer, and separate owner approval for the branch, range, and pinned
   target. Save the original tip under a local recovery ref.
3. **Verify any rewrite.** Compare the rewritten tree to the expected tree and
   inspect the new base and commit summary. If it differs, block readiness
   and retain the recovery ref. Give the owner the discrepancy and recovery
   procedure.
4. **Run final checks.** Use the repository gate and relevant acceptance
   checks as in `verify`. Record the checked tip and tree, commands, and
   results. If the expected integrated tree differs from the checked tree,
   name the integration checks still needed. If the target or candidate
   moves, refresh affected evidence and approvals.

Report **ready** only when the applicable checks pass on the expected
integrated tree and any rewrite matches it. Hand the owner the candidate,
target, and risks. Give the rollback trigger, known-good ref, recovery steps,
and a recovery check. Give only integration commands supported by the
repository workflow; name any missing input. Leave release preparation to
`deliver`.
