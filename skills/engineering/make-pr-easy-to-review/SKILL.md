---
name: make-pr-easy-to-review
description: Makes an existing branch or PR easier to review by mapping its diff and proposing a clearer commit sequence. Use for "make this PR easy to review," "tidy these commits," or "annotate the diff for reviewers."
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# Make PR Easy to Review

1. Identify the target and its merge base. Inspect the commits and diff.
   Separate mechanical changes (moves, formatting, generated updates) from
   logic in the reviewer map. If they are mixed, propose dependency-ordered
   commits that each make sense on their own. Flag unrelated changes instead
   of hiding them in a squash.
2. Default to notes and a proposed commit sequence. Rewrite history only
   after the maintainer explicitly approves the named branch, commit range, and
   plan. For an approved rewrite, follow [history rewrite checks](references/history-rewrite.md)
   before touching history. Pushing is maintainer-only.
3. Write reviewer notes: **TL;DR**, **Start here** (entry paths or commits and
   reading order), **Mechanical changes**, and **Risks and evidence**
   (migration or rollout concerns, checks, and gaps). Report whether history
   changed and, if so, the tree comparison and check results.
4. **Write the body separately.** When the PR body, an issue, or a commit
   message needs writing rather than reviewing, use `prose-edit`. This
   skill owns what a reviewer must see; that one owns how the sentence reads.

## Gotchas

- A mechanical move mixed with logic changes makes the reviewer re-derive both;
  separate them or flag the dependency in the notes.
- Do not rewrite history to make the map cleaner unless the maintainer approves
  the named branch, range, and plan.
- Reviewer notes are not a PR body rewrite; hand prose to `prose-edit`.
