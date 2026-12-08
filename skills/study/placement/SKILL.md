---
name: placement
description: >-
  Places a learner on a 0–5 skill map using observed attempts. Use for
  “find my starting level,” “assess my prerequisites,” or “where should I
  start learning this?”
---

# Placement

1. Identify one observable goal and its prerequisite skills. If the goal is
   unclear, ask one question and wait. Before loading or saving state, read
   the [workspace format](references/workspace.md).
2. Check prerequisites first, one prompt per turn. Ask the learner to do
   something observable: recall a rule, explain it, solve a standard problem,
   or apply it to a different case. Start near their reported level, check
   down after a gap and up after independent success. Keep self-report and
   coached retries separate from independent performance. Use prior
   receipts for skills already demonstrated under comparable conditions.
3. Rate each assessed skill at the highest level supported by the attempts:

   | Level | Observed performance |
   | --- | --- |
   | 0 | Attempts a starting task but cannot yet recognize the core idea. |
   | 1 | Recognizes the idea or recalls a fact with a cue. |
   | 2 | Recalls the essentials unaided and explains them in their own words. |
   | 3 | Independently solves a representative problem. |
   | 4 | Independently applies the idea in a materially different case. |
   | 5 | Repeats unaided delayed recall and transfer across dates. |

   Mark untested skills `unknown`. Cite a prompt and observed response or
   an existing receipt for each rating. Name the rating as an inference.
4. Stop once an observed attempt supports the first exercise, or after
   five checks by default. Propose the map and one exercise just beyond
   demonstrated ability, starting at the first missing prerequisite.
   If the evidence is inconclusive, mark the starting point provisional
   and name the next check. List untested prerequisites.
5. Get the learner's approval for the map and starting point. Save them to
   `placement.md` in the agreed topic directory, reopen it, and report the
   path and first exercise. If approval or a writable workspace is missing,
   show the proposed map and say it is unsaved.
