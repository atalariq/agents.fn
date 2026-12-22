---
name: review-plan
description: >-
  Reviews a plan or spec for build readiness by reading it as a stranger who
  never saw the conversation that produced it, then reports what the plan fails
  to say. Use for "review this plan before we build" or "is this spec
  implementable?" The review is read-only.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# Review a plan

The plan is the handoff. A reader who was not in the room must be able to start
from it alone. Your job is to be that reader, and to report every question you
had to answer for yourself.

## Work from the artifact alone

Read the plan, the artifacts it links, and the repository. Do not read the
planning conversation and do not accept a summary of it. Two things go wrong
when you do: gaps get filled from a chat the next builder never sees, and the
plan's real weakness stays hidden because someone else's context quietly covers
it.

If a fact needed to do the work exists only in the conversation, that is the
finding. Do not absorb it.

## Work

1. **Read once as a stranger.** Before looking for defects, briefly restate the
   user's expected behavior and the main implementation flow using only the
   plan and its linked artifacts. If a link in that flow cannot be explained,
   record what is missing rather than filling it in from the repository. Keep
   a list of every question the plan made you answer from outside; that list
   is the main product of this review.
2. **Walk the critical path.** Confirm prerequisites exist, proof precedes any
   maintainer-only action, and no two writers touch one file. Look for missing or
   circular dependencies, scope creep, and gaps in compatibility or rollback.
3. **Test the proof.** For each acceptance criterion, check that the procedure
   reaches the real entry point and has a pass condition that separates a
   correct result from a plausible wrong one. Check that the "done looks like"
   pair really distinguishes them, and that every command exists at the stated
   revision or has a step that creates it.
4. **Prefer a different model family.** When another family is available and
   the maintainer has authorized it, hand the artifact to a fresh-context reviewer on
   that family and merge its findings with yours. The same weights produce the
   same blind spots, and a second pass on the same model does not fix that. Say
   which families reviewed and which could not run.

## Report

Give findings in severity order: **severity, `path:line` or heading**, the
evidence, what breaks or stays unproven, and the smallest correction.

- **Blocker** — an unsafe or infeasible prerequisite.
- **Major** — a material gap in behavior, scope, or verification.
- **Minor** — local ambiguity that does not stop work.

Then two lists the plan cannot produce about itself:

- **Missing** — what the plan does not say, each with the check or decision that
  would settle it.
- **Brought from outside** — every fact you had to supply from the repository,
  a task tracker, or your own judgment.

Report **Ready** only when every criterion has a usable proof, the Missing list
is empty, and no Blocker or Major remains. Otherwise name what blocks readiness.
If there are no findings, say so for the revision you read, and return the
review in chat.

## Gotchas

- If a fact exists only in the planning conversation, that is a finding, not
  context to fill in silently.
- A plan can pass every criterion and still be unbuildable if two writers share
  one path or a prerequisite has no owner.
- Do not report Ready while the Missing list is non-empty or a Major remains.
