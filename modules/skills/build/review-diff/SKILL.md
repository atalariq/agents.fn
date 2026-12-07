---
name: review-diff
description: Reviews a patch against its base and reports severity-ranked findings. Use for “review this diff,” “review this branch against main,” or a read-only review of staged or local changes.
---

# Review Diff

1. Establish the review boundary. Use the requested baseline if supplied.
   Otherwise use the merge base with the PR or documented target for a branch
   review, or HEAD for an uncommitted-only review. Record the base SHA and the
   reviewed head or working state. Read the diff against that base, or state
   why it cannot be resolved. For worktree changes, also inspect staged and
   unstaged changes separately so they cannot cancel, and read in-scope
   untracked files.
2. Read the acceptance criteria, changed hunks, and enough surrounding code
   and callers to verify each concern. Review for:
   - Correctness and regressions: broken contracts, existing data, error
     handling, and partial failure or retries where relevant.
   - Security: trust boundaries, permissions, and exposure of sensitive data.
     Cite affected paths without quoting secrets.
   - Tests: missing coverage for changed behavior, or checks that can pass
     without exercising the affected path.
   - Diff noise: unrelated changes, dead code, redundant guards, and comments
     that repeat the code or clash with local style. Keep comments that
     explain a real constraint. Propose cleanup only if it preserves behavior;
     call out the checks the author should rerun.
3. Review in this session. Leave files, the index, and history untouched.
   Report findings highest severity first: **severity · `path:line`**,
   triggering condition, impact, and smallest fix. Cite the changed line
   responsible, or the relevant base line for a deletion.

Lead with findings and omit praise. If there are none, say so and name the
scope and any verification limits.
