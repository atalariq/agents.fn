---
name: review-diff
description: Reviews a patch against its base and the plan, and reports severity-ranked findings. Use for "review this diff", "review this branch against main", or a read-only review of staged or local changes.
---

# Review diff

1. **Establish the boundary.** Use the requested starting point if supplied.
   Otherwise use the merge base with the PR or documented target for a branch
   review, or HEAD for an uncommitted-only review. Record the base SHA and the
   reviewed head or working state. Read the diff against that base, or state
   why it cannot be resolved. For worktree changes, inspect staged and unstaged
   changes separately so they cannot cancel, and read in-scope untracked files.
2. **Check the plan.** Read the plan's goal, write scope, decisions, and proof.
   Check that the diff does what the plan says, stays inside the write scope,
   and does not revive a rejected alternative. Check that the proof actually
   exercises the changed behavior.
3. **Check the code.** Read the changed hunks and enough surrounding code and
   callers to verify each concern:
   - Correctness and regressions: broken contracts, existing data, error
     handling, partial failure, retries.
   - Security: trust boundaries, permissions, exposure of sensitive data.
     Cite affected paths without quoting secrets.
   - Tests: missing coverage for changed behavior, or checks that pass without
     exercising the affected path.
   - Diff noise: unrelated changes, dead code, redundant guards, comments that
     repeat the code. Keep comments that explain a real constraint.
4. **Report.** Leave files, the index, and history untouched. Report findings
   highest severity first: **severity, `path:line`**, triggering condition,
   impact, and smallest fix. Lead with findings and omit praise. If there are
   none, say so and name the scope and any verification limits.

For a change that is ready to merge, use `make-pr-easy-to-review` to shape the
commits and the reviewer notes. Do not re-implement the change here.
