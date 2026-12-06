---
name: make-pr-easy-to-review
description: Makes an existing branch or PR easier to review by mapping its diff and proposing a clearer commit sequence. Use for “make this PR easy to review,” “tidy these commits,” or “annotate the diff for reviewers.”
---

# Make PR Easy to Review

1. Identify the target and its merge base. Inspect the commits and diff.
   Separate mechanical changes (moves, formatting, generated updates) from
   logic in the reviewer map. If they are mixed, propose dependency-ordered
   commits that each make sense on their own. Flag unrelated changes instead
   of hiding them in a squash.
2. Default to notes and a proposed commit sequence. Rewrite history only
   after the owner explicitly approves the named branch, commit range, and
   plan. Use a clean worktree and coordinate with any other writer. Record
   the original head and its tree ID (`git rev-parse 'HEAD^{tree}'`), and keep
   a local recovery ref before rewriting.
3. After a rewrite, compare the new tip's tree ID with the saved ID; they must
   match exactly. Inspect the new history with `git log --stat`, confirm the
   intended base and commit boundaries, and rerun relevant checks. If the
   tree differs or checks fail, stop and report the discrepancy and recovery
   ref. Pushing, including any separately approved force-push, is owner-only.
4. Write reviewer notes: **TL;DR**, **Start here** (entry paths or commits and
   reading order), **Mechanical changes**, and **Risks and evidence**
   (migration or rollout concerns, checks, and gaps). Report whether history
   changed and, if so, the tree comparison and check results.
